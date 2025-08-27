#!/bin/bash

# 목표 JSON 파일 수
TARGET_JSON_COUNT=10000

# Python 스크립트 경로
SCRIPT_DIR=$(dirname "$(readlink -f "$BASH_SOURCE")")
PYTHON_PATH="/home/cubox/.local/share/virtualenvs/isaac_code-SQV0LN_U/bin/python"
OUTPUT_PATH="/nas/Dataset/2025_Korea_Mat/ver5/pc1"
RANDOM_NUM=20



PYTHON_SCRIPT="$SCRIPT_DIR/../python/scene_gen_ver2.py"
offline_item_path=""/home/cubox/ochansol/isaac_code/python/binpacking/planning/data/Item_data/exhibition/real_object_chansol.json""
bin_path="/home/cubox/ochansol/isaac_code/python/binpacking/planning/data/Bin_data/exhibition_bin_margin.json"

# JSON 파일 생성 확인 함수
get_start_index() {
    # 현재까지 생성된 JSON 파일 개수 확인
    current_count=$(ls ${OUTPUT_PATH}/rgb/top_view_camera/ | wc -l) || current_count=0
    
    echo $current_count
}

# 반복 실행
while true; do
    current_count=$(get_start_index)
    echo "현재 JSON 파일 개수: $current_count"

    if [ "$current_count" -ge "$TARGET_JSON_COUNT" ]; then
        echo "🎉 모든 JSON 파일($TARGET_JSON_COUNT)이 성공적으로 생성되었습니다!"
        break
    fi

    echo "📦 Python 스크립트를 시작 인덱스 $current_count 부터 실행합니다."
    # $PYTHON_PATH $PYTHON_SCRIPT
    $PYTHON_PATH $PYTHON_SCRIPT --scene_num $current_count --output_path $OUTPUT_PATH --offline_item_path $offline_item_path --bin_path $bin_path --this_dir $SCRIPT_DIR



done
