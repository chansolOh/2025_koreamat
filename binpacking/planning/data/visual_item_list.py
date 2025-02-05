import sys
import os

# visual_item_list.py 파일 기준, 두 단계 상위로 올라가면 planning 디렉토리 위치
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)  # planning 디렉토리를 경로에 추가

from item import Item
from bin import Bin


import json
import os
from decimal import Decimal
import matplotlib
import matplotlib.pyplot as plt
import numpy as np

from item import Item
from bin import Bin

def visualize_upto_partno(json_file, partno):
    # JSON에서 아이템 리스트 로드
    with open(json_file, 'r') as f:
        data = json.load(f)

    # 지정한 partno까지 아이템 선택
    # data는 이미 sort된 형태라고 가정 (partno: 0,1,2,...)
    # partno까지만 slicing
    subset = data[:partno+1]  # partno inclusive
    
    # bin의 크기를 추정 (아이템의 max x+width, max y+height, max z+depth 로 계산)
    max_x = 0
    max_y = 0
    max_z = 0
    for it in subset:
        x, y, z = it["b_position"]
        w, h, d = it["width"], it["height"], it["depth"]
        max_x = max(max_x, x+w)
        max_y = max(max_y, y+h)
        max_z = max(max_z, z+d)

    # Bin 생성
    bin_obj = Bin(width=max_x, height=max_y, depth=max_z, name='visual_bin', unit='mm', max_weight=1000000)

    # 아이템 생성 및 bin에 추가
    # 마지막 아이템은 다른 색(예: 'red'), 나머지 아이템은 'blue'로 표시
    last_partno = subset[-1]["partno"]
    for it in subset:
        color = 'blue'
        if str(it['partno']) == str(last_partno):
            color = 'red'  # 마지막 아이템 다른색
        item_obj = Item(
            partno = it["partno"],
            name = it["name"],
            objshape = it["objshape"],
            width = it["width"],
            height = it["height"],
            depth = it["depth"],
            rotation_type = it["rotation_type"],
            priority = it["priority"],
            updown = it["updown"],
            weight = it["weight"],
            loadbear = it["loadbear"],
            unit = it["unit"],
            b_position = it["b_position"],
            options = {'color': color}
        )
        bin_obj.items.append(item_obj)

    # PainterPlot 이용해 시각화
    from utils.painter.painter_plot import PainterPlot
    painter = PainterPlot(bin_obj)
    # items만 시각화하는 함수: plotBoxAndItems() 사용
    # zones 전달하지 않으므로 빈 리스트 전달
    painter.plotBoxAndItems(
        title = f"upto_partno_{partno}",
        alpha = 0.2,
        write_num = True,
        fontsize = 8,
        save = False,
        show = True
    )

if __name__ == "__main__":
    # 예시 json 파일 경로
    json_file = "/home/jinkyo/project/binpacking/planning/data/trainset.json_bin450450200_seed7.json"
    # 예: partno=10 까지 시각화, 10번 아이템 빨간색
    visualize_upto_partno(json_file, partno=1)