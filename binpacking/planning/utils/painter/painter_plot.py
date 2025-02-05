import matplotlib
matplotlib.use('agg')  # to avoid the use of X server
from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle, Circle
import mpl_toolkits.mplot3d.art3d as art3d
import numpy as np
import io
import os

class PainterPlot:

    def __init__(self, bin):
        ''' '''
        self.items = bin.items
        self.width = bin.width
        self.height = bin.height
        self.depth = bin.depth
        self.bin_name = bin.name

    def _plotCube(self, ax, x, y, z, dx, dy, dz, color='red', mode=2, linewidth=1, text="", fontsize=15, alpha=0.5):
        """ Auxiliary function to plot a cube. code taken somewhere from the web.  """
        xx = [x, x, x+dx, x+dx, x]
        yy = [y, y+dy, y+dy, y, y]

        kwargs = {'alpha': 1, 'color': color, 'linewidth': linewidth}
        if mode == 1:
            ax.plot3D(xx, yy, [z]*5, **kwargs)
            ax.plot3D(xx, yy, [z+dz]*5, **kwargs)
            ax.plot3D([x, x], [y, y], [z, z+dz], **kwargs)
            ax.plot3D([x, x], [y+dy, y+dy], [z, z+dz], **kwargs)
            ax.plot3D([x+dx, x+dx], [y+dy, y+dy], [z, z+dz], **kwargs)
            ax.plot3D([x+dx, x+dx], [y, y], [z, z+dz], **kwargs)
        else:
            p = Rectangle((x, y), dx, dy, fc=color, ec='black', alpha=alpha)
            p2 = Rectangle((x, y), dx, dy, fc=color, ec='black', alpha=alpha)
            p3 = Rectangle((y, z), dy, dz, fc=color, ec='black', alpha=alpha)
            p4 = Rectangle((y, z), dy, dz, fc=color, ec='black', alpha=alpha)
            p5 = Rectangle((x, z), dx, dz, fc=color, ec='black', alpha=alpha)
            p6 = Rectangle((x, z), dx, dz, fc=color, ec='black', alpha=alpha)
            ax.add_patch(p)
            ax.add_patch(p2)
            ax.add_patch(p3)
            ax.add_patch(p4)
            ax.add_patch(p5)
            ax.add_patch(p6)

            if text != "":
                ax.text((x + dx / 2), (y + dy / 2), (z + dz / 2), str(text), color='black', fontsize=fontsize, ha='center', va='center')

            art3d.pathpatch_2d_to_3d(p, z=z, zdir="z")
            art3d.pathpatch_2d_to_3d(p2, z=z+dz, zdir="z")
            art3d.pathpatch_2d_to_3d(p3, z=x, zdir="x")
            art3d.pathpatch_2d_to_3d(p4, z=x + dx, zdir="x")
            art3d.pathpatch_2d_to_3d(p5, z=y, zdir="y")
            art3d.pathpatch_2d_to_3d(p6, z=y + dy, zdir="y")

    def _plotCylinder(self, ax, x, y, z, dx, dy, dz, color='red', mode=2, text="", fontsize=10, alpha=0.2):
        """ Auxiliary function to plot a Cylinder  """
        # plot the two circles above and below the cylinder
        p = Circle((x+dx/2, y+dy/2), radius=dx/2, color=color, alpha=0.5)
        p2 = Circle((x+dx/2, y+dy/2), radius=dx/2, color=color, alpha=0.5)
        ax.add_patch(p)
        ax.add_patch(p2)
        art3d.pathpatch_2d_to_3d(p, z=z, zdir="z")
        art3d.pathpatch_2d_to_3d(p2, z=z+dz, zdir="z")
        # plot a circle in the middle of the cylinder
        center_z = np.linspace(0, dz, 10)
        theta = np.linspace(0, 2*np.pi, 10)
        theta_grid, z_grid = np.meshgrid(theta, center_z)
        x_grid = dx / 2 * np.cos(theta_grid) + x + dx / 2
        y_grid = dy / 2 * np.sin(theta_grid) + y + dy / 2
        z_grid = z_grid + z
        ax.plot_surface(x_grid, y_grid, z_grid, shade=False, fc=color, alpha=alpha, color=color)
        if text != "":
            ax.text((x + dx / 2), (y + dy / 2), (z + dz / 2), str(text), color='black', fontsize=fontsize, ha='center', va='center')


    def plotBoxAndItems(self, title="", alpha=0.2, write_num=False, fontsize=10, save=False, show=False):
        """ side effective. Plot the Bin and the items it contains. """
        # Set backend based on `show`
        self._set_backend(show)

        fig = plt.figure(figsize=(16, 12))
        axGlob = plt.axes(projection='3d')

        # plot bin
        self._plotCube(axGlob, 0, 0, 0, float(self.width), float(self.height), float(self.depth), color='black', mode=1, linewidth=2, text="")

        counter = 0
        # fit rotation type
        for item in self.items:
            x, y, z = item.b_position[:3]
            w, h, d = item.getDimension()
            if item.options.get('color'):
                color = item.options['color']
            else:
                color = 'blue'
            text = item.name if write_num else ""

            if item.objshape == 'cube':
                # plot item of cube
                self._plotCube(axGlob, float(x), float(y), float(z), float(w), float(h), float(d), color=color, mode=2, text=text, fontsize=fontsize, alpha=alpha)
            elif item.objshape == 'cylinder':
                # plot item of cylinder
                self._plotCylinder(axGlob, float(x), float(y), float(z), float(w), float(h), float(d), color=color, mode=2, text=text, fontsize=fontsize, alpha=alpha)

            counter += 1

        plt.title(title)

        # Set the aspect ratio to be equal and reduce margins
        axGlob.set_box_aspect([self.width, self.height, self.depth])  # aspect ratio is 1:1:1
        axGlob.margins(0)

        if save:
            save_path = 'planning/renders'
            if not os.path.exists(save_path):
                os.makedirs(save_path)
            plt.savefig(f'{save_path}/{title}.jpg', format='jpg', bbox_inches='tight', pad_inches=0)

        if show:
            plt.show()

        plt.close()

    def _set_backend(self, show):
        """Set the appropriate matplotlib backend based on `show`."""
        if show:
            try:
                matplotlib.use('TkAgg')  # Use a GUI backend for showing plots
            except ImportError:
                print("Warning: TkAgg backend not available. Falling back to 'agg'.")
                matplotlib.use('agg')
        else:
            matplotlib.use('agg')

    def setAxesEqual(self, ax):
        '''Make axes of 3D plot have equal scale so that spheres appear as spheres,
        cubes as cubes, etc..  This is one possible solution to Matplotlib's
        ax.set_aspect('equal') and ax.axis('equal') not working for 3D.

        Input
        ax: a matplotlib axis, e.g., as output from plt.gca().'''
        x_limits = ax.get_xlim3d()
        y_limits = ax.get_ylim3d()
        z_limits = ax.get_zlim3d()

        x_range = abs(x_limits[1] - x_limits[0])
        x_middle = np.mean(x_limits)
        y_range = abs(y_limits[1] - y_limits[0])
        y_middle = np.mean(y_limits)
        z_range = abs(z_limits[1] - z_limits[0])
        z_middle = np.mean(z_limits)

        # The plot bounding box is a sphere in the sense of the infinity
        # norm, hence I call half the max range the plot radius.
        plot_radius = 0.5 * max([x_range, y_range, z_range])

        ax.set_xlim3d([x_middle - plot_radius, x_middle + plot_radius])
        ax.set_ylim3d([y_middle - plot_radius, y_middle + plot_radius])
        ax.set_zlim3d([z_middle - plot_radius, z_middle + plot_radius])

    def plotZonesAndItems(self, zones, title="", alpha=0.2, write_num=False, fontsize=10, save=False, show=False):
        """ zones와 items를 함께 plot하는 메서드 
            zones: zones 리스트
        """
        # Set backend based on `show`
        self._set_backend(show)
        
        fig = plt.figure(figsize=(16, 12))
        axGlob = plt.axes(projection='3d')

        # bin을 wireframe으로 표시
        self._plotCube(axGlob, 0, 0, 0, float(self.width), float(self.height), float(self.depth), color='black', mode=1, linewidth=2, text="")

        # zones 표시
        # zones에 인덱스별로 색을 부여하거나, leftover 여부에 따라 색을 다르게 할 수 있음
        # 여기서는 인덱스별로 다른 색상을 주기 위해 simple한 colormap 사용
        import matplotlib.cm as cm

        cmap = cm.get_cmap('tab20')  # 20가지 기본 색상을 제공하는 colormap
        for i, zone in enumerate(zones):
            zone_color = cmap(i % 20)  # zone index에 따라 다른 색상 할당
            # zone의 크기와 위치
            x, y, z = zone.x, zone.y, zone.z
            w, h, d = zone.width, zone.height, zone.depth
            
            # leftover zone은 색을 다르게 하거나 테두리를 강조할 수도 있음
            # 여기서는 leftover zone이면 alpha를 더 높게 하여 강조
            zone_alpha = alpha * 0.5
            text_str = f"{zone.name}_d{zone.direction}"  # zone에 번호 부여

            # zone cube plot
            self._plotCube(
                axGlob, float(x), float(y), float(z),
                float(w), float(h), float(d),
                color=zone_color, mode=2,
                text=text_str if write_num else "",
                fontsize=fontsize, alpha=zone_alpha
            )

        # items 표시
        counter = 0
        for item in self.items:
            x, y, z = item.b_position[:3]
            w, h, d = item.getDimension()
            if item.options.get('color'):
                color = item.options['color']
            else:
                color = 'blue'
            text = item.name if write_num else ""

            if item.objshape == 'cube':
                # item 표시
                self._plotCube(axGlob, float(x), float(y), float(z), float(w), float(h), float(d), color=color, mode=2, text=text, fontsize=fontsize, alpha=alpha)
            elif item.objshape == 'cylinder':
                # item이 cylinder인 경우
                self._plotCylinder(axGlob, float(x), float(y), float(z), float(w), float(h), float(d), color=color, mode=2, text=text, fontsize=fontsize, alpha=alpha)

            counter += 1

        plt.title(title)
        axGlob.set_box_aspect([self.width, self.height, self.depth])  # aspect ratio is 1:1:1
        axGlob.margins(0)

        if save:
            save_path = 'planning/renders'
            if not os.path.exists(save_path):
                os.makedirs(save_path)
            plt.savefig(f'{save_path}/zone_{title}.jpg', format='jpg', bbox_inches='tight', pad_inches=0)

        if show:
            plt.show()


