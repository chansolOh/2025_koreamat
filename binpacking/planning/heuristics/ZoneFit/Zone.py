from decimal import Decimal
from bin import Bin
import numpy as np

from utils.auxiliary_methods import cross_decimal




class Zone(Bin):
    def __init__(self, x, y,z, width, height, depth, direction=0, available=True, unit='mm', max_weight=Decimal('999999'), name='zone', partno='0'):
        super().__init__(
            partno=partno,
            name=name,
            width=width,
            height=height,
            depth=depth,
            unit=unit,
            max_weight=max_weight,
        )
        '''
        self.x, self.y: bin 내부에 zone의 좌측 하단 꼭짓점 좌표
        '''
        self.x = x
        self.y = y
        self.z = z
        self.leftover = width * height * depth
        self.direction = direction
        self.available = available
        self.options['available'] = self.available
        self.adjacent_zones = []

    def __str__(self):
        base_str = super().__str__()  # Bin 클래스의 __str__ 호출
        additional_str = f"15. x : {self.x}\n16. y : {self.y} \n17. z : {self.z} \n18.leftover : {self.leftover}"
        return f"{base_str}\n{additional_str}"
    
    def getVertex(self):
        """
        zone의 꼭짓점 좌표를 반환
        """
        w, h, d = self.getDimension()
        return [
            [self.x, self.y, self.z],
            [self.x + w, self.y, self.z],
            [self.x, self.y + h, self.z],
            [self.x + w, self.y + h, self.z],
            [self.x, self.y, self.z + d],
            [self.x + w, self.y, self.z + d],
            [self.x, self.y + h, self.z + d],
            [self.x + w, self.y + h, self.z + d]
        ]
    
    def getFaceFuction(self):
        """
        plane: (a, b, c, d)
        bounds: { 'x': (x_min, x_max), 'y': (y_min, y_max), 'z': (z_min, z_max) }
        """
        vertex = self.getVertex()
        faces_info = []

        face_vertices = [
            [vertex[0], vertex[1], vertex[2], vertex[3]],  # 아래쪽 면
            [vertex[4], vertex[5], vertex[6], vertex[7]],  # 위쪽 면
            [vertex[0], vertex[1], vertex[5], vertex[4]],  # 앞쪽 면
            [vertex[2], vertex[3], vertex[7], vertex[6]],  # 뒤쪽 면
            [vertex[0], vertex[3], vertex[7], vertex[4]],  # 왼쪽 면
            [vertex[1], vertex[2], vertex[6], vertex[5]]   # 오른쪽 면
        ]

        for face in face_vertices:
            v1 = [face[1][i] - face[0][i] for i in range(3)]
            v2 = [face[2][i] - face[0][i] for i in range(3)]

            normal = cross_decimal(v1, v2)
            a, b, c = normal
            d = -sum(normal[i] * face[0][i] for i in range(3))

            xs = [p[0] for p in face]
            ys = [p[1] for p in face]
            zs = [p[2] for p in face]

            face_info = {
                'plane': (a, b, c, d),
                'bounds': {
                    'x': (min(xs), max(xs)),
                    'y': (min(ys), max(ys)),
                    'z': (min(zs), max(zs))
                },
                'vertices': face  # 필요하다면 4개 꼭짓점 전체
            }
            faces_info.append(face_info)

        return faces_info

    
    def store(self, item):
        super().store(item)
        self.leftover -= item.width * item.height * item.depth

