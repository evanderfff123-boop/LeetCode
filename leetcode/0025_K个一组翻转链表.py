# Definition for singly-linked list.
# class ListNode(object):
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next
class Solution(object):
    def reverseKGroup(self, head, k):
        """
        :type head: Optional[ListNode]
        :type k: int
        :rtype: Optional[ListNode]
        """
        dummy = ListNode(0, head)
        group_prev = dummy

        while True:
            kth = group_prev
            for i in range(0, k):
                kth = kth.next
                if not kth:
                    return dummy.next
            
            group_next = kth.next

            # 翻转 [group_prev.next, kth]
            pre, cur = group_next, group_prev.next
            while cur != group_next:
                nxt = cur.next
                cur.next = pre
                pre = cur
                cur = nxt

            # 接回主链，group_prev 移到翻转后的组尾
            old_head = group_prev.next
            group_prev.next = kth
            group_prev = old_head

        return dummy.next
