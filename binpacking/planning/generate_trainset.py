import random
import numpy as np
from decimal import Decimal
import json
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

class temp_Item:
    def __init__(self, x, y, z, width, height, depth):
        self.x = x
        self.y = y
        self.z = z
        self.width = width
        self.height = height
        self.depth = depth
        self.adjacent_items = []

    def volume(self):
        return self.width * self.height * self.depth

    def get_bounds(self):
        return (self.x, self.x+self.width, self.y, self.y+self.height, self.z, self.z+self.depth)

class TrainsetGenerator:
    def __init__(self, bin_size=[10,10,10], init_slice=[2,2,2]):
        self.bin_size = bin_size
        self.bin_width = bin_size[0]
        self.bin_height = bin_size[1]
        self.bin_depth = bin_size[2]

        self.init_slice = init_slice
        self.trainset = []

        self.min_width = None
        self.min_height = None
        self.min_depth = None

    def generate_trainset(self, num_merge=5, num_split=5):
        self.make_init_items()
        self.update_adjacent_all()

        # 초기 아이템 중 최소 크기 계산
        self.compute_min_dimensions()

        for _ in range(num_merge):
            if not self.trainset:
                break
            item = random.choice(self.trainset)
            self.random_merge(item)

        for _ in range(num_split):
            if not self.trainset:
                break
            item = random.choice(self.trainset)
            axis = random.choice(['x','y','z'])
            if axis == 'x':
                self.split_x(item)
            elif axis == 'y':
                self.split_y(item)
            else:
                self.split_z(item)
            self.update_adjacent_all()

        self.trainset.sort(key=lambda it: (it.z, it.y, it.x))

        final_list = []
        for i, it in enumerate(self.trainset):
            final_list.append({
                "partno": str(i),
                "name": f"item_{i}",
                "objshape": "cube",
                "width": it.width,
                "height": it.height,
                "depth": it.depth,
                "rotation_type": 0,
                "priority": 7,
                "updown": False,
                "color": "#14ba5e",
                "weight": 0,
                "loadbear": 0,
                "unit": "mm",
                "b_position": [it.x, it.y, it.z]
            })
        return final_list

    def compute_min_dimensions(self):
        # 초기 아이템들 중 최소 width, height, depth 계산
        if not self.trainset:
            return
        min_w = min(it.width for it in self.trainset)
        min_h = min(it.height for it in self.trainset)
        min_d = min(it.depth for it in self.trainset)
        self.min_width = min_w
        self.min_height = min_h
        self.min_depth = min_d

    def random_merge(self, item1):
        if not item1.adjacent_items:
            return False
        # 인접 아이템 중 하나 선택
        valid_adj = [it for it in item1.adjacent_items if it in self.trainset]
        if not valid_adj:
            return False
        item2 = random.choice(valid_adj)

        # merge 전 검증
        # merge 후 bounding box 부피와 it1+it2 부피 비교
        x_min = min(item1.x, item2.x)
        y_min = min(item1.y, item2.y)
        z_min = min(item1.z, item2.z)
        x_max = max(item1.x+item1.width, item2.x+item2.width)
        y_max = max(item1.y+item1.height, item2.y+item2.height)
        z_max = max(item1.z+item1.depth, item2.z+item2.depth)

        merged_vol = (x_max - x_min)*(y_max - y_min)*(z_max - z_min)
        if merged_vol != item1.volume() + item2.volume():
            # 완벽한 직육면체 형태 아님 -> merge skip
            return False

        self.merge_items(item1, item2)
        return True

    def merge_items(self, it1, it2):
        x_min = min(it1.x, it2.x)
        y_min = min(it1.y, it2.y)
        z_min = min(it1.z, it2.z)
        x_max = max(it1.x+it1.width, it2.x+it2.width)
        y_max = max(it1.y+it1.height, it2.y+it2.height)
        z_max = max(it1.z+it1.depth, it2.z+it2.depth)

        merged = temp_Item(
            x_min, y_min, z_min,
            x_max - x_min, y_max - y_min, z_max - z_min
        )
        self.trainset.remove(it1)
        self.trainset.remove(it2)
        self.trainset.append(merged)
        self.update_adjacent_all()

    def split_x(self, item):
        # split 전 최소 크기 확인
        if item.width < 2 or item.width < self.min_width or item.height < self.min_height or item.depth < self.min_depth:
            return False
        cut = random.randint(1, item.width-1)
        it1 = temp_Item(item.x, item.y, item.z, cut, item.height, item.depth)
        it2 = temp_Item(item.x+cut, item.y, item.z, item.width-cut, item.height, item.depth)
        self.trainset.remove(item)
        self.trainset.append(it1)
        self.trainset.append(it2)
        self.update_adjacent_all()
        return True

    def split_y(self, item):
        if item.height < 2 or item.width < self.min_width or item.height < self.min_height or item.depth < self.min_depth:
            return False
        cut = random.randint(1, item.height-1)
        it1 = temp_Item(item.x, item.y, item.z, item.width, cut, item.depth)
        it2 = temp_Item(item.x, item.y+cut, item.z, item.width, item.height-cut, item.depth)
        self.trainset.remove(item)
        self.trainset.append(it1)
        self.trainset.append(it2)
        self.update_adjacent_all()
        return True

    def split_z(self, item):
        if item.depth < 2 or item.width < self.min_width or item.height < self.min_height or item.depth < self.min_depth:
            return False
        cut = random.randint(1, item.depth-1)
        it1 = temp_Item(item.x, item.y, item.z, item.width, item.height, cut)
        it2 = temp_Item(item.x, item.y, item.z+cut, item.width, item.height, item.depth-cut)
        self.trainset.remove(item)
        self.trainset.append(it1)
        self.trainset.append(it2)
        self.update_adjacent_all()
        return True

    def make_init_items(self):
        x_div = self.init_slice[0]
        y_div = self.init_slice[1]
        z_div = self.init_slice[2]

        def divide_length(total, parts):
            base = total // parts
            remainder = total % parts
            lengths = [base]*parts
            if remainder > 0:
                lengths[-1] += remainder
            return lengths

        x_sizes = divide_length(self.bin_width, x_div)
        y_sizes = divide_length(self.bin_height, y_div)
        z_sizes = divide_length(self.bin_depth, z_div)

        x_start = 0
        for x_len in x_sizes:
            y_start = 0
            for y_len in y_sizes:
                z_start = 0
                for z_len in z_sizes:
                    self.trainset.append(temp_Item(
                        x_start, y_start, z_start,
                        x_len, y_len, z_len
                    ))
                    z_start += z_len
                y_start += y_len
            x_start += x_len

    def get_adjacent_items(self, item):
        adj = []
        x1_start, x1_end, y1_start, y1_end, z1_start, z1_end = item.get_bounds()

        for other in self.trainset:
            if other is item:
                continue
            x2_start, x2_end, y2_start, y2_end, z2_start, z2_end = other.get_bounds()

            x_shared = ((x1_end == x2_start or x2_end == x1_start)
                        and not (y1_end<=y2_start or y2_end<=y1_start or z1_end<=z2_start or z2_end<=z1_start))
            y_shared = ((y1_end == y2_start or y2_end == y1_start)
                        and not (x1_end<=x2_start or x2_end<=x1_start or z1_end<=z2_start or z2_end<=z1_start))
            z_shared = ((z1_end == z2_start or z2_end == z1_start)
                        and not (x1_end<=x2_start or x2_end<=x1_start or y1_end<=y2_start or y2_end<=y1_start))

            if x_shared or y_shared or z_shared:
                adj.append(other)
        return adj

    def update_adjacent_all(self):
        for it in self.trainset:
            it.adjacent_items = []
        for it in self.trainset:
            it.adjacent_items = self.get_adjacent_items(it)

    def save_trainset_to_json(self, filename, final_list):
        with open(filename, 'w') as f:
            json.dump(final_list, f, indent=4)

    def visualize_trainset(self, filename, save=False):
        fig = plt.figure(figsize=(8,8))
        ax = fig.add_subplot(111, projection='3d')

        ax.set_xlim(0, self.bin_width)
        ax.set_ylim(0, self.bin_height)
        ax.set_zlim(0, self.bin_depth)

        for it in self.trainset:
            self.plot_cube(ax, it.x, it.y, it.z, it.width, it.height, it.depth, color='blue', alpha=0.3)

        plt.title('Trainset Visualization')
        plt.xlabel('X')
        plt.ylabel('Y')
        ax.set_zlabel('Z')

        if save:
            plt.savefig(filename)
        plt.show()

    def plot_cube(self, ax, x, y, z, dx, dy, dz, color='red', alpha=0.5):
        xx = [x, x+dx, x+dx, x, x, x+dx, x+dx, x]
        yy = [y, y, y+dy, y+dy, y, y, y+dy, y+dy]
        zz = [z, z, z, z, z+dz, z+dz, z+dz, z+dz]

        edges = [
            [0,1],[1,2],[2,3],[3,0],
            [4,5],[5,6],[6,7],[7,4],
            [0,4],[1,5],[2,6],[3,7]
        ]

        for e in edges:
            ax.plot(
                [xx[e[0]], xx[e[1]]],
                [yy[e[0]], yy[e[1]]],
                [zz[e[0]], zz[e[1]]],
                color=color,
                alpha=alpha
            )

        # 큐브 중심에 텍스트 표시
        center_x = x + dx/2
        center_y = y + dy/2
        center_z = z + dz/2
        ax.text(center_x, center_y, center_z, f'{x},{y},{z}', color='black', fontsize=8, ha='center', va='center')


if __name__ == "__main__":

    seed = 10
    np.random.seed(seed)
    random.seed(seed)

    # bin_size = [10,10,10]
    # init_slice = [2,2,2]

    bin_size = [450,450,200]
    init_slice = [4,4,4]

    generator = TrainsetGenerator(bin_size=bin_size, init_slice=init_slice)

    # bin_size = [10,10,10]용 파라미터
    # trainset = generator.generate_trainset(num_merge=5, num_split=5)

    # bin_size = [800,800,600]용 파라미터
    trainset = generator.generate_trainset(num_merge=600, num_split=0)

    str_bin = str(bin_size).replace(' ','').replace('[','').replace(']','').replace(',','')

    generator.save_trainset_to_json(f"planning/data/trainset.json_bin{str_bin}_seed{seed}.json", trainset)
    generator.visualize_trainset(f"planning/data/trainset_bin{str_bin}_seed{seed}.png", save=True)

