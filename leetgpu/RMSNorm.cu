#include <cuda_runtime.h>
#include <algorithm>

constexpr int BLOCK_SIZE = 256;

// Warp 内规约求和
__device__ __forceinline__ float warp_reduce_sum(float val) {
    #pragma unroll
    for (int offset = 16; offset > 0; offset >>= 1) {
        val += __shfl_down_sync(0xffffffff, val, offset);
    }
    return val;
}

__global__ void reduce_sq_kernel(const float* __restrict__ input,
                                 float* __restrict__ d_sum_sq,
                                 int n) {
    int tid = threadIdx.x;
    int idx = blockIdx.x * blockDim.x + tid;
    int stride = gridDim.x * blockDim.x;

    // float4 向量化累加平方和
    float sum = 0.0f;
    int vec_n = n >> 2;
    const float4* in4 = reinterpret_cast<const float4*>(input);
    for (int i = idx; i < vec_n; i += stride) {
        float4 v = in4[i];
        sum += v.x * v.x + v.y * v.y + v.z * v.z + v.w * v.w;
    }
    // 处理末尾不足 4 个的尾部元素
    if (idx == 0) {
        for (int i = vec_n << 2; i < n; ++i) {
            float v = input[i];
            sum += v * v;
        }
    }

    // 2. Block 内归约（Warp Shuffle + 仅 1 次 __syncthreads）
    __shared__ float warp_sums[32];
    int lane = tid & 31;
    int warp_id = tid >> 5;
    sum = warp_reduce_sum(sum);
    if (lane == 0) warp_sums[warp_id] = sum;
    __syncthreads();
    if (warp_id == 0) {
        float w = (lane < (BLOCK_SIZE >> 5)) ? warp_sums[lane] : 0.0f;
        w = warp_reduce_sum(w);
        if (lane == 0) atomicAdd(d_sum_sq, w);
    }
                                 }

// Pass 2：归一化并写回
__global__ void rms_norm_kernel(const float* __restrict__ input,
                                float* __restrict__ output,
                                const float* __restrict__ d_sum_sq,
                                float gamma, float beta, float eps, int n) {
    float inv_rms = rsqrtf((*d_sum_sq) / (float)n + eps);
    float scale = gamma * inv_rms;
    int idx = blockIdx.x * blockDim.x + threadIdx.x;
    int stride = gridDim.x * blockDim.x;
    int vec_n = n >> 2;
    const float4* in4 = reinterpret_cast<const float4*>(input);
    float4* out4 = reinterpret_cast<float4*>(output);
    for (int i = idx; i < vec_n; i += stride) {
        float4 v = in4[i];
        v.x = v.x * scale + beta;
        v.y = v.y * scale + beta;
        v.z = v.z * scale + beta;
        v.w = v.w * scale + beta;
        out4[i] = v;
    }
    if (idx == 0) {
        for (int i = vec_n << 2; i < n; ++i) {
            output[i] = input[i] * scale + beta;
        }
    }
}

// input, output are device pointers
extern "C" void solve(const float* input, float gamma, float beta, float* output, int N,
                      float eps) {
    if (N <= 0) return;

    static float* d_sum_sq = nullptr;
    if (!d_sum_sq) cudaMalloc(&d_sum_sq, sizeof(float));
    cudaMemset(d_sum_sq, 0, sizeof(float));

    // 采用 float4 向量化读取，所以这里右移 2 位，也就是 / 4；变成 float4
    int vec_n = N >> 2;
    int grid = (vec_n + BLOCK_SIZE - 1) / BLOCK_SIZE;
    grid = std::max(1, std::min(grid, 512));
    if (grid == 0) grid = 1;  // 防止 N < 4 时启动 0 个blocks


    reduce_sq_kernel<<<grid, BLOCK_SIZE>>>(input, d_sum_sq, N);
    rms_norm_kernel<<<grid, BLOCK_SIZE>>>(input, output, d_sum_sq, gamma, beta, eps, N);

                      }
