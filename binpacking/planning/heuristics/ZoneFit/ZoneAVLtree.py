from .Zone import Zone
import numpy as np
import copy


class ZoneNode:
    def __init__(self, zone):
        self.zone = zone      # 노드가 담고 있는 Zone 객체
        self.left = None      # 왼쪽 자식
        self.right = None     # 오른쪽 자식
        self.height = 1       # AVL 트리 높이 계산을 위한 필드

class ZoneAVLTree:
    def __init__(self):
        self.root = None

    #########################
    # 유틸 메서드
    #########################
    def get_height(self, node: ZoneNode) -> int:
        if node is None:
            return 0
        return node.height

    def get_balance(self, node: ZoneNode) -> int:
        if node is None:
            return 0
        return self.get_height(node.left) - self.get_height(node.right)

    def update_height(self, node: ZoneNode):
        node.height = 1 + max(self.get_height(node.left), self.get_height(node.right))

    def rotate_right(self, z: ZoneNode) -> ZoneNode:
        y = z.left
        T3 = y.right

        # 회전
        y.right = z
        z.left = T3

        # 높이 갱신
        self.update_height(z)
        self.update_height(y)

        return y

    def rotate_left(self, z: ZoneNode) -> ZoneNode:
        y = z.right
        T2 = y.left

        # 회전
        y.left = z
        z.right = T2

        # 높이 갱신
        self.update_height(z)
        self.update_height(y)

        return y

    #########################
    # Zone 비교용 메서드
    #########################
    def _compare_zones(self, z1, z2):
        """
        leftover가 기준:
          z1.leftover < z2.leftover => -1
          z1.leftover > z2.leftover => +1
          같다면 (x, y, z) 순서대로 비교
        """
        if z1.leftover < z2.leftover:
            return -1
        elif z1.leftover > z2.leftover:
            return 1
        else:
            # leftover 같다면, x → y 순
            if z1.x < z2.x:
                return -1
            elif z1.x > z2.x:
                return 1
            else:
                if z1.y < z2.y:
                    return -1
                elif z1.y > z2.y:
                    return 1
                else:
                    if z1.z < z2.z:
                        return -1
                    elif z1.z > z2.z:
                        return 1
                    else:
                        return 0


    #########################
    # 삽입
    #########################
    def _insert(self, node: ZoneNode, zone) -> ZoneNode:

        # -------------------------
        # 0) Zone의 유효성 검사
        # -------------------------
        if zone.width <= 0 or zone.height <= 0 or zone.depth <= 0:
            print(f"Invalid Zone detected and skipped: {zone}")
            return node  # 유효하지 않은 Zone은 삽입하지 않고 현재 노드 반환
        
        if node is None:
            return ZoneNode(zone)

        comp_result = self._compare_zones(zone, node.zone)
        if comp_result < 0:
            node.left = self._insert(node.left, zone)
        elif comp_result >= 0:
            node.right = self._insert(node.right, zone)

        # 높이 갱신
        self.update_height(node)
        # 균형도 확인
        balance = self.get_balance(node)

        # Left Left
        if balance > 1 and self._compare_zones(zone, node.left.zone) < 0:
            return self.rotate_right(node)

        # Right Right
        if balance < -1 and self._compare_zones(zone, node.right.zone) > 0:
            return self.rotate_left(node)

        # Left Right
        if balance > 1 and self._compare_zones(zone, node.left.zone) > 0:
            node.left = self.rotate_left(node.left)
            return self.rotate_right(node)

        # Right Left
        if balance < -1 and self._compare_zones(zone, node.right.zone) < 0:
            node.right = self.rotate_right(node.right)
            return self.rotate_left(node)

        return node

    def insert(self, zone):
        self.root = self._insert(self.root, zone)

    #########################
    # 삭제
    #########################
    def _get_min_value_node(self, node: ZoneNode):
        current = node
        while current.left:
            current = current.left
        return current

    def _delete(self, node: ZoneNode, zone) -> ZoneNode:
        if node is None:
            return node

        comp_result = self._compare_zones(zone, node.zone)
        if comp_result < 0:
            node.left = self._delete(node.left, zone)
        elif comp_result > 0:
            node.right = self._delete(node.right, zone)
        else:
            # 노드가 삭제 대상
            if node.left is None:
                return node.right
            elif node.right is None:
                return node.left
            else:
                # 양쪽 자식 다 있는 경우 -> 오른쪽 서브트리 최소 노드 치환
                min_node = self._get_min_value_node(node.right)
                node.zone = min_node.zone
                node.right = self._delete(node.right, min_node.zone)

        if node is None:
            return None

        self.update_height(node)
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

    def delete(self, zone):
        self.root = self._delete(self.root, zone)

    #########################
    # 중위순회 (leftover 오름차순)
    #########################
    def _inorder_traversal(self, node, result_list):
        if node:
            self._inorder_traversal(node.left, result_list)
            result_list.append(node.zone)
            self._inorder_traversal(node.right, result_list)

    def get_sorted_zones(self):
        """
        leftover(작은->큰), leftover 같으면 (x,y) 순으로 정렬된 Zone 리스트
        """
        result = []
        self._inorder_traversal(self.root, result)
        return result
    


    #########################
    # 두 Zone 병합
    #########################
    @staticmethod
    def merge_two_zones(zone1, zone2):
        """
        zone1, zone2를 병합해 새로운 zone을 반환.
        - x, y는 최소값 선택
        - width, height, depth, max_weight : 각각 합산
        - direction = 0, available = True
        - unit은 동일하다고 가정하여 zone1 기준
        - items 도 합집합(중복 제거 필요시 set 변환 후 다시 리스트)
        """
        new_x = min(zone1.x, zone2.x)
        new_y = min(zone1.y, zone2.y)

        new_width = zone1.width + zone2.width
        new_height = zone1.height + zone2.height
        new_depth = max(zone1.depth, zone2.depth)  # depth는 큰 값 선택
        new_max_weight = zone1.max_weight + zone2.max_weight

        new_direction = 0
        new_available = True
        new_unit = zone1.unit  # 동일하다고 가정
        new_name = f"{zone1.name}_merged_{zone2.name}"

        # items 합집합 (단순히 리스트 연결; 중복 제거 필요하면 set 사용)
        merged_items = list(set(zone1.items + zone2.items))

        # 새 Zone 생성
        new_zone = Zone(
            x=new_x,
            y=new_y,
            width=new_width,
            height=new_height,
            depth=new_depth,  # depth는 동일하다고 가정
            direction=new_direction,
            available=new_available,
            unit=new_unit,
            max_weight=new_max_weight,
            name=new_name,
        )
        new_zone.margin_x = zone1.margin_x
        new_zone.margin_y = zone1.margin_y
        new_zone.leftover = zone1.leftover + zone2.leftover
        # items, fit_items 갱신
        new_zone.items = copy.deepcopy(merged_items)

        return new_zone

    def merge_zones(self, zone1, zone2):
        """
        트리에 이미 zone1, zone2가 들어있다고 가정하고,
        둘을 삭제한 뒤 merge_two_zones()로 병합 zone을 만든 다음 다시 삽입
        """
        # 먼저 zone1, zone2를 트리에서 제거
        self.delete(zone1)
        self.delete(zone2)

        # 두 Zone 병합
        merged_zone = self.merge_two_zones(zone1, zone2)

        # 병합된 Zone을 다시 트리에 삽입
        self.insert(merged_zone)

    def printTree(self):
        """
        트리 출력 (디버깅용)
        """
        def _print_tree(node, level):
            if node:
                _print_tree(node.left, level + 1)
                print()
                print(f"{node.zone}")
                print()
                _print_tree(node.right, level + 1)

        _print_tree(self.root, 0)


    def _inorder_traversal(self, node, result_list):
        if node:
            self._inorder_traversal(node.left, result_list)
            result_list.append(node.zone)
            self._inorder_traversal(node.right, result_list)

    def get_sorted_zones(self):
        """
        leftover(작은->큰), leftover 같으면 (x,y) 순으로 정렬된 Zone 리스트
        """
        result = []
        self._inorder_traversal(self.root, result)
        return result
    
    def find_zone(self, target_zone):
        """
        target_zone과 leftover, x, y가 모두 동일한 Zone을 트리에서 찾아 반환.
        없으면 None을 반환.
        """
        current = self.root
        while current is not None:
            comp = self._compare_zones(target_zone, current.zone)
            if comp == 0:
                # leftover, x, y 모두 같은 경우
                return current.zone
            elif comp < 0:
                current = current.left
            else:
                current = current.right

        return None
    
    def find_zones_by_leftover_at_least(self, min_leftover):
        """ leftover >= min_leftover 인 zone들을 리스트로 반환 """
        result = []
        self._collect_by_leftover_at_least(self.root, min_leftover, result)
        return result

    def _collect_by_leftover_at_least(self, node, min_leftover, result):
        if not node:
            return
        # node.zone.leftover 확인
        if node.zone.leftover >= min_leftover:
            # 왼쪽 서브트리에도 leftover가 min_leftover 이상인 노드가 있을 수 있으므로 검색
            self._collect_by_leftover_at_least(node.left, min_leftover, result)
            # 현재 node도 조건 충족 -> 추가
            result.append(node.zone)
            # 오른쪽 서브트리는 당연히 leftover >= min_leftover
            self._collect_by_leftover_at_least(node.right, min_leftover, result)
        else:
            # node.zone.leftover < min_leftover 이면, 왼쪽 서브트리는 더 작을 수 있으니 볼 필요가 없고,
            # 오히려 오른쪽 서브트리는 leftover가 클 수 있음 -> 오른쪽 서브트리만 검색
            self._collect_by_leftover_at_least(node.right, min_leftover, result)

    def find_zones_in_xy_range(self, x_min, x_max, y_min, y_max):
        result = []
        def dfs(node):
            if not node:
                return
            dfs(node.left)
            z = node.zone
            if (z.x >= x_min and z.x + z.width <= x_max and
                z.y >= y_min and z.y + z.height <= y_max):
                result.append(z)
            dfs(node.right)
        dfs(self.root)
        return result
