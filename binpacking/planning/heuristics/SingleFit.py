from utils.auxiliary_methods import intersect, range_length
from utils.constants import RotationType

from .base import Base

from decimal import Decimal
import copy

class SingleFit(Base):
    def __init__(self, unfit_stop_setting = True, rotation_type = RotationType.BasicRotation):
        super().__init__(unfit_stop_setting, rotation_type)

        self.placement_list = []
        self.current_placement_index = 0
        self.max_item_num = 0
        self.main_rotation_type = 0
        self.main_nx = 0
        self.main_ny = 0
        self.main_nz = 0
        self.final_left_len_x = 0
        self.final_left_len_y = 0
    
    def addItem(self, bin, item):
        '''
        하나의 bin에 대해 item을 적재, 
        적재 가능하면 bin.items에 추가, 불가능하면 bin.unfit_items에 추가
        return: 적재 가능 여부
        '''
        fitted = False
        
        if self.placement_list == []:  # bin에 item을 배치할 수 있는 경우의 수를 계산하여 저장, index는 0으로 초기화
                    fitted = self.make_placement_list(bin, item)
                    self.current_placement_index = 0

        for i in range(self.current_placement_index, len(self.placement_list)):
            current_pivot = self.placement_list[i]
            fitted, loaded_item = self.checkPivot(bin, item, current_pivot)
            if fitted:
                self.current_placement_index = i
                self.enrollItem2Bin(bin, loaded_item)

                self.current_placement_index +=1
                return fitted

        if not fitted:
            bin.unfit_items.append(item)
            return fitted
    
    def make_placement_list(self,bin, item):
        """
        bin에 item을 배치할 수 있는 모든 경우의 수를 계산한다.
        bin_x >= item_x*n_x + bin.margin*(n_x-1)
        bin_y >= item_y*n_y + margin*(n_y-1)
        bin_z >= item_z*n_z이여야 한다.
        """ 
        if self._rotation_type == RotationType.BasicRotation:
            # bin에 아이템 1개라도 들어가는지 확인

            # 높이가 item의 높이보다 작은 경우는 아예 배치 불가능
            if bin.depth < item.depth:
                print('아이템이 bin의 높이보다 큽니다.')
                return False

            if bin.width < item.width or bin.height < item.height:
                # item의 가로, 세로 중 하나라도 bin의 가로, 세로보다 크면 회전해서 넣어야함                
                if bin.width >= item.height and bin.height >= item.width:   
                    self.main_rotation_type = 1
                    self.main_nx = int((bin.width - item.height) // (item.height + bin.margin_x)) + 1
                    self.main_ny = int((bin.height - item.width) // (item.width + bin.margin_y)) + 1
                    self.main_nz = int((bin.depth // item.depth))

                    case0_max_num = self.main_nx * self.main_ny * self.main_nz
                    self.final_left_len_x = bin.width - (self.main_nx -1) * (item.height + bin.margin_x) - item.height
                    self.final_left_len_y = bin.height - (self.main_ny -1) * (item.width + bin.margin_y) - item.width
                    
                    print(f'case0_max_num: {case0_max_num}')

                    # case0의 경우의 수를 self.placement_list에 저장
                    for k in range(self.main_nz):
                        for i in range(self.main_nx):
                            for j in range(self.main_ny):
                                pivot = [i * (item.height + bin.margin_x), j * (item.width + bin.margin_y), k * item.depth, RotationType.RT_HWD]
                                self.placement_list.append(pivot)
                else:
                    print('아이템이 bin의 가로, 세로보다 큽니다.')
                    return False
            
            else:
                # # case1: RotationType.RT_WHD 경우
                case1_num_x = int((bin.width - item.width) // (item.width + bin.margin_x)) + 1
                case1_num_y = int((bin.height - item.height) // (item.height + bin.margin_y)) + 1
                case1_num_z = int((bin.depth // item.depth))

                case1_left_x = bin.width - (case1_num_x -1) * (item.width + bin.margin_x) - item.width

                # 가로방향에서 남은 여분에 세로방향으로 넣을 수 있는 경우
                if case1_left_x < item.height:
                    case1_bonus_num_x = 0
                    case1_bonus_num_y = 0
                
                else:
                    case1_bonus_num_x = int((case1_left_x - item.height) // (item.height + bin.margin_x)) + 1
                    case1_bonus_num_y = int((bin.height - item.width) // (item.width + bin.margin_y)) + 1

                case1_max_num = case1_num_x * case1_num_y * case1_num_z + case1_bonus_num_x * case1_bonus_num_y * case1_num_z
                case1_final_left_x = case1_left_x - (case1_bonus_num_x) * (item.height + bin.margin_x)
                case1_final_left_y = min(bin.height - (case1_num_y -1) * (item.height + bin.margin_y) - item.height, bin.height - (case1_bonus_num_y) * (item.width + bin.margin_y))
                print(f'case1_max_num: {case1_max_num}')

                # case2: RotationType.RT_HWD 경우
                case2_num_x = int((bin.width - item.height) // (item.height + bin.margin_x)) + 1
                case2_num_y = int((bin.height - item.width) // (item.width + bin.margin_y)) + 1
                case2_num_z = int((bin.depth // item.depth))

                case2_left_x = bin.width - (case2_num_x -1) * (item.height + bin.margin_x) - item.height

                case2_max_num = case2_num_x * case2_num_y * case2_num_z
                print(f'case2_max_num: {case2_max_num}')

                # 두 케이스 비교 후 최대 개수가 나오는 경우의 수 선택
                if case1_max_num >= case2_max_num:
                    self.main_rotation_type = 0
                    self.main_nx = case1_num_x
                    self.main_ny = case1_num_y
                    self.main_nz = case1_num_z
                    self.final_left_len_x = case1_final_left_x
                    self.final_left_len_y = case1_final_left_y

                    # case1의 경우의 수를 self.placement_list에 저장
                    for k in range(self.main_nz):
                        for i in range(self.main_nx):
                            for j in range(self.main_ny):
                                pivot = [i * (item.width + bin.margin_x), j * (item.height + bin.margin_y), k * item.depth, RotationType.RT_WHD]
                                self.placement_list.append(pivot)
                    
                    # case1의 bonus 경우의 수를 self.placement_list에 저장
                    for k in range(self.main_nz):
                        for i in range(case1_bonus_num_x):
                            for j in range(case1_bonus_num_y):
                                pivot = [self.main_nx * (item.width + bin.margin_x) + i * (item.height + bin.margin_x), j * (item.width + bin.margin_y), k * item.depth, RotationType.RT_HWD]
                                self.placement_list.append(pivot)

                    
                else:
                    self.main_rotation_type = 1
                    self.main_nx = case2_num_x
                    self.main_ny = case2_num_y
                    self.main_nz = case2_num_z
                    self.final_left_len_x = case2_left_x
                    # 열이 1개 인경우 margin_y가 0이므로, final_left_len_y는 bin.height - item.width, 열이 1개가 아닌 경우는 margin_y를 더해줘야함
                    if case2_num_y == 1:
                        self.final_left_len_y = bin.height - item.width
                    else:
                        self.final_left_len_y =bin.height - (case2_num_y -1) * (item.width + bin.margin_y) - item.width

                    # case2의 경우의 수를 self.placement_list에 저장
                    for k in range(self.main_nz):
                        for i in range(self.main_nx):
                            for j in range(self.main_ny):
                                pivot = [i * (item.height + bin.margin_x), j * (item.width + bin.margin_y), k * item.depth, RotationType.RT_HWD]
                                self.placement_list.append(pivot)

            print(f'placement_list: {self.placement_list}')
            

    def checkPivot(self, bin, item, pivot):
        '''
        bin의 pivot위치에 item이 적재 가능한지 확인
        return: 적재 가능 여부

        참고한 코드의 bin_v3 putItem()
        '''
        fit = False
        bk_item = copy.deepcopy(item)

        # 탐색 시작
        bk_item.b_position = pivot

        bk_item.rotation_type = pivot[3]
        dimension = bk_item.getDimension()

        # pivot의 좌표가 음수이면 continue
        if pivot[0] < 0 or pivot[1] < 0 or pivot[2] < 0:
            return fit, bk_item

        # 크기가 bin을 벗어나는 경우 다음 아이템 방향으로 넘어감
        if (
            bin.width < pivot[0] + dimension[0]
            or bin.height < pivot[1] + dimension[1]
            or bin.depth < pivot[2] + dimension[2]
        ):
            return fit, bk_item
            
        # 일단 들어갈 공간은 있다고 가정하자.
        fit = True

        # 이미 해당 bin instance에 있는 아이템과 겹치는지 체크, 겹치면 fit = False
        for current_item_in_bin in bin.items:
            if intersect(current_item_in_bin, bk_item):
                fit = False
                return fit, bk_item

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
                    fit = False, bk_item
                    return fit

            if fit: # rotation된 값 저장
                return fit, bk_item
            
        if fit: # rotation된 값 저장
            return fit, bk_item
        
        else:
            return fit, item
        