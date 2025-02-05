# import sys
# import os

# current_dir = os.path.dirname(os.path.abspath(__file__))
# parent_dir = os.path.dirname(current_dir)
# sys.path.append(parent_dir)  # heuristics 디렉토리를 경로에 추가
# # planning 디렉토리를 경로에 추가
# parent_dir = os.path.dirname(parent_dir)
# sys.path.append(parent_dir)

from utils.constants import RotationType

from heuristics.base import Base
from heuristics.FFD import FFD
from heuristics.ZoneFit.ZoneAVLtree import ZoneAVLTree
from heuristics.ZoneFit.Zone import Zone
from heuristics.ZoneFit.ZoneFunction import get_init_zone, merge_zones, split_zone, addItem2Zone

from utils.painter.painter_plot import PainterPlot

import copy


class ZoneFit(Base):
    def __init__(self, unfit_stop_setting=True, rotation_type=RotationType.BasicRotation):
        super().__init__(unfit_stop_setting, rotation_type)
        self.tree = ZoneAVLTree()    # Zone 객체를 AVL 트리에 저장

        self.bin = None
        self.item_list = None

    def stack(self, bin, item_list):
        '''
        ZoneFit을 실행하는 메인 함수

        input: bin, item_list
        
        실행 되어야할 것:
        self.bin의 bin.items와 bin.unfit_items에 packing 결과 저장
        items는 b_position, rotation_type, options가 적재된 위치의 값으로 업데이트 되어야 함
        '''
        self.bin = bin  # bin에 대한 정보 저장, 전역 변수로 사용
        self.item_list = item_list # item_list에 대한 정보 저장, 전역 변수로 사용

        init_zone = get_init_zone(self.bin)  # bin을 하나의 zone으로 초기화
        self.tree.insert(init_zone)

        print('init_zone:', init_zone)
        print('---------------------------------')
        i = 0
        for item in self.item_list:
            ffd = FFD(self._unfit_stop_setting, self._rotation_type)
            item_leftover = item.getVolume()  # item의 남은 공간 계산
            zone_list = self.tree.find_zones_by_leftover_at_least(item_leftover)  # zone을 넓이순으로 정렬
            for zone in zone_list:
                fitted, loaded_item = ffd.checkPivot(zone, item, [0,0,0])  # item을 zone에 적재 가능한지 확인
                if fitted:
                    # item의 b_position을 zone만큼 translate
                    loaded_item.b_position[0] += zone.x
                    loaded_item.b_position[1] += zone.y
                    loaded_item.b_position[2] += zone.z
                    # item을 bin에 추가
                    self.bin.store(loaded_item)
                    # zone을 분할
                    w, h, d = loaded_item.getDimension()
                    split_zone_list = split_zone(zone, zone.x + w, zone.y + h, zone.z +d)
                    self.tree.delete(zone)
                    for sz in split_zone_list[1:]:  # 첫번째 zone은 이미 item으로 채워졌으므로 제외
                        self.tree.insert(sz)

                    painter = PainterPlot(self.bin)
                    painter.plotZonesAndItems(self.tree.get_sorted_zones(), 
                        title=f'result_{i}_{bin.name}', 
                        alpha=0.2, 
                        write_num=True, 
                        fontsize=8, 
                        save=True,
                        show=True)
                    i+=1
                    break

            if not fitted:
                self.bin.unfit_items.append(item)
                if self._unfit_stop_setting:
                    break

        # test_zone = result[0]  # 정렬된 zone 중 첫 번째 zone 선택

        # split_zone_list = split_zone(test_zone, 200,200,100)
        # for i, sz in enumerate(split_zone_list, start=1):
        #     print(f"Subzone{i}: w={sz.width}, h={sz.height}, d={sz.depth}, leftover={sz.leftover}")

        # self.tree.delete(test_zone)
        # for sz in split_zone_list:
        #     self.tree.insert(sz)

        

        self.tree.printTree()





  



if __name__ == "__main__":


    ZoneFit = ZoneFit()
    ZoneFit.stack()