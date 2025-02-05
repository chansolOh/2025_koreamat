class Node:
    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None
        self.height = 1  # 노드의 높이(리프 노드는 높이 1로 설정)

class AVLtree:
    def __init__(self):
        self.root = None

    def get_height(self, node: Node) -> int:
        """노드의 높이를 반환."""
        if node is None:
            return 0
        return node.height

    def get_balance(self, node: Node) -> int:
        """해당 노드의 왼쪽 서브트리와 오른쪽 서브트리의 높이 차(균형도)를 반환."""
        if node is None:
            return 0
        return self.get_height(node.left) - self.get_height(node.right)

    def update_height(self, node: Node):
        """노드의 높이를 현재 서브트리 상황에 맞게 갱신."""
        node.height = 1 + max(self.get_height(node.left), self.get_height(node.right))

    def rotate_right(self, z: Node) -> Node:
        """
        오른쪽 회전 (Right Rotation)
        회전 대상 노드 z를 기준으로 왼쪽 자식 y를 위로 올림.
        """
        y = z.left
        T3 = y.right

        # 회전 수행
        y.right = z
        z.left = T3

        # 높이 갱신
        self.update_height(z)
        self.update_height(y)

        return y  # 회전 후 y가 새로운 루트

    def rotate_left(self, z: Node) -> Node:
        """
        왼쪽 회전 (Left Rotation)
        회전 대상 노드 z를 기준으로 오른쪽 자식 y를 위로 올림.
        """
        y = z.right
        T2 = y.left

        # 회전 수행
        y.left = z
        z.right = T2

        # 높이 갱신
        self.update_height(z)
        self.update_height(y)

        return y  # 회전 후 y가 새로운 루트

    def _insert(self, node: Node, key: int) -> Node:
        """재귀적으로 삽입을 수행하고, AVL 균형을 맞춰 루트를 반환."""
        # 1) 일반 BST 삽입
        if node is None:
            return Node(key)

        if key < node.key:
            node.left = self._insert(node.left, key)
        elif key > node.key:
            node.right = self._insert(node.right, key)
        else:
            # 이미 같은 키가 있을 경우 여기서는 아무 처리 안 함
            return node

        # 2) 높이 갱신
        self.update_height(node)

        # 3) 균형도 확인 및 회전 처리
        balance = self.get_balance(node)

        # Left Left Case
        if balance > 1 and key < node.left.key:
            return self.rotate_right(node)

        # Right Right Case
        if balance < -1 and key > node.right.key:
            return self.rotate_left(node)

        # Left Right Case
        if balance > 1 and key > node.left.key:
            node.left = self.rotate_left(node.left)
            return self.rotate_right(node)

        # Right Left Case
        if balance < -1 and key < node.right.key:
            node.right = self.rotate_right(node.right)
            return self.rotate_left(node)

        return node

    def insert(self, key: int):
        """트리에 키를 삽입."""
        self.root = self._insert(self.root, key)

    def _get_min_value_node(self, node: Node) -> Node:
        """해당 서브트리에서 최소값(가장 왼쪽 노드)을 가진 노드를 찾는다."""
        if node is None or node.left is None:
            return node
        return self._get_min_value_node(node.left)

    def _delete(self, node: Node, key: int) -> Node:
        """재귀적으로 키를 삭제하고, AVL 균형을 맞춰 루트를 반환."""
        if node is None:
            return None

        if key < node.key:
            node.left = self._delete(node.left, key)
        elif key > node.key:
            node.right = self._delete(node.right, key)
        else:
            # 이 노드가 삭제 대상
            if node.left is None:
                return node.right
            elif node.right is None:
                return node.left
            else:
                # 양쪽 자식이 모두 있는 경우: 오른쪽 서브트리에서 최소값을 가져와 대체
                min_node = self._get_min_value_node(node.right)
                node.key = min_node.key
                node.right = self._delete(node.right, min_node.key)

        if node is None:
            return None

        # 높이 갱신
        self.update_height(node)

        # 균형도 확인 및 회전 처리
        balance = self.get_balance(node)

        # Left Left
        if balance > 1 and self.get_balance(node.left) >= 0:
            return self.rotate_right(node)

        # Left Right
        if balance > 1 and self.get_balance(node.left) < 0:
            node.left = self.rotate_left(node.left)
            return self.rotate_right(node)

        # Right Right
        if balance < -1 and self.get_balance(node.right) <= 0:
            return self.rotate_left(node)

        # Right Left
        if balance < -1 and self.get_balance(node.right) > 0:
            node.right = self.rotate_right(node.right)
            return self.rotate_left(node)

        return node

    def delete(self, key: int):
        """트리에서 키를 삭제."""
        self.root = self._delete(self.root, key)

    def find_closest(self, key: int) -> int:
        """
        트리 내에서 주어진 key와 가장 가까운 값을 찾아 반환.
        """
        current = self.root
        closest_key = None
        min_diff = float('inf')

        while current:
            diff = abs(current.key - key)
            if diff < min_diff:
                min_diff = diff
                closest_key = current.key

            if key < current.key:
                current = current.left
            elif key > current.key:
                current = current.right
            else:
                # exact match
                return current.key

        return closest_key

    def merge_nodes(self, key1: int, key2: int):
        """
        트리에 존재하는 key1, key2를 모두 삭제한 뒤,
        두 키의 합을 다시 트리에 삽입.
        예: 트리에 [1,2,3,4,5]가 있을 때, merge_nodes(1, 5) -> [2,3,4,6]
        """
        self.root = self._delete(self.root, key1)
        self.root = self._delete(self.root, key2)
        self.root = self._insert(self.root, key1 + key2)

    def _inorder_traversal(self, node, result_list):
        """
        중위 순회(In-order Traversal)를 수행하여 
        node.key를 오름차순으로 result_list에 담는다.
        """
        if node is not None:
            self._inorder_traversal(node.left, result_list)
            result_list.append(node.key)
            self._inorder_traversal(node.right, result_list)

    def get_sorted_keys(self) -> list:
        """
        트리 내부의 모든 노드 key를 정렬된 리스트로 반환.
        """
        result = []
        self._inorder_traversal(self.root, result)
        return result


if __name__ == "__main__":
    # 간단한 테스트
    avl = AVLtree()
    for num in [1, 2, 3, 4, 5]:
        avl.insert(num)

    print("현재 트리의 모든 노드(정렬):", avl.get_sorted_keys())  # [1, 2, 3, 4, 5]

    print("가장 가까운 값(7):", avl.find_closest(7))  # 5

    avl.merge_nodes(1, 5)   # 1,5 삭제 후, 6 삽입
    print("merge_nodes 후 트리(정렬):", avl.get_sorted_keys())  # [2, 3, 4, 6]

    print("가장 가까운 값(7):", avl.find_closest(7))  # 6

    avl.delete(3)
    print("3 삭제 후 트리(정렬):", avl.get_sorted_keys())  # [2, 4, 6]
