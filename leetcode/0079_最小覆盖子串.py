from collections import defaultdict

class Solution(object):
    def minWindow(self, s, t):
        """
        :type s: str
        :type t: str
        :rtype: str
        """
        need = defaultdict(int)
        for ch in t:
            need[ch] += 1
        missing = len(t)

        left = 0
        best_start = 0
        best_len = float('inf')

        for right, ch in enumerate(s):
            if need[ch] > 0:
                missing -= 1
            need[ch] -= 1

            while missing == 0:
                if right - left + 1 < best_len:
                    best_len = right - left + 1
                    best_start = left
                
                d = s[left]
                need[d] += 1
                if need[d] > 0:
                    missing += 1
                left += 1

        if best_len == float('inf'):
            return ""
        return s[best_start : best_start + best_len]
