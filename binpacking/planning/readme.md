# Planning Repository

이 리포지토리는 로봇의 적재 작업에 필요한 '어떻게 쌓을지'를 연산하는 모델과 알고리즘을 담고 있습니다. 주로 휴리스틱과 강화학습을 사용한 스택 최적화 코드가 포함되어 있습니다.

## Repository 구성
- **Heuristic**: 휴리스틱을 기반으로 쌓는 방식의 다양한 전략이 구현되어 있습니다. 이는 주어진 규칙과 기준에 따라 최적의 스택 방식을 찾는 것을 목표로 합니다.
   * FFD method 참고 github: https://github.com/jerry800416/3D-bin-packing.git
- **RL**: 강화학습을 통해 쌓는 방법을 학습하는 모델을 포함합니다.
- **data**: 아이템 리스트가 담긴 디렉토리 입니다.

## 사용 방법
각 모델은 아이템을 효율적으로 쌓기 위해 설계되었습니다.

### `main.py` 사용 시 필요한 Arguments
다음은 `main.py` 실행 시 사용자가 지정해야 하는 인자들입니다:

#### 입력 데이터 관련
1. **옵션 설정 (`'online'` 또는 `'offline'`)**  
   - `online`: 아이템이 실시간으로 주어지는 상황에서 순차적으로 쌓기
   - `offline`: 전체 아이템 리스트를 한 번에 제공받아 최적의 쌓기 방법을 결정
2. **`offline_path`**  
   - `'offline'` 옵션 선택 시 필수로 제공되는 경로로, 아이템 리스트가 담긴 파일의 위치를 지정합니다. 파일 형식은 `.txt` 또는 `.json`을 사용할 수 있습니다.
3. **`width`**  
   - 적재할 공간의 가로 길이를 지정합니다.
4. **`height`**  
   - 적재할 공간의 세로 길이를 지정합니다.
5. **`depth`**  
   - 적재할 공간의 높이를 지정합니다.

#### 모델 관련
6. **`model`**  
   - 사용할 모델의 이름을 지정하여, 해당 모델로 아이템을 적재하는 방식을 선택합니다.

#### 출력 형태
각 아이템에 대한 위치와 회전 정보를 포함하는 리스트[x,y,z,r1,r2,r3,w] 형식으로 결과가 반환됩니다.
- **엔드 이펙터의 최종 목적지 좌표**: 월드 좌표계에서 `(x, y, z)` 위치를 나타냅니다.
- **엔드 이펙터의 최종 방향 (쿼터니언 값)**: `(r1, r2, r3, w)` 형식으로 방향을 정의합니다.

---
## 예시 코드
- heuristic: ~/project/binpacking$ python3 planning/main.py --type online --width 10 --height 10 --depth 10 --model heu-FF
- rl: ~/project/binpacking$ python3 planning/main.py --type online --width 10 --height 10 --depth 10 --model rl-DQN
