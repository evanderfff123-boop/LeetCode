class Solution(object):
    def subarraySum(self, nums, k):
        """
        :type nums: List[int]
        :type k: int
        :rtype: int
        """
        cnt = defaultdict(int)
        cnt[0] = 1
        pre = 0
        ans = 0

        for x in nums:
            pre += x
            ans += cnt[pre - k]
            cnt[pre] += 1
        
        return ans
