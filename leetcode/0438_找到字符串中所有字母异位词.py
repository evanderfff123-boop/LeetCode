class Solution(object):
    def findAnagrams(self, s, p):
        """
        :type s: str
        :type p: str
        :rtype: List[int]
        """
        n, m = len(s), len(p)
        if n < m:
            return []

        need = [0] * 26
        window = [0] * 26

        for i in range(0, m):
            need[ord(p[i]) - ord('a')] += 1
            window[ord(s[i]) - ord('a')] += 1

        res = []
        if window == need:
            res.append(0)
        
        for i in range(m, n):
            window[ord(s[i - m]) - ord('a')] -= 1
            window[ord(s[i]) - ord('a')] += 1
            if window == need:
                res.append(i - m + 1)
            
        return res
            
