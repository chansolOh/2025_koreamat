from utils.auxiliary_methods import set2Decimal, cross_decimal
from decimal import Decimal
import numpy as np

class Item:
    def __init__(self, *args, **kwargs):
        ''' '''
        # 필수 인자 목록
        required_fields = ['width', 'height', 'depth', 'weight', 'unit']
        
        # 필수 인자 유효성 검사
        for field in required_fields:
            if kwargs.get(field) is None and (len(args) <= required_fields.index(field) or args[required_fields.index(field)] is None):
                raise ValueError(f"Item(): '{field}' is a required field.")
        
        # 속성 설정
        self.partno = kwargs.get('partno', args[0] if len(args) > 0 else None)
        self.name = kwargs.get('name', args[1] if len(args) > 1 else 'unknown')
        self.objshape = kwargs.get('objshape', args[2] if len(args) > 2 else 'cube')
        self.width = kwargs.get('width', args[3] if len(args) > 3 else None)
        self.height = kwargs.get('height', args[4] if len(args) > 4 else None)
        self.depth = kwargs.get('depth', args[5] if len(args) > 5 else None)
        self.rotation_type = kwargs.get('rotation_type', args[6] if len(args) > 5 else 0)
        self.weight = kwargs.get('weight', args[7] if len(args) > 6 else None)
        self.priority = kwargs.get('priority', args[8] if len(args) > 7 else None)
        self.loadbear = kwargs.get('loadbear', args[9] if len(args) > 8 else None)
        self.updown = kwargs.get('updown', args[10] if len(args) > 9 else False if self.objshape != 'cube' else True)
        self.b_position = kwargs.get('b_position', args[11] if len(args) > 10 else None)
        self.w_position = kwargs.get('w_position', args[12] if len(args) > 11 else None)
        self.unit = kwargs.get('unit', args[13] if len(args) > 12 else 'mm')
        self.options = kwargs.get('options', args[14] if len(args) > 13 else {})
        self._safety_factor = 0
        self._number_of_decimals = 3

        # 유효성 검사 호출
        self.validate_inputs()

        self._setDecimals(self._number_of_decimals)

        if self.unit == 'm':
            self.formatm2mm()
        elif self.unit == 'cm':
            self.formatcm2mm()

    def validate_inputs(self):
        '''Validate input types and values'''
        
        # 유효성 검사용 값 목록
        valid_objshapes = ['cube', 'cone', 'circle', 'cylinder']
        valid_units = ['mm', 'cm', 'm']

        # 유효성 검사
        if not isinstance(self.partno, (int,str, type(None))):
            raise TypeError("Item(): 'partno' must be an integer or str.")

        if not isinstance(self.name, str):
            raise TypeError("Item(): 'name' must be a string.")

        if self.objshape not in valid_objshapes:
            raise ValueError(f"Item(): 'objshape' must be one of {valid_objshapes}.")

        for dim in ['width', 'height', 'depth']:
            if not isinstance(getattr(self, dim), (int, float, Decimal)):
                raise TypeError(f"Item(): '{dim}' must be an integer or float.")

        if not isinstance(self.rotation_type, int):
            raise TypeError("Item(): 'rotation_type' must be an integer.")

        if not isinstance(self.weight, (int, float, Decimal)):
            raise TypeError("Item(): 'weight' must be an integer or float.")

        if self.priority is not None and not isinstance(self.priority, int):
            raise TypeError("Item(): 'priority' must be an integer or None.")

        if self.loadbear is not None and not isinstance(self.loadbear, (int, float, Decimal)):
            raise TypeError("Item(): 'loadbear' must be an integer or float.")

        if not isinstance(self.updown, bool):
            raise TypeError("Item(): 'updown' must be a boolean.")

        for pos in ['b_position', 'w_position']:
            position = getattr(self, pos)
            if position is not None:
                if not isinstance(position, list) or len(position) != 3:
                    raise TypeError(f"Item(): '{pos}' must be a list of length 3.")

        if self.unit not in valid_units:
            raise ValueError(f"Item(): 'unit' must be one of {valid_units}.")

        if not isinstance(self.options, dict):
            raise TypeError("Item(): 'options' must be a dictionary.")

    def __str__(self):
        '''Returns a formatted string representation of all attributes.'''
        attributes = [
            f"1. partno : '{self.partno}'",
            f"2. name : '{self.name}'",
            f"3. objshape : '{self.objshape}'",
            f"4. width : '{self.width}'",
            f"5. height : '{self.height}'",
            f"6. depth : '{self.depth}'",
            f"7. rotation_type : '{self.rotation_type}'",
            f"8. weight : '{self.weight}'",
            f"9. priority : '{self.priority}'",
            f"10. loadbear : '{self.loadbear}'",
            f"11. updown : '{self.updown}'",
            f"12. b_position : '{self.b_position}'",
            f"13. w_position : '{self.w_position}'",
            f"14. unit : '{self.unit}'",
            f"15. options : '{self.options}'",
            f"16. _number_of_decimals : '{self._number_of_decimals}'"
        ]
        return "\n".join(attributes)
    
    def __repr__(self):
        return self.__class__.__name__
    
    def formatm2mm(self):
        ''' '''
        if self.unit == 'm':
            self.width *= 1000
            self.height *= 1000
            self.depth *= 1000
            self.unit = 'mm'
    
    def formatmm2m(self):
        ''' '''
        if self.unit == 'mm':
            self.width /= 1000
            self.height /= 1000
            self.depth /= 1000
            self.unit = 'm'

    def formatcm2mm(self):
        ''' '''
        if self.unit == 'cm':
            self.width *= 10
            self.height *= 10
            self.depth *= 10
            self.unit = 'mm'

    def formatmm2cm(self):
        ''' '''
        if self.unit == 'mm':
            self.width /= 10
            self.height /= 10
            self.depth /= 10
            self.unit = 'cm'

    def _setDecimals(self, number_of_decimals):
        ''' '''
        self._number_of_decimals = number_of_decimals
        self.width = set2Decimal(self.width, self._number_of_decimals)
        self.height = set2Decimal(self.height, self._number_of_decimals)
        self.depth = set2Decimal(self.depth, self._number_of_decimals)
        self.weight = set2Decimal(self.weight, self._number_of_decimals)
    
    def getDimension(self):
        ''' rotation type '''
        if self.rotation_type == 0: # default 
            dimension = [self.width, self.height, self.depth]
        elif self.rotation_type == 1:
            dimension = [self.height, self.width, self.depth]
        elif self.rotation_type == 2: 
            dimension = [self.height, self.depth, self.width]
        elif self.rotation_type == 3: 
            dimension = [self.depth, self.height, self.width]
        elif self.rotation_type == 4:
            dimension = [self.depth, self.width, self.height]
        elif self.rotation_type == 5: 
            dimension = [self.width, self.depth, self.height]
        else:
            ValueError(f"getDimension(): Invalid rotation type: {self.rotation_type}")

        return dimension
    
    def getVolume(self):
        ''' '''
        return set2Decimal(self.width * self.height * self.depth, self._number_of_decimals)

    def getWeight(self):
        ''' '''
        return self.weight
    
    def setOptions(self, content):
        ''' 
        Set options for the item.
        ex) item.setOptions({'color': 'blue'})
        ex) item.setOptions({'thought : False})
        '''
        # validate content
        if not isinstance(content, dict):
            raise ValueError(f"setOptions(): content must be a dictionary, not {type(content).__name__}.")
        self.options.update(content)


    def getMatrix(self, rotation_type=None):
        '''
        np.array일 때는 최외각 층을 depth로 해야 관찰하기 편하므로 [self.depth, self.height, self.width] 순을 기준으로 한다.
        self.rotation_type = 0 일 때, [self.depth, self.height, self.width]shape의 np.array 반환
        self.rotation_type = 1 일 때, [self.depth, self.width, self.height]shape의 np.array 반환
        self.rotation_type = 2 일 때, [self.width, self.depth, self.height]shape의 np.array 반환
        self.rotation_type = 3 일 때, [self.width, self.height, self.depth]shape의 np.array 반환
        self.rotation_type = 4 일 때, [self.height, self.width, self.depth]shape의 np.array 반환
        self.rotation_type = 5 일 때, [self.height, self.depth, self.width]shape의 np.array 반환

        rotation_type가 None이 아니면, 해당 rotation_type에 맞는 np.array 반환
        rotation_type이 None이면, self.rotation_type에 맞는 np.array 반환
        '''
        if rotation_type is None:
            rotation_type = self.rotation_type
        if rotation_type == 0:
            return np.array([self.depth, self.height, self.width])
        elif rotation_type == 1:
            return np.array([self.depth, self.width, self.height])
        elif rotation_type == 2:
            return np.array([self.width, self.depth, self.height])
        elif rotation_type == 3:
            return np.array([self.width, self.height, self.depth])
        elif rotation_type == 4:
            return np.array([self.height, self.width, self.depth])
        elif rotation_type == 5:
            return np.array([self.height, self.depth, self.width])
    
    def getResult(self):
        ''' [x, y, z, r1, r2, r3, w] b_position + self.rotation_type을 퀀터니언으로 변환한 값 반환 '''
        if self.b_position is None:
            raise ValueError("getResult(): b_position is not set.")
        if self.rotation_type is None:
            raise ValueError("getResult(): rotation_type is not set.")
        
        if self.rotation_type == 0:
            return self.b_position + [0, 0, 0, 1]
        elif self.rotation_type == 1:
            return self.b_position + [0.0, 0.0, -0.7071, 0.7071]
        elif self.rotation_type == 2:
            return self.b_position + [0.7071, 0.0, 0.0, 0.7071]
        elif self.rotation_type == 3:
            return self.b_position + [1.0, 0.0, 0.0, 0.0]
        elif self.rotation_type == 4:
            return self.b_position + [0.0, 0.7071, 0.0, 0.7071]
        elif self.rotation_type == 5:
            return self.b_position + [0.0, -0.7071, 0.0, 0.7071]
        
    def getVertex(self):
        ''' '''
        x,y,z = self.b_position
        w, h, d = self.getDimension()
        return [
            [x, y, z], [x + w, y, z], [x + w, y + h, z], [x, y + h, z],
            [x, y, z + d], [x + w, y, z + d], [x + w, y + h, z + d], [x, y + h, z + d]
        ]

    def getFaceFuction(self):
        """
        ax + by + cz + d = 0 형태의 평면 방정식을 계산합니다.
        """
        vertex = self.getVertex()
        faces = []

        # 각 면을 정의하는 꼭짓점 4개 선택
        face_vertices = [
            [vertex[0], vertex[1], vertex[2], vertex[3]],  # 아래쪽 면
            [vertex[4], vertex[5], vertex[6], vertex[7]],  # 위쪽 면
            [vertex[0], vertex[1], vertex[5], vertex[4]],  # 앞쪽 면
            [vertex[2], vertex[3], vertex[7], vertex[6]],  # 뒤쪽 면
            [vertex[0], vertex[3], vertex[7], vertex[4]],  # 왼쪽 면
            [vertex[1], vertex[2], vertex[6], vertex[5]]   # 오른쪽 면
        ]

        for face in face_vertices:
            # 두 벡터를 계산 (v1, v2)
            v1 = [face[1][i] - face[0][i] for i in range(3)]
            v2 = [face[2][i] - face[0][i] for i in range(3)]

            # 외적을 통해 법선 벡터 계산
            normal = cross_decimal(v1, v2)

            # 평면 방정식의 d 계산
            d = -sum(normal[i] * face[0][i] for i in range(3))

            # 평면 방정식의 계수 [a, b, c, d] 저장
            faces.append([*normal, d])

        return faces


    
if __name__ == "__main__":
    item = Item(width=0.7, height=1, depth=0.3, weight=20, unit='m')
    print(item.__str__())
    print(item.__repr__())
    print(item.getVolume())
    print(item.getWeight())
    item.setOptions({'color': 'blue'})
    print(item.__str__())