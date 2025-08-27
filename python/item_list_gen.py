import json
import os
import numpy as np
import random




root_path = "/nas/ochansol/3d_model/2025_aw_box/USD"
output_path = "/home/cubox/ochansol/isaac_code/python/binpacking/planning/data/Item_data/exhibition"
box_name_list = [i for i in os.listdir(root_path) if i.split(".")[-1] == "usd"]
# rand_idx = np.random.choice(len(box_name_list),np.random.randint(3,20),replace=False)
# box_name_list = [box_name_list[i] for i in rand_idx]
box_item_list = []

# filting_list = ["FlatBox_A01",
#                 "FlatBox_A02",
#                 "FlatBox_A03",
#                 "FlatBox_A04",
#                 "CubeBox_A01",
#                 "LongBox_A01",
#                 "LongBox_A09",
#                 "PrinterBox_A02",
#                 "PrinterBox_A06",]

for i, box_name in enumerate(box_name_list):
    split = box_name.split("_")
    width  = split[2].split("cm")[0] if len(split[-1].split("x")) <= 1 else split[2].split(".")[0].split("x")[0]
    height = split[2].split("cm")[0] if len(split[-1].split("x")) <= 1 else split[2].split(".")[0].split("x")[1]
    depth  = split[2].split("cm")[0] if len(split[-1].split("x")) <= 1 else split[2].split(".")[0].split("x")[2]

    # if int(depth)>40:
    #     continue
    # if split[0] + "_" + split[1] not in filting_list:
    #     print(split[0] + "_" + split[1])
    #     continue
    for i in range(4):
        box_item_list.append({
            "partno":   str(i),
            "name":     split[0]+"_"+split[1],
            "objshape": "cube",
            "width":    int(width),
            "height":   int(height),
            "depth":    int(depth),
            "rotation_type": 1,#np.random.randint(2),
            "priority": 1,
            "updown":   False,
            "color":    "#40A578",
            "weight":   0,
            "loadbear": 0,
            "unit": "cm"
        })

with open(os.path.join(output_path, "koreamat2025.json"), 'w') as f:
    json.dump(box_item_list, f, indent=4)