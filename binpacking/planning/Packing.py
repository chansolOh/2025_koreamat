from packer import Packer
from utils.constants import RotationType
import sys
sys.path.append("./utils")
def main(online_item_type_path, bin_path, random_num=10):

    # problem_type = 'offline'
    problem_type = 'online_given_type'
    model = 'FFD'
    # model = 'ZoneFit'
    # model = 'SingleFit'

    packer = Packer(
        problem = problem_type,
        # offline_item_path = '/home/nia/ochansol/isaac/sanjabu/python/sungjun/binpacking/planning/data/item_list.json',
        online_item_type_path = online_item_type_path,
        bin_path = bin_path,
        unfit_stop_setting = False,
        order_setting = False,
        model = model,
        rotation_type = RotationType.BasicRotation,
        random_num = random_num
        )
    packed_item_num = packer.pack()

    for idx_bin, bin in enumerate(packer.bins):
        print(f'Bin name:{bin.name}, partno:{bin.partno}')
        if bin.unfit_items:
            for idx_unfit, unfit_item in enumerate(bin.unfit_items):
                print(f'    Unfit item name:{unfit_item.name}, partno:{unfit_item.partno}, item_size:{unfit_item.width}x{unfit_item.height}x{unfit_item.depth}')
        print('     packed items:')
        for idx_item, item in enumerate(bin.items):
            w,h,d = item.getDimension()
            print(f'    Item name:{item.name}, partno:{item.partno}, Item w:{w}, Item h:{h}, Item d:{d}, position:{item.getResult()}')
    return packer
    # # 결과 시각화
    packer.render()

if __name__ == "__main__":
    main(online_item_type_path="./data/item_list.json", bin_path="./data/bin_chansol.json")
