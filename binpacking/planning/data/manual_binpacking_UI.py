import sys
import json
import os
import time
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QDoubleSpinBox, QSpinBox, QLineEdit, QPushButton, QFrame, QGroupBox, QDialog, QDialogButtonBox
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtCore import QSize
from PyQt5.QtGui import QFont
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle
from mpl_toolkits.mplot3d import art3d

class Axis:
    WIDTH = 0
    HEIGHT = 1
    DEPTH = 2

class SaveDialog(QDialog):
    def __init__(self, parent=None):
        super(SaveDialog, self).__init__(parent)
        self.setWindowTitle("Save Results")
        self.layout = QVBoxLayout(self)

        self.label = QLabel("Enter the save path:")
        self.layout.addWidget(self.label)

        self.save_path_input = QLineEdit(self)
        self.save_path_input.setText("/home/jinkyo/project/binpacking/planning/data/manual_packing_result/")
        self.layout.addWidget(self.save_path_input)

        self.participant_label = QLabel("Participant:")
        self.layout.addWidget(self.participant_label)

        self.participant_input = QLineEdit(self)
        self.layout.addWidget(self.participant_input)

        self.button_box = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        self.button_box.accepted.connect(self.accept)
        self.button_box.rejected.connect(self.reject)
        self.layout.addWidget(self.button_box)

    def get_save_path(self):
        return self.save_path_input.text()

    def get_participant(self):
        return self.participant_input.text()

