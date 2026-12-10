# 解法1: 前后缀最大值
class Solution(object):
    def trap(self, height):
        n = len(height)
        left_max = [0] * n
        left_max[0] = height[0]
        for i in range(1, n):
	          left_max[i] = max(left_max[i - 1], height[i])
	          
        right_max = [0] * n
        right_max[n - 1] = height[n - 1]
        for i in range(n - 2, -1, -1):
	        right_max[i] = max(right_max[i + 1], height[i])
	          
        ans = 0
        for i in range(n):
            ans += min(left_max[i], right_max[i]) - height[i]
        return ans


# 解法2: 左右指针法
class Solution(object):
    def trap(self, height):
        left, right = 0, len(height) - 1
        left_max = right_max = 0
        ans = 0

        while left < right:
            left_max = max(left_max, height[left])
            right_max = max(right_max, height[right])

            if left_max < right_max:
                ans += left_max - height[left]
                left += 1
            else:
                ans += right_max - height[right]
                right -= 1
        return ans

