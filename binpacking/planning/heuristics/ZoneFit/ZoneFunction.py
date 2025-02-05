import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)  # heuristics 디렉토리를 경로에 추가
parent_dir = os.path.dirname(parent_dir)
sys.path.append(parent_dir)

from heuristics.ZoneFit.Zone import Zone
from item import Item
from decimal import Decimal


def get_init_zone(bin):
    """
    bin을 하나의 zone으로 초기화
    """
    return Zone(0, 0,0, bin.width, bin.height, bin.depth, 0, max_weight=bin.max_weight, name='init_zone')


def get_adjacent_zones(zone_list, zone):
    """
    zone_list에서 zone과 인접한 zone들을 반환.
    사선 접촉은 제외하며, 면을 공유하는 경우만 포함.
    """
    adjacent_zones = []
    zone_vertex = set(tuple(v) for v in zone.getVertex())  # 현재 zone의 꼭짓점을 집합으로 변환
    for sz in zone_list:
        if sz is zone:
            continue
        sz_vertex = set(tuple(v) for v in sz.getVertex())  # 비교할 zone의 꼭짓점을 집합으로 변환
        shared_vertices = zone_vertex & sz_vertex  # 두 zone의 공유된 꼭짓점 찾기

        if len(shared_vertices) < 4:
            continue  # 공유된 꼭짓점이 4개 미만이면 제외
        adjacent_zones.append(sz)

    return adjacent_zones


def place_item_in_zone(item, zone):
    """
    아이템과 zone의 교집합을 계산하여 배치하는 함수.
      - 완전히 들어가면 -> zone.store(item)
      - 일부 겹치면 -> child item 생성 및 store
      - 전혀 안 겹치면 -> 아무 동작 안 함
    """

    # Zone의 3D 범위
    Zx_min, Zy_min, Zz_min = zone.x, zone.y, zone.z
    Zw, Zh, Zd = zone.width, zone.height, zone.depth
    Zx_max, Zy_max = Zx_min + Zw, Zy_min + Zh
    # z축 범위 [0, Zd] 가정

    # Item의 3D 범위
    ix, iy, iz = item.b_position
    iw, ih, id_ = item.getDimension()
    x_min, x_max = ix, ix + iw
    y_min, y_max = iy, iy + ih
    z_min, z_max = iz, iz + id_

    # 교집합 계산
    rx_min = max(Zx_min, x_min)
    rx_max = min(Zx_max, x_max)
    ry_min = max(Zy_min, y_min)
    ry_max = min(Zy_max, y_max)
    rz_min = max(0,      z_min)
    rz_max = min(Zd,     z_max)

    # 유효 교집합 여부
    if (rx_min < rx_max) and (ry_min < ry_max) and (rz_min < rz_max):
        # 부분 or 완전 겹침
        fully_contained = (
            rx_min == x_min and rx_max == x_max and
            ry_min == y_min and ry_max == y_max and
            rz_min == z_min and rz_max == z_max
        )
        if fully_contained:
            # 완전히 들어감
            zone.store(item)


def addItem2Zone(zone, item):
    """
    단일 zone에 item을 추가.
    내부적으로 place_item_in_zone()를 호출하여 중복 로직 제거.
    """
    place_item_in_zone(item, zone)


