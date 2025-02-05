from item import Item
from utils.auxiliary_methods import set2Decimal, get_BasicRotation_index, intersect, range_length
from utils.painter.painter_plot import PainterPlot
from utils.constants import RotationType, Axis

import numpy as np
from decimal import Decimal

class Base:
    def __init__(self, unfit_stop_setting = True, rotation_type = RotationType.BasicRotation):
        self._unfit_stop_setting = unfit_stop_setting
        self._rotation_type = rotation_type
    
    def stack(self, bin, item_list):
        '''
        bin에 아이템을 적재
        -> bin._items와 bin._unfit_items에 아이템 추가됨. 각 리스트에 담긴 item class는 b_position에 위치 정보를 가지고 있음.

        각 아이템들의 pivot을 생성
        '''
        # 코너에 보호용 큐브 추가
        if bin.corner != 0 and not bin.items:
            corner_list = self.addCorner(bin)
            for i in range(len(corner_list)):
                self.putCorner(bin, i, corner_list[i])

        # 아이템 리스트 적재
        for item in item_list:
            fitted = self.addItem(bin, item)
            if not fitted and self._unfit_stop_setting:
                break

        return bin.unfit_items

    def enrollItem2Bin(self, bin, item):
        bin.store(item)
        
    def addCorner(self, bin):
        '''
        bin에 corner 추가
        '''
        if bin.corner != 0:
            corner = set2Decimal(bin.corner)
            corner_list = [Item(
                    partno = f'corner{i}',
                    name = f'corner{i}',
                    objshape = 'cube',
                    width = corner,
                    height = corner,
                    depth = corner,
                    rotation_type= 0,
                    priority = 0,
                    updown = False,
                    options = {'color': '#000000'},
                    weight = 0,
                    loadbear = 0,
                    unit = bin.unit
                )
                for i in range(8)]

            return corner_list
        
    def putCorner(self, bin, idx, corner):
        '''
        corner를 bin에 적재
        '''
        x = set2Decimal(bin.width - corner.width)
        y = set2Decimal(bin.height - corner.height)
        z = set2Decimal(bin.depth - corner.depth)

        pos = [[0, 0, 0], [0, 0, z], [0, y, z], [0, y, 0],
            [x, y, 0], [x, 0, 0], [x, 0, z], [x, y, z]]
        corner.b_position = pos[idx]
        bin.items.append(corner)
