from PyQt5.QtWidgets import QDialog, QVBoxLayout, QScrollArea, QWidget, QFormLayout, QLabel, QLineEdit, QPushButton, QGroupBox, QMessageBox, QHBoxLayout, QSizePolicy, QListWidget, QFileDialog
from PyQt5.QtCore import pyqtSignal
from PyQt5.QtGui import QIcon
from typing import List
import mlcolorimeter as mlcm
from PyQt5.QtCore import pyqtSignal, Qt
from functools import partial
import json


class ROIConfigWindow(QDialog):
    roi_config_saved = pyqtSignal(dict)

    def __init__(self, binn_list: List[mlcm.Binning], roi_dict=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("roi config")
        self.setGeometry(250, 250, 400, 300)
        self.setWindowFlags(Qt.Window | Qt.WindowMaximizeButtonHint |
                            Qt.WindowMinimizeButtonHint | Qt.WindowCloseButtonHint)  # type: ignore
        self.setWindowIcon(QIcon(
            "D:/pythonObject/ML_AutoCalibration_GUI/ML_AutoCalibration_GUI/FingerPrintScanMTF.ico"))
        self.binn_list = binn_list
        self.roi_dict = {}  # 用于存储每个Binning的ROI列表
        self.binn_input_fields = {}  # 用于存储输入框
        self.roi_displays = {}  # 用于存储每个Binning对应的QListWidget
        self.roi_counts = {}  # 用于存储每个Binning对应的ROI数量
        self.roi_dict = roi_dict if roi_dict is not None else {}

        # 跟踪配置是否保存
        self.is_config_saved = False
        self._init_ui()

    def _init_ui(self):
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)

        container_widget = QWidget()
        layout = QVBoxLayout(container_widget)

        for binn in self.binn_list:
            binn_str = mlcm.Binning_to_str(binn)
            group_box = QGroupBox(f"{binn_str} 设置")
            form_layout = QFormLayout()

            group_box1 = QGroupBox("roi设置")
            from_layout1 = QFormLayout()

            label_x_input = QLabel("x_input: ")
            line_edit_x_input = QLineEdit()
            line_edit_x_input.setText("0")
            line_edit_x_input.setSizePolicy(
                QSizePolicy.Expanding, QSizePolicy.Fixed)

            label_y_input = QLabel("y_input: ")
            line_edit_y_input = QLineEdit()
            line_edit_y_input.setText("0")
            line_edit_y_input.setSizePolicy(
                QSizePolicy.Expanding, QSizePolicy.Fixed)

            label_width_input = QLabel("width_input: ")
            line_edit_width_input = QLineEdit()
            line_edit_width_input.setText("100")
            line_edit_width_input.setSizePolicy(
                QSizePolicy.Expanding, QSizePolicy.Fixed)

            label_height_input = QLabel("height_input: ")
            line_edit_height_input = QLineEdit()
            line_edit_height_input.setText("100")
            line_edit_height_input.setSizePolicy(
                QSizePolicy.Expanding, QSizePolicy.Fixed)

            horizontal_layout5 = QHBoxLayout()
            horizontal_layout5.addWidget(label_x_input)
            horizontal_layout5.addWidget(line_edit_x_input)
            horizontal_layout5.addWidget(label_y_input)
            horizontal_layout5.addWidget(line_edit_y_input)
            horizontal_layout5.addWidget(label_width_input)
            horizontal_layout5.addWidget(line_edit_width_input)
            horizontal_layout5.addWidget(label_height_input)
            horizontal_layout5.addWidget(line_edit_height_input)
            from_layout1.addRow(horizontal_layout5)
            # 保存输入框的引用
            self.binn_input_fields[binn] = (
                line_edit_x_input, line_edit_y_input, line_edit_width_input, line_edit_height_input)

            add_button = QPushButton("Add ROI")
            # self.add_button.clicked.connect( lambda b=binn: self.add_roi(b)) # 使用闭包传递binn,不生效
            # 通过partial确保每个按钮点击时都能传递当前的binn值
            add_button.clicked.connect(partial(self.add_roi, binn))

            delete_button = QPushButton("Delete ROI")
            delete_button.clicked.connect(partial(self.delete_roi, binn))

            from_layout1.addRow(add_button, delete_button)

            label_roi_count = QLabel("roi_count: ")
            line_edit_roi_count = QLineEdit()
            line_edit_roi_count.setSizePolicy(
                QSizePolicy.Expanding, QSizePolicy.Fixed)
            line_edit_roi_count.setReadOnly(True)
            from_layout1.addRow(label_roi_count, line_edit_roi_count)

            roi_display = QListWidget()
            roi_display.setSizePolicy(
                QSizePolicy.Expanding, QSizePolicy.Fixed)
            from_layout1.addRow(roi_display)

            group_box1.setLayout(from_layout1)
            form_layout.addWidget(group_box1)

            group_box.setLayout(form_layout)
            layout.addWidget(group_box)
            self.roi_displays[binn] = roi_display
            self.roi_counts[binn] = line_edit_roi_count
            # 初始化计数
            cnt = len(self.roi_dict.get(binn, []))
            line_edit_roi_count.setText(str(cnt))
            # 回填已有roi到list

            for roi in self.roi_dict.get(binn, []):
                roi_display.addItem(
                    f"{roi.x},{roi.y},{roi.width},{roi.height}")

        load_button = QPushButton("Load Config")
        load_button.clicked.connect(self.load_config)
        layout.addWidget(load_button)

        save_button = QPushButton("Save Config")
        save_button.clicked.connect(self.save_config)
        layout.addWidget(save_button)

        container_widget.setLayout(layout)
        scroll_area.setWidget(container_widget)

        main_layout = QVBoxLayout()
        main_layout.addWidget(scroll_area)
        self.setLayout(main_layout)

    def load_config(self):
        options = QFileDialog.Options()
        file_name, _ = QFileDialog.getOpenFileName(
            self, "Load roi Config", "", "JSON Files (*.json);;All Files (*)", options=options)
        if file_name:
            try:
                with open(file_name, 'r') as f:
                    roi_map = json.load(f)
                    for binn in self.binn_list:
                        binn_str = mlcm.Binning_to_str(binn)
                        if binn_str in roi_map:
                            # 获取roi列表
                            roi_list = roi_map[binn_str]
                            self.roi_dict[binn] = []  # 清空当前的ROI列表

                            # 更新QListWeight和ROI计数
                            self.roi_displays[binn].clear()  # 清空当前显示的条目
                            for roi_data in roi_list:
                                # 解析每个roi数据
                                roi = mlcm.pyCVRect(
                                    roi_data['x'], roi_data['y'], roi_data['width'], roi_data['height'])
                                self.roi_dict[binn].append(roi)

                                # 构建显示的字符串
                                roi_str = f"{roi.x},{roi.y},{roi.width},{roi.height}"
                                self.roi_displays[binn].addItem(roi_str)
                            # 更新roi计数
                            self.roi_counts[binn].setText(
                                str(len(self.roi_dict[binn])))
                        else:
                            # 如果没有找到当前对应的Binning，清空当前的ROI列表
                            self.roi_dict[binn] = []
                            self.roi_displays[binn].clear()
                            self.roi_counts[binn].setText("0")
            except Exception as e:
                QMessageBox.critical(self, "MLColorimeter", "Load config error: " + str(
                    e), QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes)

    def add_roi(self, binn):

        try:
            input_x, input_y, input_width, input_height = self.binn_input_fields[binn]
            x = int(input_x.text().strip())
            y = int(input_y.text().strip())
            width = int(input_width.text().strip())
            height = int(input_height.text().strip())
            # 创建roi并添加到列表
            roi = mlcm.pyCVRect(x, y, width, height)
            self.roi_dict.setdefault(binn, []).append(roi)
            # 显示在控件上
            roi_str = f"{x},{y},{width},{height}"
            self.roi_displays[binn].addItem(roi_str)
            self.roi_counts[binn].setText(str(len(self.roi_dict[binn])))

        except Exception as e:
            QMessageBox.critical(self, "MLColorimeter", "exception" +
                                 str(e), QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes)

    def save_config(self):
        options = QFileDialog.Options()
        file_name, _ = QFileDialog.getSaveFileName(
            self, "Save ROI Config", "", "JSON Files (*.json);;All Files (*)", options=options)
        if file_name:
            # 序列化
            serialized_dict = {}
            for key, value in self.roi_dict.items():
                if isinstance(key, mlcm.Binning):
                    key = mlcm.Binning_to_str(key)
                if isinstance(value, list) and all(isinstance(item, mlcm.pyCVRect) for item in value):
                    serialized_dict[key] = [
                        self.serialize_pyCVRect(rect) for rect in value]
                else:
                    serialized_dict[key] = value
            with open(file_name, 'w') as f:
                json.dump(serialized_dict, f, ensure_ascii=False, indent=4)
            # 发出信号携带生成的字典
            self.roi_config_saved.emit(self.roi_dict)

            # 设置标志为已保存
            self.is_config_saved = True
            reply = QMessageBox.information(
                self, "成功", "保存成功！", QMessageBox.Ok)

            if reply == QMessageBox.Ok:
                self.close()

    def closeEvent(self, event):
        if not self.is_config_saved and self.roi_dict == {}:
            # 如果配置未保存，弹出提示并阻止关闭窗口
            reply = QMessageBox.question(
                self, "MLColorimeter", "配置未保存，确定要关闭窗口吗？", QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if reply == QMessageBox.Yes:
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()

    def serialize_pyCVRect(self, rect: mlcm.pyCVRect):
        return {
            'x': rect.x,
            'y': rect.y,
            'width': rect.width,
            'height': rect.height
        }

    def delete_roi(self, binn):
        try:
            current_item = self.roi_displays[binn].currentItem()
            if current_item is None:
                QMessageBox.warning(self, "警告", "请先选择要删除的ROI", QMessageBox.Ok)
                return

            roi_str = current_item.text()
            # 解析ROi
            roi_coords = list(map(int, roi_str.split(',')))
            roi_list = [int(roi) for roi in roi_coords]
            roi_x = roi_list[0]
            roi_y = roi_list[1]
            roi_w = roi_list[2]
            roi_h = roi_list[3]
            roi_remove = mlcm.pyCVRect(roi_x, roi_y, roi_w, roi_h)
            if binn in self.roi_dict:
                # 找到并删除当前选定的roi
                for index, roi in enumerate(self.roi_dict[binn]):
                    if (roi.x == roi_remove.x and roi.y == roi_remove.y and roi.width == roi_remove.width and roi.height == roi_remove.height):
                        # 只删除第一个匹配的roi
                        del self.roi_dict[binn][index]
                        break  # 找到并删除后退出循环

            row = self.roi_displays[binn].row(current_item)
            self.roi_displays[binn].takeItem(row)
            self.roi_counts[binn].setText(str(len(self.roi_dict[binn])))

        except Exception as e:
            QMessageBox.critical(self, "MLColorimeter", "exception" +
                                 str(e), QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes)