def split_zone(zone, split_x, split_y, split_z):
    """
    zone을 (split_x, split_y, split_z) 기준으로 최대 5등분하여,
    원본 zone의 아이템을 각각 하위 zone에 분할 배치한다.

    전제 조건:
      - x < split_x < x + width
      - y < split_y < y + height
      - z < split_z < z + depth
      => 각 구역(width, height, depth)이 모두 > 0이 되어 최대 5개 sub-zone이 유효해짐.

    분할 후:
      - sub-zone1 ~ sub-zone8
      - 각 sub-zone에는 place_item_in_zone()를 통해 item이 부분 겹침이면 child Item 생성, 완전 겹침이면 그대로 store
      - 원본 zone은 items를 비운 뒤 반환
    """

    x, y, z = zone.x, zone.y, zone.z
    w, h, d = zone.width, zone.height, zone.depth

    # # 유효성 검사
    # if not (x < split_x <= x + w and y < split_y <= y + h and z < split_z <= z + d):
    #     raise ValueError("split_x, split_y, split_z must be within the original zone's boundaries.")

    # 원본 zone의 3D 범위: 
    #  (x, y, z) ~ (x+w, y+h, z+d)
    x1, x2 = x, x + w
    y1, y2 = y, y + h
    z1, z2 = z, z + d

    #-------------------------
    # 1) 5개 sub-zone 생성
    #-------------------------
    # subzone1: (x1, y1, z1) ~ (split_x, split_y, split_z)
    zone1 = Zone(
        x1, y1, z1,
        split_x - x1,
        split_y - y1,
        split_z - z1,
        name="subzone1"
    )
    # subzone2: (split_x, y1, z1) ~ (x2, split_y, split_z)
    zone2 = Zone(
        split_x, y1, z1,
        x2 - split_x,
        split_y - y1,
        d,
        name="subzone2"
    )
    # subzone3: (x1, split_y, z1) ~ (split_x, y2, split_z)
    zone3 = Zone(
        x1, split_y, z1,
        split_x - x1,
        y2 - split_y,
        d,
        name="subzone3"
    )
    # subzone4: (split_x, split_y, z1) ~ (x2, y2, split_z)
    zone4 = Zone(
        split_x, split_y, z1,
        x2 - split_x,
        y2 - split_y,
        d,
        name="subzone4"
    )

    # subzone5: (x1, y1, split_z) ~ (split_x, split_y, z2)
    zone5 = Zone(
        x1, y1, split_z,
        split_x - x1,
        split_y - y1,
        z2 - split_z,
        name="subzone5"
    )

    #-------------------------
    # 2) 두 가지 병합 시나리오 생성
    #-------------------------
    # 시나리오 A: subzone3 + subzone4 = subzone34
    subzone34 = merge_zones([zone3, zone4])
    subzone34.name = "subzone3"
    scenario_a = [zone1, zone2, subzone34, zone5]

    # 시나리오 B: subzone2 + subzone4 = subzone24
    subzone24 = merge_zones([zone2, zone4])
    subzone24.name = "subzone2"
    scenario_b = [zone1, subzone24, zone3, zone5]

    #-------------------------
    # 3) 아이템 분배 전에 원본 zone의 아이템 저장
    #-------------------------
    original_items = zone.items
    zone.items = []  # 원본 zone 비우기

    #-------------------------
    # 4) 각 시나리오의 leftover 최소값 계산
    #-------------------------
    def get_min_leftover(zones):
        return min(z.leftover for z in zones)

    min_leftover_a = get_min_leftover(scenario_a)
    min_leftover_b = get_min_leftover(scenario_b)

    #-------------------------
    # 5) 더 나은 시나리오 선택
    #-------------------------
    if min_leftover_a > min_leftover_b:
        final_zones = scenario_a
        selected_scenario = "A (merge subzone3 and subzone4)"
    else:
        final_zones = scenario_b
        selected_scenario = "B (merge subzone2 and subzone4)"

    print(f"Selected Scenario: {selected_scenario}")

    #-------------------------
    # 6) 최종 서브존들에 아이템 분배
    #-------------------------
    for item in original_items:
        for sz in final_zones:
            place_item_in_zone(item, sz)

    #-------------------------
    # 7) 최종 서브존 반환
    #-------------------------
    return final_zones


def merge_zones(zone_list):
    """
    zone_list에 있는 zone들을 병합하여 하나의 zone으로 반환.
    """
    if not zone_list:
        return None

    # 병합할 zone들의 좌표 범위 계산
    x_min = min(z.x for z in zone_list)
    y_min = min(z.y for z in zone_list)
    z_min = min(z.z for z in zone_list)
    x_max = max(z.x + z.width for z in zone_list)
    y_max = max(z.y + z.height for z in zone_list)
    z_max = max(z.depth for z in zone_list)

    # 병합된 zone 생성
    merged_zone = Zone(x_min, y_min, z_min, x_max - x_min, y_max - y_min, z_max, name='merged_zone')

    # 병합된 zone에 아이템들 추가
    for z in zone_list:
        merged_zone.items.extend(z.items)

    return merged_zone
