from utils.auxiliary_methods import get_BasicRotation_index, intersect, range_length
from utils.constants import RotationType, Axis

from .base import Base

from decimal import Decimal
import copy

class FFD(Base):
    def __init__(self, unfit_stop_setting = True, rotation_type = RotationType.BasicRotation):
        super().__init__(unfit_stop_setting, rotation_type)
    
    def addItem(self, bin, item, test=False):
        '''
        하나의 bin에 대해 item을 적재, 
        적재 가능하면 bin.items에 추가, 불가능하면 bin.unfit_items에 추가
        return: 적재 가능 여부

        참고한 코드의 packerFFD pack2Bin 역할.
        '''
        fitted = False

        if not bin.items:
            pivot = [0,0,0]
            fitted, loaded_item = self.checkPivot(bin, item, pivot)
            if fitted:
                if test:
                    return fitted
                self.enrollItem2Bin(bin, loaded_item)
            else:
                bin.unfit_items.append(item)
            return fitted

        for axis in range(0,3):
            # 배치되어있는 아이템의 모서리를 기준으로 놓을 수 있는지 체크
            items_in_bin = bin.items
            # items_in_bin에서 prior_item을 먼저 배치

            items_in_bin.sort(key=lambda x: (x.b_position[0], x.b_position[1], x.b_position[2]), reverse=False)

            for ib in items_in_bin:
                w, h, d = ib.getDimension()

                if axis == Axis.WIDTH:  # 0
                    pivot = [
                        ib.b_position[0] + w + bin.margin_x,
                        ib.b_position[1],
                        ib.b_position[2],
                    ]
                elif axis == Axis.HEIGHT:
                    pivot = [
                        ib.b_position[0],
                        ib.b_position[1] + h + bin.margin_y,
                        ib.b_position[2],
                    ]
                elif axis == Axis.DEPTH:
                    pivot = [ib.b_position[0], ib.b_position[1], ib.b_position[2] + d]

                fitted, loaded_item = self.checkPivot(bin, item, pivot)

                if fitted:
                    if test:
                        return fitted
                    self.enrollItem2Bin(bin, loaded_item)
                    return fitted

        if not fitted:
            bin.unfit_items.append(item)
            return fitted
        

    def checkPivot(self, bin, item, pivot):
        '''
        bin의 pivot위치에 item이 적재 가능한지 확인
        return: 적재 가능 여부

        참고한 코드의 bin_v3 putItem()

        return: 적재 가능 여부, 적재된 아이템(b_position, rotation_type업데이트된 아이템)
        '''
        fit = False
        bk_item = copy.deepcopy(item)

        # 탐색 시작
        bk_item.b_position = pivot

        if self._rotation_type == RotationType.All:
            rotate = RotationType.All

        elif self._rotation_type == RotationType.BasicRotation:
            rotation_index = get_BasicRotation_index(bk_item.rotation_type)
            rotate = RotationType.BasicRotation[rotation_index]

        elif self._rotation_type == RotationType.UnRotation:
            rotate = RotationType.UnRotation

        for r in range(len(rotate)):
            bk_item.rotation_type = r
            dimension = bk_item.getDimension()

            # pivot의 좌표가 음수이면 continue
            if pivot[0] < 0 or pivot[1] < 0 or pivot[2] < 0:
                continue

            # 크기가 bin을 벗어나는 경우 다음 아이템 방향으로 넘어감
            if (
                bin.width < pivot[0] + dimension[0]
                or bin.height < pivot[1] + dimension[1]
                or bin.depth < pivot[2] + dimension[2]
            ):
                continue
            
            # 일단 들어갈 공간은 있다고 가정하자.
            fit = True

            # 이미 해당 bin instance에 있는 아이템과 겹치는지 체크, 겹치면 fit = False
            for current_item_in_bin in bin.items:
                if intersect(current_item_in_bin, bk_item):
                    fit = False
                    break

            if fit == False:
                continue

            # 총 무게가 초과되는지 체크, 초과하면 fit = False
            if  bin.getTotalWeight() + bk_item.weight > bin.max_weight:
                fit = False
                return fit, bk_item


            # 위에 물건이 있을 경우 적재 경로를 막기때문에 fit = False
            pivot_x_start = pivot[0]
            pivot_x_end = pivot[0] + dimension[0]
            pivot_y_start = pivot[1]
            pivot_y_end = pivot[1] + dimension[1]
            pivot_z_start = pivot[2]
            pivot_z_end = pivot[2] + dimension[2]
            count = 0

            if pivot_z_start == Decimal(0): # 바닥에 적재 되는 경우 문제 없음
                bk_item.safety_factor = 1
            
            else:
                if bin.items != []:
                    for bininItem in bin.items:
                        i_x_start = bininItem.b_position[0]
                        i_x_end = bininItem.b_position[0] + bininItem.width
                        i_y_start = bininItem.b_position[1]
                        i_y_end = bininItem.b_position[1] + bininItem.height
                        i_z_start = bininItem.b_position[2]
                        i_z_end = bininItem.b_position[2] + bininItem.depth
                        
                        # pivot의 x,y축 범위에 이전 아이템이 걸쳐져 있거나, 더 크게 존재하는 경우
                        if ((pivot_x_start < i_x_start < pivot_x_end) or (pivot_x_start < i_x_end < pivot_x_end) or (i_x_start <= pivot_x_start and pivot_x_end <= i_x_end)) and ((pivot_y_start< i_y_start < pivot_y_end) or (pivot_y_start < i_y_end < pivot_y_end) or (i_y_start <= pivot_y_start and pivot_y_end <= i_y_end)):
                            # 아이템이 위치했을 때, 아이템의 상단 위에 아이템이 존재하면 fit = False
                            if i_z_start >= pivot_z_end:
                                    # print('위에 물건이 있어서 적재 불가능')
                                    fit = False
                                    break
                        
                        # pivot의 pivot_z_start보다 바로 아래에 아이템이 존재하지 않은 경우 지지면이 없어 안정성 우려 및 적재 효율을 위해, fit = False
                        if i_z_end == pivot_z_start:
                            range_length_x = range_length(pivot_x_start, pivot_x_end, i_x_start, i_x_end)
                            range_length_y = range_length(pivot_y_start, pivot_y_end, i_y_start, i_y_end)
                            if range_length_x == -1 or range_length_y == -1:
                                count += 1
                                continue
                            
                            # 지지면의 비율이 0.5보다 작은 경우 fit = False
                            safety_factor = range_length_x * range_length_y /(dimension[0] * dimension[1])
                            bk_item._safety_factor += safety_factor
                            if safety_factor < 0.5:
                                fit = False
                                break
        
                        else:
                            count += 1
                        
                    # 공중에 떠있는 경우
                    if count == len(bin.items):
                        fit = False
                        continue

            if fit: # rotation된 값 저장
                return fit, bk_item
            
        if fit: # rotation된 값 저장
            return fit, bk_item
        else:
            return fit, item
        
