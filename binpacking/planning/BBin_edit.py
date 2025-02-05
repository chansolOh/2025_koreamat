import numpy as np
import copy

from item import Item
from utils.auxiliary_methods import set2Decimal, intersect
from utils.constants import RotationType


class Bin:

    def __init__(self, *args, **kwargs):
        ''' '''
        # 필수 인자 목록
        required_fields = ['width', 'height', 'depth', 'unit']

        # 필수 인자 유효성 검사
        for field in required_fields:
            if kwargs.get(field) is None and (len(args) <= required_fields.index(field) or args[required_fields.index(field)] is None):
                raise ValueError(f"Bin(): '{field}' is a required field.")
            
        self.partno = kwargs.get('partno', args[0] if len(args) > 0 else None)
        self.name = kwargs.get('name', args[1] if len(args) > 1 else 'unknown')
        self.width = kwargs.get('width', args[2] if len(args) > 2 else None)
        self.height = kwargs.get('height', args[3] if len(args) > 3 else None)
        self.depth = kwargs.get('depth', args[4] if len(args) > 4 else None)
        self.max_weight = kwargs.get('max_weight', args[5] if len(args) > 5 else None)
        self.w_position = kwargs.get('w_position', args[6] if len(args) > 6 else None)
        self.margin_x = np.random.randint(1,kwargs.get('margin_x', args[7] if len(args) > 7 else 0))
        self.margin_y = np.random.randint(1,kwargs.get('margin_y', args[8] if len(args) > 8 else 0))
        # self.put_type = kwargs.get('put_type', args[9] if len(args) > 9 else 0)
        self.options = kwargs.get('options', args[10] if len(args) > 10 else {})
        self.unit = kwargs.get('unit', args[11] if len(args) > 11 else 'mm')
        self.corner = kwargs.get('corner', args[12] if len(args) > 12 else 0)
        self.depth_min = kwargs.get('depth_min', args[13] if len(args) > 13 else 0)
        self.depth_max = kwargs.get('depth_max', args[14] if len(args) > 14 else 0)
        self.depth = np.random.randint(int(self.depth_min/100) , int(self.depth_max/100))*100

        self._number_of_decimals = 3

        self._setDecimals(self._number_of_decimals)

        if self.unit == 'm':
            self.formatm2mm()
        elif self.unit == 'cm':
            self.formatcm2mm()

        self.reset()
    
    def __str__(self):
        '''Returns a formatted string representation of all attributes.'''
        attributes = [
            f"1. partno : '{self.partno}'",
            f"2. name : '{self.name}'",
            f"3. width : '{self.width}'",
            f"4. height : '{self.height}'",
            f"5. depth : '{self.depth}'",
            f"6. max_weight : '{self.max_weight}'",
            f"7. w_position : '{self.w_position}'",
            f"8. margin_x : '{self.margin_x}'",
            f"9. margin_y : '{self.margin_y}'",
            # f"10. put_type : '{self.put_type}'",
            f"11. options : '{self.options}'",
            f"12. unit : '{self.unit}'",
            f"13. corner : '{self.corner}'",
            f"14. _number_of_decimals : '{self._number_of_decimals}'"
        ]
        return "\n".join(attributes)
    
    def __repr__(self):
        return self.__class__.__name__
    
    def _setDecimals(self, number_of_decimals):
        ''' '''
        self._number_of_decimals = number_of_decimals
        self.width = set2Decimal(self.width, self._number_of_decimals)
        self.height = set2Decimal(self.height, self._number_of_decimals)
        self.depth = set2Decimal(self.depth, self._number_of_decimals)
        self.max_weight = set2Decimal(self.max_weight, self._number_of_decimals)

    def formatm2mm(self):
        ''' '''
        self.width *= 1000
        self.height *= 1000
        self.depth *= 1000
        self.unit = 'mm'

    def formatcm2mm(self):
        ''' '''
        self.width *= 10
        self.height *= 10
        self.depth *= 10
        self.unit = 'mm'

    def formatmm2m(self):
        ''' '''
        self.width /= 1000
        self.height /= 1000
        self.depth /= 1000
        self.unit = 'm'

    def formatmm2cm(self):
        ''' '''
        self.width /= 10
        self.height /= 10
        self.depth /= 10
        self.unit = 'cm'

    def reset(self):
        ''' '''
        self.items = []
        self.unfit_items = []

    def getVolume(self):
        ''' '''
        return set2Decimal(self.width * self.height * self.depth, self._number_of_decimals)


    def getTotalWeight(self):
        ''' '''
        total_weight = 0

        for item in self.items:
            total_weight += item.weight

        return set2Decimal(total_weight, self._number_of_decimals)
    
    def getDensity(self):
        ''' '''
        return set2Decimal(self.getTotalWeight() / self.getVolume(), self._number_of_decimals)
    
    def getDimension(self):
        ''' '''
        return [self.width, self.height, self.depth]
    
    def store(self, item):
        ''' '''
        self.items.append(item)


    def checkCollision(self, item):
        ''' '''
        for current_item_in_bin in self.items:
            if intersect(current_item_in_bin, item):
                return True
        return False

    def putItem(self, item, pivot,axis=None):
        ''' put item in bin '''
        fit = False
        valid_item_position = item.b_position
        item.b_position = pivot
        rotate = RotationType.ALL if item.updown == True else RotationType.Unupdown
        for i in range(0, len(rotate)):
            item.rotation_type = i
            dimension = item.getDimension()
            # rotatate
            if (
                self.width < pivot[0] + dimension[0] or
                self.height < pivot[1] + dimension[1] or
                self.depth < pivot[2] + dimension[2]
            ):
                continue

            fit = True
            fit = not self.checkCollision(item)

            if fit:
                # cal total weight
                if self.getTotalWeight() + item.weight > self.max_weight:
                    fit = False
                    return fit
                
                # fix point float prob
                if self.anchor == True :
                        
                    [w,h,d] = dimension
                    [x,y,z] = [float(pivot[0]),float(pivot[1]),float(pivot[2])]

                    for i in range(3):
                        # fix height
                        y = self.checkHeight([x,x+float(w),y,y+float(h),z,z+float(d)])
                        # fix width
                        x = self.checkWidth([x,x+float(w),y,y+float(h),z,z+float(d)])
                        # fix depth
                        z = self.checkDepth([x,x+float(w),y,y+float(h),z,z+float(d)])

                    # check stability on item 
                    # rule : 
                    # 1. Define a support ratio, if the ratio below the support surface does not exceed this ratio, compare the second rule.
                    # 2. If there is no support under any vertices of the bottom of the item, then fit = False.
                    if self.check_stable == True :
                        # Cal the surface area of ​​item.
                        item_area_lower = int(dimension[0] * dimension[1])
                        # Cal the surface area of ​​the underlying support.
                        support_area_upper = 0
                        for i in self.fit_items:
                            # Verify that the lower support surface area is greater than the upper support surface area * support_surface_ratio.
                            if z == i[5]  :
                                area = len(set([ j for j in range(int(x),int(x+int(w)))]) & set([ j for j in range(int(i[0]),int(i[1]))])) * \
                                len(set([ j for j in range(int(y),int(y+int(h)))]) & set([ j for j in range(int(i[2]),int(i[3]))]))
                                support_area_upper += area

                        # If not , get four vertices of the bottom of the item.
                        if support_area_upper / item_area_lower < self.support_surface_ratio :
                            four_vertices = [[x,y],[x+float(w),y],[x,y+float(h)],[x+float(w),y+float(h)]]
                            #  If any vertices is not supported, fit = False.
                            c = [False,False,False,False]
                            for i in self.fit_items:
                                if z == i[5] :
                                    for jdx,j in enumerate(four_vertices) :
                                        if (i[0] <= j[0] <= i[1]) and (i[2] <= j[1] <= i[3]) :
                                            c[jdx] = True
                            if False in c :
                                item.b_position = valid_item_position
                                fit = False
                                return fit
                        
                    item.b_position = [set2Decimal(x),set2Decimal(y),set2Decimal(z)]

                if fit :
                    self.items.append(copy.deepcopy(item))

            else :
                item.b_position = valid_item_position

            return fit

        else :
            item.b_position = valid_item_position

        return fit


    def checkDepth(self,unfix_point):
        ''' fix item b_position z '''
        z_ = [[0,0],[float(self.depth),float(self.depth)]]
        for j in self.fit_items:
            # creat x set
            x_bottom = set([i for i in range(int(j[0]),int(j[1]))])
            x_top = set([i for i in range(int(unfix_point[0]),int(unfix_point[1]))])
            # creat y set
            y_bottom = set([i for i in range(int(j[2]),int(j[3]))])
            y_top = set([i for i in range(int(unfix_point[2]),int(unfix_point[3]))])
            # find intersection on x set and y set.
            if len(x_bottom & x_top) != 0 and len(y_bottom & y_top) != 0 :
                z_.append([float(j[4]),float(j[5])])
        top_depth = unfix_point[5] - unfix_point[4]
        # find diff set on z_.
        z_ = sorted(z_, key = lambda z_ : z_[1])
        for j in range(len(z_)-1):
            if z_[j+1][0] -z_[j][1] >= top_depth:
                return z_[j][1]
        return unfix_point[4]


    def checkWidth(self,unfix_point):
        ''' fix item b_position x ''' 
        x_ = [[0,0],[float(self.width),float(self.width)]] 
        for j in self.fit_items:
            # creat z set
            z_bottom = set([i for i in range(int(j[4]),int(j[5]))]) 
            z_top = set([i for i in range(int(unfix_point[4]),int(unfix_point[5]))])    
            # creat y set
            y_bottom = set([i for i in range(int(j[2]),int(j[3]))]) 
            y_top = set([i for i in range(int(unfix_point[2]),int(unfix_point[3]))])    
            # find intersection on z set and y set.
            if len(z_bottom & z_top) != 0 and len(y_bottom & y_top) != 0 : 
                x_.append([float(j[0]),float(j[1])])    
        top_width = unfix_point[1] - unfix_point[0] 
        # find diff set on x_bottom and x_top.
        x_ = sorted(x_,key = lambda x_ : x_[1])
        for j in range(len(x_)-1):
            if x_[j+1][0] -x_[j][1] >= top_width:   
                return x_[j][1] 
        return unfix_point[0]   #
    

    def checkHeight(self,unfix_point):
        '''fix item b_position y '''
        y_ = [[0,0],[float(self.height),float(self.height)]]
        for j in self.fit_items:
            # creat x set
            x_bottom = set([i for i in range(int(j[0]),int(j[1]))])
            x_top = set([i for i in range(int(unfix_point[0]),int(unfix_point[1]))])
            # creat z set
            z_bottom = set([i for i in range(int(j[4]),int(j[5]))])
            z_top = set([i for i in range(int(unfix_point[4]),int(unfix_point[5]))])
            # find intersection on x set and z set.
            if len(x_bottom & x_top) != 0 and len(z_bottom & z_top) != 0 :
                y_.append([float(j[2]),float(j[3])])
        top_height = unfix_point[3] - unfix_point[2]
        # find diff set on y_bottom and y_top.
        y_ = sorted(y_,key = lambda y_ : y_[1])
        for j in range(len(y_)-1):
            if y_[j+1][0] -y_[j][1] >= top_height:
                return y_[j][1]

        return unfix_point[2]


    def addCorner(self):
        '''add container coner '''
        if self.corner != 0 :
            print('corner', self.corner)
            corner = set2Decimal(self.corner)
            corner_list = []
            for i in range(8):
                a = Item(
                    partno='corner{}'.format(i),
                    name='corner', 
                    objshape='cube',
                    width=corner,
                    height=corner,
                    depth=corner, 
                    weight=0, 
                    priority=0, 
                    loadbear=0, 
                    updown=True, 
                    options={'color':'#000000'},
                    unit='mm'

                    )

                corner_list.append(a)
            return corner_list


    def putCorner(self,info,item):
        '''put coner in bin '''
        x = set2Decimal(self.width - self.corner)
        y = set2Decimal(self.height - self.corner)
        z = set2Decimal(self.depth - self.corner)
        pos = [[0,0,0],[0,0,z],[0,y,z],[0,y,0],[x,y,0],[x,0,0],[x,0,z],[x,y,z]]
        item.b_position = pos[info]
        self.items.append(item)
        return




if __name__ == "__main__":
    bin0 = Bin('bin0', 1000)
