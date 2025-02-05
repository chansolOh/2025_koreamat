import json
import os

def get_first_digit(number):
    """
    주어진 숫자의 첫 번째 자리를 반환하는 함수입니다.
    """
    return int(str(number).replace('.', '')[-1])




# m단위
def make_single_case(num_items=0, width=100, height=100, depth=100, unit='mm', dir=''):
    item_list = []
    for i in range(num_items):
        item = {}
        item['partno'] = '0'
        item['name'] = 'item_' + str(i)
        item['objshape'] = 'cube'
        item['width'] = width
        item['height'] = height
        item['depth'] = depth
        item['rotation_type'] = 0

        item['priority'] = 1
        item['updown'] = False
        item['color'] = '#40A578'

        # WHD 숫자의 맨 앞 자리만 가져와서 곱하여 weight 값으로 설정
        first_digit = int(str(get_first_digit(width)))

        weight = first_digit**3

        item['weight'] = weight
        item['loadbear'] = weight * 1000
        item['unit'] = unit

        item_list.append(item)

    os.makedirs(dir, exist_ok=True)  # 디렉토리가 없으면 생성
    with open(os.path.join(dir, f"single_case_{num_items}ea.json"), "w") as f:
        json.dump(item_list, f, indent=4)


if __name__ == '__main__':
    make_single_case(
        125,
        width = 300,
        height = 200,
        depth = 100,
        unit="mm",
        dir="/home/jinkyo/project/binpacking/planning/data",
    )
