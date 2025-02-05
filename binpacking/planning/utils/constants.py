class RotationType:
    '''
    RT_WHD: (0,0,0,1) - 기준 방향
    RT_HWD: z-축을 기준으로 -90도 회전  (0.0,0.0,−0.7071,0.7071)
    RT_HDW: x-축을 기준으로 90도 회전   (0.7071,0.0,0.0,0.7071)
    RT_DHW: x-축을 기준으로 180도 회전  (1.0,0.0,0.0,0.0)
    RT_WDH: y-축을 기준으로 90도 회전   (0.0,0.7071,0.0,0.7071)
    RT_DWH: y-축을 기준으로 -90도 회전  (0.0,−0.7071,0.0,0.7071)
    '''
    RT_WHD = 0
    RT_HWD = 1  # z축 -90도 회전
    RT_HDW = 2
    RT_DHW = 3   
    RT_WDH = 4
    RT_DWH = 5

    All = [RT_WHD, RT_HWD, RT_HDW, RT_DHW, RT_DWH, RT_WDH]
    UnRotation = [RT_WHD]
    BasicRotation = [[RT_WHD, RT_HWD], [RT_HDW, RT_DHW], [RT_WDH, RT_DWH]]  # 기본 input: RT_WHD, RT_HDW, RT_WDH -> 각 인덱스에서 가능한 rotation만 정의


class Axis:
    WIDTH = 0
    HEIGHT = 1
    DEPTH = 2

    ALL = [WIDTH, HEIGHT, DEPTH]
