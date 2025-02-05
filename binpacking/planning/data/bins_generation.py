import json
import os

def generate_bin_json(num_bins, **kwargs):
    """
    num_bins 개의 Bin 객체를 생성하여 JSON 형식으로 반환합니다.
    
    Parameters:
        num_bins (int): 생성할 Bin 객체의 수
        **kwargs: 각 Bin 객체 생성에 필요한 인자들
                  예: partno, name, width, height, depth, max_weight, w_position, margin_x, margin_y, options, unit, corner
    
    Returns:
        str: Bin 객체의 속성을 JSON 형식으로 반환
    """
    bin_list = []
    
    for i in range(num_bins):
        bin_data = {
            "partno": kwargs.get("partno", f"BIN_{i}"),
            "name": kwargs.get("name", f"Bin_{i}"),
            "width": kwargs.get("width", 100),
            "height": kwargs.get("height", 100),
            "depth": kwargs.get("depth", 100),
            "max_weight": kwargs.get("max_weight", 1000),
            "w_position": kwargs.get("w_position", None),
            "margin_x": kwargs.get("margin_x", 0),
            "margin_y": kwargs.get("margin_y", 0),
            "options": kwargs.get("options", {}),
            "unit": kwargs.get("unit", "mm"),
            "corner": kwargs.get("corner", 0),
            "support_surface_ratio": kwargs.get("support_surface_ratio", 0.5),
        }
        bin_list.append(bin_data)
    os.makedirs(kwargs.get("dir", ""), exist_ok=True)
    with open(os.path.join(kwargs.get("dir", ""), "bin.json"), "w") as f:
        json.dump(bin_list, f, indent=4)

# 예시: 3개의 Bin 객체를 생성하여 JSON 출력
print(generate_bin_json(3, width=800, height=600, depth=400, max_weight=2000, dir="/home/jinkyo/project/binpacking/planning/data"))
