from decimal import Decimal
from .constants import Axis
from .constants import RotationType

def rectIntersect(item1, item2, x, y):
    d1 = item1.getDimension()
    d2 = item2.getDimension()

    cx1 = item1.b_position[x] + d1[x]/2
    cy1 = item1.b_position[y] + d1[y]/2
    cx2 = item2.b_position[x] + d2[x]/2
    cy2 = item2.b_position[y] + d2[y]/2

    ix = max(cx1, cx2) - min(cx1, cx2)
    iy = max(cy1, cy2) - min(cy1, cy2)

    return ix < (d1[x]+d2[x])/2 and iy < (d1[y]+d2[y])/2


def rectIntersect_not_rotation(item1, item2, x, y):
    d1 = item1.getDimension_not_rotation()
    d2 = item2.getDimension_not_rotation()

    cx1 = item1.b_position[x] + d1[x]/2
    cy1 = item1.b_position[y] + d1[y]/2
    cx2 = item2.b_position[x] + d2[x]/2
    cy2 = item2.b_position[y] + d2[y]/2

    ix = max(cx1, cx2) - min(cx1, cx2)
    iy = max(cy1, cy2) - min(cy1, cy2)

    return ix < (d1[x]+d2[x])/2 and iy < (d1[y]+d2[y])/2


def intersect(item1, item2):
    return (
        rectIntersect(item1, item2, Axis.WIDTH, Axis.HEIGHT) and
        rectIntersect(item1, item2, Axis.HEIGHT, Axis.DEPTH) and
        rectIntersect(item1, item2, Axis.WIDTH, Axis.DEPTH)
    )


def getLimitNumberOfDecimals(number_of_decimals):
    return Decimal('1.{}'.format('0' * number_of_decimals))


def set2Decimal(value, number_of_decimals=2):
    number_of_decimals = getLimitNumberOfDecimals(number_of_decimals)

    return Decimal(value).quantize(number_of_decimals)

def range_length(pivot_start, pivot_end, i_start, i_end):
    """
    pivot의 범위에서 i의 범위가 어디에 속하는지 계산해주는 함수
    """
    # 1. i_start,i_end가 pivot_start 보다 작거나 같은 경우 -> out of range : return -1
    if i_start <= pivot_start and i_end <= pivot_start:
        return -1
    
    # 6. i_start,i_end가 pivot_end보다 같거나 큰 경우
    elif i_start >= pivot_end and i_end >= pivot_end:
        return -1
    
    # 2. i_start이 pivot_start보다 작고 i_end이 pivot_end보다 작거나 같은 경우 -> i_start값을 pivot_start로 변경
    elif i_start < pivot_start and i_end <= pivot_end:
        length = i_end - pivot_start
        return length
    
    # 3. i_start이 pivot_start보다 작고 i_end이 pivot_end보다 큰 경우 -> i_start값을 pivot_start로 변경, i_end값을 pivot_end로 변경
    elif i_start < pivot_start and i_end > pivot_end:
        length = pivot_end - pivot_start
        return length
    
    # 4. i_start가 pivot_start와 같거나 크고 i_end이 pivot_end보다 작거나 같은 경우
    elif i_start >= pivot_start and i_end <= pivot_end:
        length = i_end - i_start
        return length
    
    # 5. i_start가 pivot_start와 크고 i_end이 pivot_end보다 큰 경우 -> i_end값을 pivot_end로 변경
    elif i_start >= pivot_start and i_end > pivot_end:
        length = pivot_end - i_start
        return length
    

    else:
        return 0
    
    
def get_BasicRotation_index(num):
    """
    item.rotation_type이 포함된 BasicRotation 리스트의 인덱스를 반환합니다.
    """
    for index, rotation_group in enumerate(RotationType.BasicRotation):
        if num in rotation_group:
            return index
    return 0  # 만약 item.rotation_type이 어느 그룹에도 속하지 않으면 0 반환


def cross_decimal(v1, v2):
    """
    Decimal 객체를 포함하는 두 벡터의 외적을 계산합니다.
    """
    return [
        v1[1] * v2[2] - v1[2] * v2[1],
        v1[2] * v2[0] - v1[0] * v2[2],
        v1[0] * v2[1] - v1[1] * v2[0]
    ]
