import json
import random
import sys
from BBin_edit import Bin
from item import Item
from utils.constants import RotationType

from utils.painter.painter_plot import PainterPlot

class Packer:
    '''
    planning의 주요 클래스
    1. bin, item을 관리
    2. packing 알고리즘 관리
    3. packing 실행
    '''
    def __init__(self, *args, **kwargs):
        self.reset()

        self.problem = kwargs.get('problem', 'online_given_type')  # online_given_type: 주어진 item type_list 중에서 random하게 item을 생성하여 packing, offline: 주어진 item list를 packing
        self.offline_item_path = kwargs.get('offline_item_path', None)
        self.online_item_type_path = kwargs.get('online_item_type_path', None)

        self.bin_path = kwargs.get('bin_path', None)
        self.rotation_type = kwargs.get('rotation_type', RotationType.BasicRotation)  # packingModel에 필요한 회전 타입
        
        self.model_name = kwargs.get('model', 'FFD')  # packingModel: input으로 bin, item_list 를 주면 output으로 packing된 bin을 반환
        self.random_num = kwargs.get('random_num', 10)  # online_given_type일 때, random하게 생성할 item의 개수
        self.validate()
        self._load_bin_data()
        
        if self.problem == 'offline':
            # offline_path가 str이면 파일을 읽어서 items, bins에 저장
            self.offline_list = self._load_offline_data()

        elif self.problem == 'online_given_type':
            # online_item_type_list를 읽어서 items에 저장
            self._load_online_item_type_data()
                


        self.unfit_stop_setting = kwargs.get('unfit_stop_setting', True)    # True: unfit아이템이 생기면 packing 중단, False: unfit아이템은 list에 추가하고 다음 아이템으로 packing 계속
        self.order_setting = kwargs.get('order_setting', True)  # True: packing 전에 아이템을 우선순위에 따라 정렬, False: packing 전에 아이템을 정렬하지 않음
        
        self.setModel()

    def reset(self):
        self.bins = []  # bin의 상태 정보 클래스 Bin을 담는 리스트
        self.items = [] # item의 상태 정보 클래스 Item을 담는 리스트
        self.unfit_items = []   # packing 중에 unfit이 발생하면 저장하는 리스트
        self._items_num = 0 # item의 개수
        self.item_types = []    # item의 종류

    def validate(self):
        # bin_path는 필수 입력값
        if self.bin_path is None:
            raise ValueError("Packer(): 'bin_path' is a required field.")
        if self.problem == 'offline':
            # self.offline_path가 없으면 에러 발생
            if self.offline_item_path is None:
                raise ValueError("Packer(): if problem is offline, 'offline_item_path' is a required field.")
            # offline_path가 str이 아니면 에러 발생
            if not isinstance(self.offline_item_path, str):
                raise TypeError("Packer(): 'offline_item_path' must be a string.")
            
            # offline_path의 포멧이 '.txt', '.csv', '.json'이 아니면 에러 발생
            if not self.offline_item_path.endswith(('.txt', '.csv', '.json')):
                raise ValueError("Packer(): 'offline_item_path' must be a file with '.txt', '.csv', '.json' format.")
            
        elif self.problem == 'online_given_type':
            # online_item_type_list가 없으면 에러 발생
            if self.online_item_type_path is None:
                raise ValueError("Packer(): if problem is online_given_type, 'online_item_type_path' is a required field.")
            # online_item_type_path가 str이 아니면 에러 발생
            if not isinstance(self.online_item_type_path, str):
                raise TypeError("Packer(): 'online_item_type_path' must be a string.")
            # online_item_type_pathdml 포멧이 '.txt', '.csv', '.json'이 아니면 에러 발생
            if not self.online_item_type_path.endswith(('.txt', '.csv', '.json')):
                raise ValueError("Packer(): 'online_item_type_path' must be a file with '.txt', '.csv', '.json' format.")
            
        # self.rotation_type이 RotationType에 정의된 값이 아니면 에러 발생
        rotation_type_list = [RotationType.All, RotationType.UnRotation, RotationType.BasicRotation]
        if self.rotation_type not in rotation_type_list:
            raise ValueError("Packer(): 'rotation_type' must be one of ['Rotation.All', 'Rotation.UnRotation', 'Rotation.BasicRotation'].")


    def _load_bin_data(self):
        '''bin_path로부터 bins를 읽어온 뒤, Bin 객체로 변환하여 저장'''
        try:
            with open(self.bin_path, 'r') as file:
                bin_list = json.load(file)
                print("Loaded bins:", bin_list)
            
            for bin in bin_list:
                self.addBin(Bin(**bin))
            
            return bin_list
        
        except FileNotFoundError:
            print(f"Error: File {self.bin_path} not found.")

    def _load_offline_data(self):
        '''offline_path로부터 items, bins를 읽어온 뒤, Item, Bin 객체로 변환하여 저장'''
        try:
            with open(self.offline_item_path, 'r') as file:
                if self.offline_item_path.endswith('.json'):
                    item_list = json.load(file)
                elif self.offline_item_path.endswith('.txt'):
                    item_list = file.read().splitlines()
                elif self.offline_item_path.endswith('.csv'):
                    item_list = file.read().split(',')
                # print("Loaded items:", item_list)

            for item in item_list:
                item['b_position'] = [0,0,0]

                if isinstance(item, dict):
                    self.addItem(Item(**item))
                elif isinstance(item, str):
                    self.addItem(Item(item))
                else:
                    raise ValueError("Error: item must be a dictionary or a string.")
            
            return item_list

            
        except FileNotFoundError:
            print(f"Error: File {self.offline_item_path} not found.")
            return None
        
    def _load_online_item_type_data(self):
        """online_item_type_list를 읽어온 뒤, Item 객체로 변환하여 저장
        그리고 사용자 입력을 통해 랜덤 아이템을 생성하여 self.items에 추가"""
        try:
            with open(self.online_item_type_path, 'r') as file:
                if self.online_item_type_path.endswith('.json'):
                    item_type_list = json.load(file)
                elif self.online_item_type_path.endswith('.txt'):
                    item_type_list = file.read().splitlines()
                elif self.online_item_type_path.endswith('.csv'):
                    item_type_list = file.read().split(',')
            
            for item in item_type_list:
                item['b_position'] = [0,0,0]
                self.item_types.append(Item(**item))

            # 사용자에게 랜덤 아이템 수를 입력받음

            random_item_num = self.random_num


            # 사용자에게 아이템 분포를 입력받음
            print("아이템의 분포를 지정해주세요.")
            print(f"입력하지 않으시면 모든 아이템이 동일한 분포로 랜덤하게 생성됩니다.")
            print("또한, 'r'을 입력하면 분포마저도 랜덤으로 생성됩니다.")
            print(f"(아이템 종류: {len(self.item_types)}개)")

            item_distribution = []
            user_input = "r"
            # user_input = input(f"{len(self.item_types)}개의 분포값을 리스트 형식으로 입력해주세요 (예: 3,2,1 또는 'r'): 'r'일 경우 분포가 무작위로 생성됩니다.").strip()

            item_distribution = [random.randint(1, 10) for _ in range(len(self.item_types))]

            # 랜덤하게 아이템 생성
            total_weight = sum(item_distribution)
            probabilities = [value / total_weight for value in item_distribution]

            for _ in range(random_item_num):
                chosen_index = random.choices(range(len(self.item_types)), probabilities)[0]
                self.items.append(self.item_types[chosen_index])

            print(f"{random_item_num}개의 랜덤 아이템이 성공적으로 생성되었습니다.")

        except FileNotFoundError:
            print(f"Error: File {self.online_item_type_path} not found.")
            return None



    def addBin(self, bin):
        self.bins.append(bin)

    def addItem(self, item):
        self.items.append(item)
        self._items_num = len(self.items)

    def setModel(self):
        '''적재 알고리즘 모델을 로드'''
        if self.model_name == 'FFD':
            from heuristics.FFD import FFD
            self.packingModel = FFD(
                self.unfit_stop_setting, 
                self.rotation_type
            )

        elif self.model_name == 'SingleFit':
            from heuristics.SingleFit import SingleFit
            self.packingModel = SingleFit(
                self.unfit_stop_setting, 
                self.rotation_type
            )
        
        elif self.model_name == 'ZoneFit':
            from heuristics.ZoneFit.ZoneFit import ZoneFit
            self.packingModel = ZoneFit(
                unfit_stop_setting = self.unfit_stop_setting, 
                rotation_type = self.rotation_type,
            )

        
        else:
            raise ValueError("setPackingFunc(): 'model' must be one of ['FFD', 'SingleFit', 'ZoneFit' ].")
        
    def orderItems(self):
        '''아이템을 우선순위에 따라 정렬'''
        self.items = sorted(self.items, key=lambda x: x.getVolume(), reverse=False)
        self.items = sorted(self.items, key=lambda x: x.loadbear, reverse=True)
        self.items = sorted(self.items, key=lambda x: x.priority, reverse=False)

    def orderBins(self):
        '''박스를 용량에 따라 정렬'''
        self.bins = sorted(self.bins, key=lambda x: x.getVolume(), reverse=True)

    def pack(self):
        '''
        bins, items에 대한 전반적인 packing 실행
        '''
        if self.order_setting:
            self.orderItems()
            self.orderBins()
        
        current_item_list = self.items

        for idx, target_bin in enumerate(self.bins):
            '''
            self.packingModel.stack에 기대하는 것:
            하나의 bin에 최대한 많은 아이템을 적재하는 것.
            target_bin에 아이템을 적재-> target_bin._items와 target_bin._unfit_items에 아이템 추가됨. 각 리스트에 담긴 item class는 b_position에 위치 정보를 가지고 있음.
            '''

            self.packingModel.stack(target_bin, current_item_list)    # self.bins, self.items 변경됨.
            current_item_list = target_bin.unfit_items
            if len(current_item_list) == 0:
                break

    def render(self):
        '''packing 결과를 시각화'''

        if self.model_name == 'ZoneFit':
            for  bin in self.bins:
                painter = PainterPlot(bin)
                painter.plotZonesAndItems(self.packingModel.tree.get_sorted_zones(), 
                    title=f'result_{self.model_name}_{bin.name}', 
                    alpha=0.2, 
                    write_num=True, 
                    fontsize=8, 
                    save=True,
                    show=True)
        else:
            for  bin in self.bins:
                painter = PainterPlot(bin)
                painter.plotBoxAndItems(
                    title = f'result_{self.model_name}_{bin.name}',
                    alpha=0.2,
                    write_num=True,
                    fontsize=8,
                    save=True,
                    show = True
                )
    


if __name__ == "__main__":
    packer = Packer()
    packer.pack()