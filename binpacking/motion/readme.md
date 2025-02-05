# Motion Repository

이 리포지토리는 "binpacking/planning" 모델을 기반으로 로봇을 어떻게 움직일지에 관한 코드 모음입니다. 로봇의 이동 및 제어와 관련된 다양한 코드가 포함되어 있습니다.

## Repository 구성
- **Simulation**: Isaac Sim 4.2.0 시뮬레이터에서 수행
- **Control**: 로봇 제어 관련

## Version0

### Input
- **엔드 이펙터의 최종 목적지 좌표**: 월드 좌표계에서 (x, y, z) 위치
- **엔드 이펙터의 최종 방향 (쿼터니언 값)**: (r1, r2, r3, w)

총 7개의 요소로 이루어진 인자를 받아 로봇 동작을 정의합니다.

---