class BinPackingSimulation(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()
        self.reset_ui()

    def reset_ui(self):
        self.target_item_index = 0
        self.target_item = None
        self.pivot = [0, 0, 0]
        self.items = []
        self.items_in_bin = []
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_rendering)
        self.packing_timer = QTimer()
        self.packing_timer.timeout.connect(self.update_packing_time)
        self.packing_time = 0
        self.create_item_layouts()
        self.update_current_pivot_label()
        self.json_status_label.setText('')
        self.volume_ratio_label.setText('Volume ratio: 0%')
        self.packing_time_label.setText('Packing time: 0 s')
        self.save_path_input.setText('/home/jinkyo/project/binpacking/planning/data/manual_packing_result/')
        self.save_group.hide()
        self.ax.clear()
        self.canvas.draw()

    def initUI(self):
        self.setFocusPolicy(Qt.StrongFocus)  # Enable key press events
        # Main layout
        main_layout = QVBoxLayout()
        self.setLayout(main_layout)
        
        # Top layout
        top_layout = QHBoxLayout()
        main_layout.addLayout(top_layout)
        
        # 3D plot
        self.figure = Figure()
        self.canvas = FigureCanvas(self.figure)
        self.ax = self.figure.add_subplot(111, projection='3d')
        self.canvas.setFixedSize(600, 600)
        top_layout.addWidget(self.canvas)
        
        # Right layout
        right_layout = QVBoxLayout()
        top_layout.addLayout(right_layout)
        
        # Bin definition group
        bin_group = QGroupBox('Bin Definition')
        bin_layout = QVBoxLayout()
        bin_group.setLayout(bin_layout)
        bin_group.setFixedHeight(100)  # Fix the height of bin_group
        right_layout.addWidget(bin_group)
        
        bin_values_layout = QHBoxLayout()
        bin_values_layout.setSpacing(5)  # Add spacing between spin boxes
        bin_layout.addLayout(bin_values_layout)
        
        self.w_spinbox = QDoubleSpinBox()
        self.w_spinbox.setRange(0.0, 10.0)
        self.w_spinbox.setSingleStep(0.1)
        self.w_spinbox.setValue(0.8)
        bin_values_layout.addWidget(QLabel('Width (w) [m]:'))
        bin_values_layout.addWidget(self.w_spinbox)
        
        self.h_spinbox = QDoubleSpinBox()
        self.h_spinbox.setRange(0.0, 10.0)
        self.h_spinbox.setSingleStep(0.1)
        self.h_spinbox.setValue(0.8)
        bin_values_layout.addWidget(QLabel('Height (h) [m]:'))
        bin_values_layout.addWidget(self.h_spinbox)
        
        self.d_spinbox = QDoubleSpinBox()
        self.d_spinbox.setRange(0.0, 10.0)
        self.d_spinbox.setSingleStep(0.1)
        self.d_spinbox.setValue(0.6)
        bin_values_layout.addWidget(QLabel('Depth (d) [m]:'))
        bin_values_layout.addWidget(self.d_spinbox)
        
        self.select_bin_button = QPushButton('Select')
        self.select_bin_button.clicked.connect(self.create_bin)
        bin_values_layout.addWidget(self.select_bin_button)
        
        # Item definition group
        item_group = QGroupBox('Item Definition')
        item_layout = QVBoxLayout()
        item_layout.setSpacing(10)  # Add spacing between widgets
        item_group.setLayout(item_layout)
        right_layout.addWidget(item_group)
        
        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(5)  # Add spacing between widgets
        item_layout.addLayout(bottom_layout)
        
        self.file_input = QLineEdit()
        self.file_input.setText('/home/jinkyo/project/binpacking/planning/data/trainset.json_bin450450200_seed7.json')
        bottom_layout.addWidget(self.file_input)
        
        self.select_button = QPushButton('Select')
        self.select_button.clicked.connect(self.load_problem)
        bottom_layout.addWidget(self.select_button)
        
        # JSON load status label
        self.json_status_label = QLabel('')
        item_layout.addWidget(self.json_status_label)
        
        # Number of items before packing
        items_before_packing_layout = QHBoxLayout()
        items_before_packing_layout.setSpacing(5)  # Add spacing between widgets
        self.items_label = QLabel('Packing 전에 알 수 있는 아이템 개수:')
        items_before_packing_layout.addWidget(self.items_label)
        
        self.items_spinbox = QSpinBox()
        self.items_spinbox.setRange(1, 4)
        items_before_packing_layout.addWidget(self.items_spinbox)
        
        self.items_select_button = QPushButton('Select')
        self.items_select_button.clicked.connect(self.create_item_layouts)
        items_before_packing_layout.addWidget(self.items_select_button)
        
        item_layout.addLayout(items_before_packing_layout)
        
        # Container for item layouts
        self.item_layout_container = QHBoxLayout()  # Change to QHBoxLayout for horizontal alignment
        item_layout.addLayout(self.item_layout_container)
        
        # Packing layout
        packing_group = QGroupBox('Packing')
        packing_layout = QVBoxLayout()
        packing_group.setLayout(packing_layout)
        right_layout.addWidget(packing_group)

        # Description label
        description_label1 = QLabel('x이동: 좌우 버튼 또는 키보드 좌우버튼')
        packing_layout.addWidget(description_label1)
        description_label2 = QLabel('y이동: 대각선버튼 또는 shift+키보드좌우버튼')
        packing_layout.addWidget(description_label2)
        description_label3 = QLabel('z이동: 위아래버튼 또는 키보드 위아래 버튼')
        packing_layout.addWidget(description_label3)

        # Packing Start button
        self.packing_start_button = QPushButton('Packing Start')
        self.packing_start_button.setFixedSize(150, 50)
        self.packing_start_button.clicked.connect(self.start_packing)
        packing_layout.addWidget(self.packing_start_button, alignment=Qt.AlignCenter)
        
        # Directional buttons layout
        direction_group = QGroupBox('Directional Controls')
        direction_buttons_layout = QVBoxLayout()
        direction_group.setLayout(direction_buttons_layout)
        direction_group.setFixedWidth(330)

        up_button_layout = QHBoxLayout()
        self.up_left_button = QPushButton("↖")
        self.up_left_button.setFixedSize(QSize(100, 50))  # Set fixed size for directional buttons
        self.up_left_button.clicked.connect(lambda: self.move_item('up_left'))
        self.up_button = QPushButton("↑")
        self.up_button.setFixedSize(QSize(100, 50))  # Set fixed size for directional buttons
        self.up_button.clicked.connect(lambda: self.move_item('up'))
        self.up_right_button = QPushButton("↗")
        self.up_right_button.setFixedSize(QSize(100, 50))  # Set fixed size for directional buttons
        self.up_right_button.clicked.connect(lambda: self.move_item('up_right'))
        up_button_layout.addWidget(self.up_left_button)
        up_button_layout.addStretch(1)
        up_button_layout.addWidget(self.up_button)
        up_button_layout.addStretch(1)
        up_button_layout.addWidget(self.up_right_button)

        down_left_right_buttons_layout = QHBoxLayout()
        self.left_button = QPushButton("←")
        self.left_button.setFixedSize(QSize(100, 50))  # Set fixed size for directional buttons
        self.left_button.clicked.connect(lambda: self.move_item('left'))
        self.down_button = QPushButton("↓")
        self.down_button.setFixedSize(QSize(100, 50))  # Set fixed size for directional buttons
        self.down_button.clicked.connect(lambda: self.move_item('down'))
        self.right_button = QPushButton("→")
        self.right_button.setFixedSize(QSize(100, 50))  # Set fixed size for directional buttons
        self.right_button.clicked.connect(lambda: self.move_item('right'))
        down_left_right_buttons_layout.addWidget(self.left_button)
        down_left_right_buttons_layout.addWidget(self.down_button)
        down_left_right_buttons_layout.addWidget(self.right_button)

        direction_buttons_layout.addLayout(up_button_layout)
        direction_buttons_layout.addLayout(down_left_right_buttons_layout)

        pivot_group = QGroupBox('Pivot Controls')
        pivot_controls_layout = QVBoxLayout()
        pivot_group.setLayout(pivot_controls_layout)
        pivot_group.setFixedWidth(330)
        pivot_controls_layout.setSpacing(5)  # Add spacing between widgets

        pivot_label = QLabel('Pivot:')
        self.pivot_x_spinbox = QDoubleSpinBox()
        self.pivot_x_spinbox.setRange(-10000.0, 10000.0)  # Set range in mm
        self.pivot_x_spinbox.setSingleStep(100.0)  # Step in mm
        self.pivot_x_spinbox.setValue(0.0)
        
        self.pivot_y_spinbox = QDoubleSpinBox()
        self.pivot_y_spinbox.setRange(-10000.0, 10000.0)  # Set range in mm
        self.pivot_y_spinbox.setSingleStep(100.0)  # Step in mm
        self.pivot_y_spinbox.setValue(0.0)
        
        self.pivot_z_spinbox = QDoubleSpinBox()
        self.pivot_z_spinbox.setRange(-10000.0, 10000.0)  # Set range in mm
        self.pivot_z_spinbox.setSingleStep(100.0)  # Step in mm
        self.pivot_z_spinbox.setValue(0.0)
        
        self.try_button = QPushButton('Try')
        self.try_button.clicked.connect(self.update_pivot)
        
        pivot_controls_layout.addWidget(pivot_label)
        pivot_controls_layout.addWidget(QLabel('X:'))
        pivot_controls_layout.addWidget(self.pivot_x_spinbox)
        pivot_controls_layout.addWidget(QLabel('Y:'))
        pivot_controls_layout.addWidget(self.pivot_y_spinbox)
        pivot_controls_layout.addWidget(QLabel('Z:'))
        pivot_controls_layout.addWidget(self.pivot_z_spinbox)
        pivot_controls_layout.addWidget(self.try_button)
        
        # Rotation button
        self.rotation_button = QPushButton('Rotate')
        self.rotation_button.clicked.connect(self.rotate_item)
        pivot_controls_layout.addWidget(self.rotation_button)
        
        # Horizontal layout for direction and pivot controls
        controls_layout = QHBoxLayout()
        controls_layout.addWidget(direction_group)
        controls_layout.addWidget(pivot_group)
        packing_layout.addLayout(controls_layout)

        # Current pivot label and item packing button layout
        pivot_and_packing_layout = QHBoxLayout()
        self.current_pivot_label = QLabel('Current Pivot: [0, 0, 0]')
        pivot_and_packing_layout.addWidget(self.current_pivot_label)

        self.packing_button = QPushButton('Packing')
        self.packing_button.setFixedSize(150, 50)
        self.packing_button.setStyleSheet("padding: 10px;")
        self.packing_button.clicked.connect(self.pack_item)
        pivot_and_packing_layout.addWidget(self.packing_button, alignment=Qt.AlignCenter)
        
        packing_layout.addLayout(pivot_and_packing_layout)
        
        
        self.items = []
        self.item_vbox_list = []
        self.item_canvases = []
        
        # Result layout
        result_group = QGroupBox('Result')
        result_layout = QVBoxLayout()
        result_group.setLayout(result_layout)
        right_layout.addWidget(result_group)

        self.volume_ratio_label = QLabel('Volume ratio: 0%')
        result_layout.addWidget(self.volume_ratio_label)

        self.packing_time_label = QLabel('Packing time: 0 s')
        result_layout.addWidget(self.packing_time_label)

        self.save_group = QGroupBox('Save Results')
        save_layout = QVBoxLayout()
        self.save_group.setLayout(save_layout)
        self.save_group.hide()  # Hide by default
        result_layout.addWidget(self.save_group)

        save_layout.addWidget(QLabel('Save file path:'))
        self.save_path_input = QLineEdit()
        self.save_path_input.setText('CUtex/models/heuristics/evaluation_output/manual_packing_result/')
        save_layout.addWidget(self.save_path_input)

        save_button = QPushButton('Save')
        save_button.clicked.connect(self.save_results)
        save_layout.addWidget(save_button)

        confirm_button = QPushButton('Confirm')
        confirm_button.clicked.connect(self.reset_ui)
        save_layout.addWidget(confirm_button)

        # New buttons for restarting and saving current results
        new_buttons_layout = QHBoxLayout()
        self.restart_button = QPushButton('Restart')
        self.restart_button.clicked.connect(self.reset_ui)
        new_buttons_layout.addWidget(self.restart_button)

        self.save_current_button = QPushButton('Save Current')
        self.save_current_button.clicked.connect(self.open_save_dialog)
        new_buttons_layout.addWidget(self.save_current_button)

        result_layout.addLayout(new_buttons_layout)

        self.setWindowTitle('Bin Packing Simulation')
        self.show()

    def _plotCube(self, ax, x, y, z, dx, dy, dz, color='red', mode=2, linewidth=1, text="", fontsize=15, alpha=0.5):
        """ Auxiliary function to plot a cube. """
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

    def create_bin(self):
        self.bin_w = self.w_spinbox.value() * 1000  # Convert meters to millimeters
        self.bin_h = self.h_spinbox.value() * 1000  # Convert meters to millimeters
        self.bin_d = self.d_spinbox.value() * 1000  # Convert meters to millimeters
        
        # Clear previous bin
        self.ax.clear()
        
        # Draw new bin
        self._plotCube(self.ax, 0, 0, 0, self.bin_w, self.bin_h, self.bin_d, color='cyan', mode=1, linewidth=1, alpha=0.5)
        
        self.ax.set_xlabel('X [mm]')
        self.ax.set_ylabel('Y [mm]')
        self.ax.set_zlabel('Z [mm]')
        
        self.ax.set_xlim([0, max(self.bin_w, 1000)])
        self.ax.set_ylim([0, max(self.bin_d, 1000)])
        self.ax.set_zlim([0, max(self.bin_h, 1000)])

        self.ax.set_xticks(range(0, int(max(self.bin_w, 1000)) + 1, 200))
        self.ax.set_yticks(range(0, int(max(self.bin_d, 1000)) + 1, 200))
        self.ax.set_zticks(range(0, int(max(self.bin_h, 1000)) + 1, 200))
        
        self.canvas.draw()
    
    def load_problem(self):
        file_path = self.file_input.text()
        try:
            with open(file_path, 'r') as file:
                problem_data = json.load(file)
                if isinstance(problem_data, list):
                    self.items = problem_data
                elif isinstance(problem_data, dict):
                    self.items = problem_data.get('items', [])
                self.json_status_label.setText("JSON 불러오기 성공")
                self.json_status_label.setStyleSheet("color: green")
        except Exception as e:
            print("Failed to load problem:", e)
            self.json_status_label.setText("JSON 불러오기 실패, 주소를 확인하세요")
            self.json_status_label.setStyleSheet("color: red")
    
    def create_item_layouts(self):
        # Clear existing item layouts
        while self.item_layout_container.count():
            child = self.item_layout_container.takeAt(0)
            if child.layout() is not None:
                self.clear_layout(child.layout())
            if child.widget():
                child.widget().deleteLater()

        # Create new item layouts
        num_items = self.items_spinbox.value()
        self.item_vbox_list = []
        self.item_canvases = []

        for i in range(num_items):
            if i < len(self.items):
                item = self.items[i]
                width, height, depth = item['width'], item['height'], item['depth']
                color = item['color']

                item_vbox = QVBoxLayout()
                item_label = QLabel(f'Item {i + 1}: {item["name"]}')
                item_vbox.addWidget(item_label)
                whd_label = QLabel(f'WHD: {width, height, depth}')
                item_vbox.addWidget(whd_label)

                # Create a figure to plot the item
                item_figure = Figure(figsize=(2, 2))
                item_canvas = FigureCanvas(item_figure)
                item_canvas.setFixedSize(200, 200)
                item_ax = item_figure.add_subplot(111, projection='3d')

                self._plotCube(item_ax, 0, 0, 0, width, height, depth, color=color, mode=2, linewidth=1, alpha=0.5)

                max_dimension = 500
                item_ax.set_xlim([0, max_dimension])
                item_ax.set_ylim([0, max_dimension])
                item_ax.set_zlim([0, max_dimension])
                item_ax.axis('off')

                item_canvas.draw()

                item_vbox.addWidget(item_canvas)
                self.item_vbox_list.append((item_label, whd_label, item_canvas))

                self.item_layout_container.addLayout(item_vbox)  # Add item_vbox to the horizontal container

    def clear_layout(self, layout):
        while layout.count():
            child = layout.takeAt(0)
            if child.layout():
                self.clear_layout(child.layout())
            if child.widget():
                child.widget().deleteLater()
    
    def start_packing(self):
        if self.items:
            self.target_item_index = 0
            self.target_item = self.items[self.target_item_index]
            self.pivot = [0, 0, 0]
            self.timer.start(500)  # Start the timer with 500ms interval
            self.packing_time = 0
            self.packing_timer.start(1000)  # Update every second
            self.update_item_canvas()

    def move_item(self, direction):
        if self.target_item:
            if direction == 'up':
                self.pivot[2] += 100  # Move up along the z-axis
            elif direction == 'down':
                self.pivot[2] -= 100  # Move down along the z-axis
            elif direction == 'left':
                self.pivot[0] -= 100  # Move left along the x-axis
            elif direction == 'right':
                self.pivot[0] += 100  # Move right along the x-axis
            elif direction == 'up_left':
                self.pivot[1] -= 100  # Move y-axis down
            elif direction == 'up_right':
                self.pivot[1] += 100  # Move y-axis up
        self.update_current_pivot_label()

    def update_pivot(self):
        if self.target_item:
            self.pivot[0] = self.pivot_x_spinbox.value()
            self.pivot[1] = self.pivot_y_spinbox.value() 
            self.pivot[2] = self.pivot_z_spinbox.value()
        self.update_current_pivot_label()
    
    def update_rendering(self):
        if self.target_item:
            self.ax.clear()
            self.create_bin()  # Redraw the bin

            # Draw items already in the bin
            for item in self.items_in_bin:
                self._plotCube(
                    self.ax,
                    item['pivot'][0],
                    item['pivot'][1],
                    item['pivot'][2],
                    item['width'],
                    item['height'],
                    item['depth'],
                    color=item['color'],
                    mode=2,
                    linewidth=1,
                    alpha=0.5
                )

            # Check for intersection with existing items
            color = 'green'
            for item in self.items_in_bin:
                if self.intersect(self.target_item, item) or self.out_of_bin_bounds(self.target_item):
                    color = 'red'
                    break

            # Draw the target item based on the current pivot
            self._plotCube(
                self.ax,
                self.pivot[0],
                self.pivot[1],
                self.pivot[2],
                self.target_item.get('width'),
                self.target_item.get('height'),
                self.target_item.get('depth'),
                color=color,
                mode=1,
                linewidth=1,
                alpha=0.5
            )
            
            self.canvas.draw()
            self.update_current_pivot_label()

    def out_of_bin_bounds(self, item):
        # Check if the item's dimensions exceed the bin's dimensions
        return (
            self.pivot[0] + item['width'] > self.bin_w or
            self.pivot[1] + item['height'] > self.bin_h or
            self.pivot[2] + item['depth'] > self.bin_d or
            self.pivot[0] < 0 or
            self.pivot[1] < 0 or
            self.pivot[2] < 0
        )
    
    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Up:
            self.move_item('up')
        elif event.key() == Qt.Key_Down:
            self.move_item('down')
        elif event.key() == Qt.Key_Left:
            if event.modifiers() == Qt.ShiftModifier:
                self.move_item('up_left')
            else:
                self.move_item('left')
        elif event.key() == Qt.Key_Right:
            if event.modifiers() == Qt.ShiftModifier:
                self.move_item('up_right')
            else:
                self.move_item('right')

    def pack_item(self):
        if self.target_item:
            # Check if target item is intersecting
            if any(self.intersect(self.target_item, item) for item in self.items_in_bin) or self.out_of_bin_bounds(self.target_item):
                return  # Do not pack the item if it's intersecting or out of bounds
            
            # Adjust z position to simulate gravity
            self.apply_gravity_to_target_item()

            # Store the pivot position in the target item
            self.target_item['pivot'] = self.pivot.copy()
            # Add the target item to the bin
            self.items_in_bin.append(self.target_item)
            # Update volume ratio
            volume_ratio = self.calculate_volume_ratio()
            self.volume_ratio_label.setText(f'Volume ratio: {volume_ratio:.2f}%')
            
            # Move to the next item in the list
            self.target_item_index += 1
            if self.target_item_index < len(self.items):
                self.target_item = self.items[self.target_item_index]
                self.pivot = [0, 0, 0]
            else:
                self.target_item = None
            
            # Update the item layout container
            self.update_item_canvas()
            self.update_current_pivot_label()
            
            # Show save option if volume ratio exceeds 100%
            if volume_ratio > 100:
                self.save_group.show()
            else:
                self.save_group.hide()
            
            # Redraw the canvas to show the new target item
            self.update_rendering()

    def update_item_canvas(self):
        num_items = self.items_spinbox.value()
        for i in range(num_items):
            if i + self.target_item_index < len(self.items):
                item = self.items[i + self.target_item_index]
                width, height, depth = item['width'], item['height'], item['depth']
                color = item['color']
                item_label, whd_label, item_canvas = self.item_vbox_list[i]

                item_label.setText(f'Item {i + self.target_item_index + 1}: {item["name"]}')
                whd_label.setText(f'WHD: {width, height, depth }')
                
                item_ax = item_canvas.figure.add_subplot(111, projection='3d')
                item_ax.clear()

                self._plotCube(item_ax, 0, 0, 0, width, height, depth, color=color, mode=2, linewidth=1, alpha=0.5)

                max_dimension = 500
                item_ax.set_xlim([0, max_dimension])
                item_ax.set_ylim([0, max_dimension])
                item_ax.set_zlim([0, max_dimension])
                item_ax.axis('off')

                item_canvas.draw()

    def apply_gravity_to_target_item(self):
        if self.target_item:
            # Initialize the maximum allowed z position (bin floor)
            max_z = 0

            # Check against other items in the bin
            for item in self.items_in_bin:
                if (self.pivot[0] < item['pivot'][0] + item['width'] and
                    self.pivot[0] + self.target_item.get('width') > item['pivot'][0] and
                    self.pivot[1] < item['pivot'][1] + item['height'] and
                    self.pivot[1] + self.target_item.get('height') > item['pivot'][1]):
                    # If the target item is above this item, update the maximum allowed z position
                    max_z = max(max_z, item['pivot'][2] + item['depth'])

            # Set the z position of the target item to the maximum allowed z position
            self.pivot[2] = max_z
            self.update_rendering()

    def update_current_pivot_label(self):
        self.current_pivot_label.setText(f'Current Pivot: {self.pivot}')

    def rotate_item(self):
        if self.target_item:
            self.target_item['width'], self.target_item['height'] = self.target_item.get('height'), self.target_item.get('width')
            self.update_rendering()

    def intersect(self, item1, item2):
        return (
            self.rectIntersect(item1, item2, Axis.WIDTH, Axis.HEIGHT) and
            self.rectIntersect(item1, item2, Axis.HEIGHT, Axis.DEPTH) and
            self.rectIntersect(item1, item2, Axis.WIDTH, Axis.DEPTH)
        )

    def rectIntersect(self, item1, item2, x, y):
        d1 = [item1['width'], item1['height'], item1['depth']]
        d2 = [item2['width'], item2['height'], item2['depth']]

        cx1 = self.pivot[x] + d1[x] / 2
        cy1 = self.pivot[y] + d1[y] / 2
        cx2 = item2['pivot'][x] + d2[x] / 2
        cy2 = item2['pivot'][y] + d2[y] / 2

        ix = max(cx1, cx2) - min(cx1, cx2)
        iy = max(cy1, cy2) - min(cy1, cy2)

        return ix < (d1[x] + d2[x]) / 2 and iy < (d1[y] + d2[y]) / 2
    
    def calculate_volume_ratio(self):
        bin_volume = self.bin_w * self.bin_h * self.bin_d
        total_item_volume = sum(item['width'] * item['height'] * item['depth'] for item in self.items_in_bin)
        return (total_item_volume / bin_volume) * 100

    def update_packing_time(self):
        self.packing_time += 1
        self.packing_time_label.setText(f'Packing time: {self.packing_time} s')

    def save_results(self):
        file_path = self.save_path_input.text()
        self.ensure_directory_exists(file_path)
        time.sleep(0.1)  # Add a delay to ensure the directory is created before saving the file
        if file_path:
            self.canvas.figure.savefig(file_path + 'canvas_image.png')  # Save canvas as image
            with open(file_path, 'w') as f:
                f.write(f"Number of items: {len(self.items_in_bin)}\n")
                f.write(f"Volume ratio: {self.volume_ratio_label.text()}\n")
                f.write(f"Packing time: {self.packing_time_label.text()}\n")
                f.write("Bin contents:\n")
                for item in self.items_in_bin:
                    f.write(f"{item}\n")

    def open_save_dialog(self):
        dialog = SaveDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            file_path = dialog.get_save_path()
            participant = dialog.get_participant()
            self.ensure_directory_exists(file_path)
            self.save_current_results(file_path, participant)
            self.packing_timer.stop()
            self.reset_ui()

    def ensure_directory_exists(self, file_path):
        directory = os.path.dirname(file_path)
        if not os.path.exists(directory):
            os.makedirs(directory)

    def save_current_results(self, file_path, participant):
        if file_path:
            time_stamp = time.strftime('%Y%m%d_%H%M%S')
            image_path = file_path + time_stamp + '_canvas.png'
            self.canvas.figure.savefig(image_path)  # Save canvas as image
            with open(file_path + time_stamp, 'w') as f:
                f.write(f"Participant: {participant}\n")
                f.write(f"case: {self.file_input.text()}\n")
                f.write(f"Current number of items: {len(self.items_in_bin)}\n")
                f.write(f"Current volume ratio: {self.volume_ratio_label.text()}\n")
                f.write(f"Packing time: {self.packing_time} s\n")
                f.write("Current bin contents:\n")
                for item in self.items_in_bin:
                    f.write(f"{item}\n")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = BinPackingSimulation()
    sys.exit(app.exec_())
