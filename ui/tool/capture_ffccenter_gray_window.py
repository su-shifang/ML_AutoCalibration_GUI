from PyQt5.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QFileDialog,
    QMessageBox,
    QDialog,
    QVBoxLayout,
    QTextEdit
)
import mlcolorimeter as mlcm
from PyQt5.QtGui import QIntValidator, QDoubleValidator, QIcon
from core.app_config import AppConfig
from core.config_helper import *
from PyQt5.QtCore import pyqtSignal, Qt, QThread
from scripts.capture_ffc_center_gray import calculate_ffc_center_gray
import json
from ui.dialog.ruleeditor_dialog import RuleEditorDialog


class CaptureFFCCenterGrayThread(QThread):
    finished = pyqtSignal()  # 线程完成信号
    error = pyqtSignal(str)  # 错误信号
    status_update = pyqtSignal(str)  # 状态更新信号

    def __init__(self, parameters):
        super().__init__()
        self.parameters = parameters

    def run(self):
        try:
            def callback_wrapper(level: MsgLevel, msg: str):
                self.status_update.emit(msg)
            calculate_ffc_center_gray(status_callback=callback_wrapper,
                                      **self.parameters)  # type: ignore
            self.finished.emit()  # 发送完成信号
        except Exception as e:
            self.error.emit(str(e))  # 发送错误信号


class CaptureFFCCenterGrayWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("capture ffc center gray")
        self.setGeometry(200, 200, 800, 500)
        self.colorimeter = AppConfig.get_colorimeter()
        self.setWindowFlags(Qt.Window | Qt.WindowMaximizeButtonHint |
                            Qt.WindowMinimizeButtonHint | Qt.WindowCloseButtonHint)  # type: ignore
        self.setWindowIcon(QIcon(
            "D:/pythonObject/ML_AutoCalibration_GUI/ML_AutoCalibration_GUI/FingerPrintScanMTF.ico"))
        self.intValidator = QIntValidator()
        self.doubleValidator = QDoubleValidator()
        self.dialog_title = "选择文件夹"
        self.default_path = ""
        self.save_path = ""
        self.init_ui()

        self.is_running = False

    def init_ui(self):
        layout = QVBoxLayout(self)

        # EYE1目录选择
        lay1 = QHBoxLayout()
        lay1.addWidget(QLabel("EYE1根目录："))
        self.edt_eye1 = QLineEdit()
        lay1.addWidget(self.edt_eye1)
        btn_eye1 = QPushButton("选择文件夹")
        btn_eye1.clicked.connect(self.select_eye1)
        lay1.addWidget(btn_eye1)
        layout.addLayout(lay1)

        # 输出目录
        lay2 = QHBoxLayout()
        lay2.addWidget(QLabel("结果输出目录："))
        self.edt_out = QLineEdit()
        lay2.addWidget(self.edt_out)
        btn_out = QPushButton("选择文件夹")
        btn_out.clicked.connect(self.select_out)
        lay2.addWidget(btn_out)
        layout.addLayout(lay2)

        lay2_1 = QHBoxLayout()
        lay2_1.addWidget(QLabel("aperture列表（3mm 2.65mm），以空格隔开："))
        self.line_edit_aperturelist = QLineEdit()
        self.line_edit_aperturelist.setText("3mm")
        lay2_1.addWidget(self.line_edit_aperturelist)
        layout.addLayout(lay2_1)

        # 输出文件名输入框
        lay3 = QHBoxLayout()
        lay3.addWidget(QLabel(
            "nd列表, (4: ND0, 5: ND1, 6: ND2, 7:ND3, 8:ND4), 以空格隔开"))
        self.line_edit_ndlist = QLineEdit()
        self.line_edit_ndlist.setText("4 5 6 7 8")
        lay3.addWidget(self.line_edit_ndlist)
        layout.addLayout(lay3)

        lay4_1 = QHBoxLayout()
        lay4_1.addWidget(QLabel(
            "光源列表, (R G B W), 以空格隔开"))
        self.line_edit_lightlist = QLineEdit()
        self.line_edit_lightlist.setText("R G B W")
        lay4_1.addWidget(self.line_edit_lightlist)
        layout.addLayout(lay4_1)

        lay4 = QHBoxLayout()
        lay4.addWidget(QLabel(
            "xyz列表, (1: X, 2: Y, 3: Z, 10: Clear, 12: YA), 以空格隔开"))
        self.line_edit_xyzlist = QLineEdit()
        self.line_edit_xyzlist.setText("1")
        lay4.addWidget(self.line_edit_xyzlist)
        layout.addLayout(lay4)

        lay5 = QHBoxLayout()
        lay5.addWidget(QLabel("roi设置: "))
        lay5.addWidget(QLabel("x_input: "))
        self.line_edit_x_input = QLineEdit()
        self.line_edit_x_input.setValidator(self.intValidator)
        self.line_edit_x_input.setText("0")
        lay5.addWidget(self.line_edit_x_input)

        lay5.addWidget(QLabel("y_input: "))
        self.line_edit_y_input = QLineEdit()
        self.line_edit_y_input.setValidator(self.intValidator)
        self.line_edit_y_input.setText("0")
        lay5.addWidget(self.line_edit_y_input)

        lay5.addWidget(QLabel("width_input: "))
        self.line_edit_width_input = QLineEdit()
        self.line_edit_width_input.setValidator(self.intValidator)
        self.line_edit_width_input.setText("300")
        lay5.addWidget(self.line_edit_width_input)

        lay5.addWidget(QLabel("height_input: "))
        self.line_edit_height_input = QLineEdit()
        self.line_edit_height_input.setValidator(self.intValidator)
        self.line_edit_height_input.setText("300")
        lay5.addWidget(self.line_edit_height_input)
        layout.addLayout(lay5)

        # 开始按钮
        self.btn_start = QPushButton("开始计算")
        self.btn_start.clicked.connect(self.start_capture)
        layout.addWidget(self.btn_start)

        # 日志框
        layout.addWidget(QLabel("运行日志："))
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        layout.addWidget(self.log_text)

    def select_out(self):
        p = QFileDialog.getExistingDirectory(self, "选择输出文件夹")
        if p:
            self.edt_out.setText(p)

    def select_eye1(self):
        p = QFileDialog.getExistingDirectory(self, "选择EYE1文件夹")
        if p:
            self.edt_eye1.setText(p)

    def start_capture(self):
        self.eye1_path = self.edt_eye1.text().strip()
        self.out_path = self.edt_out.text().strip()
        if not self.eye1_path or not self.out_path:
            self.log_text.append("⚠️ 请先选择EYE1目录和输出目录！")
            return
        nd_num = [int(nd)
                  for nd in self.line_edit_ndlist.text().strip().split()]
        self.nd_list = [mlcm.MLFilterEnum(nd) for nd in nd_num]
        xyz_num = [int(xyz)
                   for xyz in self.line_edit_xyzlist.text().strip().split()]
        self.xyz_list = [mlcm.MLFilterEnum(xyz) for xyz in xyz_num]
        self.lightsource_list = self.line_edit_lightlist.text().strip().split()

        self.aperture_list = self.line_edit_aperturelist.text().strip().split()

        self.x_input = int(self.line_edit_x_input.text())
        self.y_input = int(self.line_edit_y_input.text())
        self.width_input = int(self.line_edit_width_input.text())
        self.height_input = int(self.line_edit_height_input.text())
        self.roi = mlcm.pyCVRect(
            self.x_input, self.y_input, self.width_input, self.height_input)

        params = {
            'eye1_path': self.eye1_path,
            'save_path': self.out_path,
            'aperture_list': self.aperture_list,
            'light_source_list': self.lightsource_list,
            'nd_list': self.nd_list,
            'xyz_list': self.xyz_list,
            'roi': self.roi
        }
        self.log_text.append("===== 开始计算 =====")

        self.is_running = True

        self.thread = CaptureFFCCenterGrayThread(params)
        self.thread.finished.connect(self.on_finish)
        self.thread.error.connect(self.on_error)
        self.thread.status_update.connect(self.on_log)
        self.thread.start()

    def on_log(self, msg):
        self.log_text.append(msg)
        # 自动滚动到最新一行
        cursor = self.log_text.textCursor()
        cursor.movePosition(cursor.End)
        self.log_text.setTextCursor(cursor)

    def on_finish(self):
        self.btn_start.setEnabled(True)
        self.is_running = False
        self.log_text.append(f"✅ 检测完成!")

    def on_error(self, error_message):
        self.btn_start.setEnabled(True)
        self.is_running = False
        self.log_text.append(f"❌ 扫描失败！{error_message}")

    def closeEvent(self, event):
        if self.is_running:
            QMessageBox.warning(self, "警告", "扫描任务正在运行，无法关闭窗口！")
            event.ignore()
        else:
            event.accept()
