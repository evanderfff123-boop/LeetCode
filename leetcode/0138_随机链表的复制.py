# Definition for a Node.
# class Node(object):
#     def __init__(self, x, next=None, random=None):
#         self.val = int(x)
#         self.next = next
#         self.random = random

class Solution(object):
    def copyRandomList(self, head):
        """
        :type head: Node
        :rtype: Node
        """
        # 建立原节点到新节点的映射
        mapping = {None: None}

        # 第一次遍历：创建所有新节点
        cur = head
        while cur:
            mapping[cur] = Node(cur.val)
            cur = cur.next

        # 第二次遍历：建立 next 和 random 的连接关系
        cur = head
        while cur:
            mapping[cur].next = mapping[cur.next]
            mapping[cur].random = mapping[cur.random]
            cur = cur.next

        # 返回新链表的头节点
        return mapping[head]
