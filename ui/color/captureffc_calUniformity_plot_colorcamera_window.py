from PyQt5.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QFileDialog,
    QSizePolicy,
    QMessageBox,
    QGridLayout,
    QSpacerItem,
    QRadioButton,
    QButtonGroup,
    QCheckBox,
    QDialog,
    QComboBox,
    QPlainTextEdit
)
from PyQt5.QtGui import QIntValidator, QDoubleValidator, QIcon, QColor, QTextCharFormat
from core.app_config import AppConfig
from core.config_helper import UiConfigHelper, MsgLevel, BINN_SERIAL, LIGHT_ID_MAP
from PyQt5.QtCore import pyqtSignal, Qt, QThread
import mlcolorimeter as mlcm
from ui.dialog.exposureconfig_window import ExposureConfigWindow
from scripts.captureffc_calUniformity_plot_colorcamera import cal_synthetic_mean_images2, capture_ffc_images2, cal_uniformity2
from ui.dialog.rx_config_window import RXConfigWindow
from ui.dialog.roi_config_window import ROIConfigWindow
import os
from datetime import datetime


class CaptureFFCThread(QThread):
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
            capture_ffc_images2(
                status_callback=callback_wrapper, **self.parameters)  # type: ignore
            self.finished.emit()

        except Exception as e:
            self.error.emit(str(e))


class CalSyntheticThread(QThread):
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
            cal_synthetic_mean_images2(
                status_callback=callback_wrapper, **self.parameters)  # type: ignore
            self.finished.emit()

        except Exception as e:
            self.error.emit(str(e))


class CalUniformityThread(QThread):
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
            cal_uniformity2(
                status_callback=callback_wrapper, **self.parameters)  # type: ignore
            self.finished.emit()

        except Exception as e:
            self.error.emit(str(e))


class CaptureFFCCalUniformityPlotColorCameraWindow(QDialog):
    def __init__(self, path, parent=None):
        super().__init__(parent)
        self.setWindowTitle("CaptureFFCCalUniformityPlot_ColorCamera")
        self.setGeometry(200, 200, 800, 500)
        self.setWindowFlags(Qt.Window | Qt.WindowMaximizeButtonHint |
                            Qt.WindowMinimizeButtonHint | Qt.WindowCloseButtonHint)  # type: ignore
        self.setWindowIcon(QIcon(
            "D:/pythonObject/ML_AutoCalibration_GUI/ML_AutoCalibration_GUI/FingerPrintScanMTF.ico"))
        self.colorimeter = AppConfig.get_colorimeter()
        self.intValidator = QIntValidator()
        self.doubleValidator = QDoubleValidator()
        self.dialog_title = "选择文件夹"
        self.default_path = ""
        self.module_id = 1
        self.eye1_path = path
        self.rx_dict = {}
        self.roi_dict = {}
        self.exposure_map_obj = {}
        self.exposure_mode = ['Auto', 'Fixed']
        self.binning_selector = ['Logic', 'Sensor']
        self.binning_mode = ['AVERAGE', 'SUM']
        self.pixel_format = ['MLMono8', 'MLMono10', 'MLMono12',
                             'MLMono16', 'MLRGB24', 'MLBayer', 'MLBayerGB8', 'MLBayerGB12']
        self.log_file_path = ""
        self.cfg_helper = UiConfigHelper(
            "captureffc_uniformity_colorcamera_params.json")
        self._init_ui()

        self.is_running = False
        self.threads = []  # 存储活动线程
        # =====================默认参数，加载历史参数并回填UI==============================
        self.default_ui_params = {
            "binning": "0",
            "binning_list": "0 1",
            "nd_text": "4",
            "xyz_text": "1",
            "capture_times": "1",
            "half_size": "3600",
            "vrange": "1500 3900",
            "do_ffc": False,
            "do_uniformity": False,
            "do_rx": False,
            "sph_text": "-6 -5 -4 -3 -2 -1 0 1 2 3 4 5 6",
            "cyl_text": "-4 -3.75 -3.5 -3.25 -3 -2.75 -2.5 -2.25 -2 -1.75 -1.5 -1.25 -1 -0.75 -0.5 -0.25 0",
            "axis_text": "0 15 30 45 60 75 90 105 120 135 150 165 180",
            "light_source": "W",
            "save_path": "",
            "exposure_map_serial": {},
            "roi_map": {},
            "rx_map": {}
        }
        self.cur_ui_params = self.cfg_helper.load_params(
            self.default_ui_params)
        self.fill_ui_by_params(self.cur_ui_params)

    def _init_ui(self):
        grid_layout = QGridLayout()

        self.label_binn = QLabel()
        self.label_binn.setText(
            "平场图像采集 binning: (0: 1X1, 1: 2X2, 2: 4X4, 3: 8X8, 4: 16X16),仅输入一个值，如0，表示1X1")
        grid_layout.addWidget(self.label_binn, 0, 0)

        self.line_edit_binn = QLineEdit()
        self.line_edit_binn.setValidator(self.intValidator)
        self.line_edit_binn.setText("0")
        self.line_edit_binn.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Fixed)
        grid_layout.addWidget(self.line_edit_binn, 1, 0)

        self.label_binnlist = QLabel()
        self.label_binnlist.setText(
            "计算FFC,FourColor均匀性 binning列表, (0: 1X1, 1: 2X2, 2: 4X4, 3: 8X8, 4: 16X16), 以空格隔开，输入一个以上的值，如0 1"
        )
        grid_layout.addWidget(self.label_binnlist, 2, 0)

        self.line_edit_binnlist = QLineEdit()
        self.line_edit_binnlist.setText("0")
        self.line_edit_binnlist.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Fixed)
        grid_layout.addWidget(self.line_edit_binnlist, 3, 0)

        self.label_ndlist = QLabel()
        self.label_ndlist.setText(
            "nd列表, (4: ND0, 5: ND1, 6: ND2, 7:ND3, 8:ND4), 以空格隔开，输入一个以上的值，如4 5")
        grid_layout.addWidget(self.label_ndlist, 4, 0)
        self.line_edit_ndlist = QLineEdit()
        self.line_edit_ndlist.setText("4")
        self.line_edit_ndlist.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Fixed)
        grid_layout.addWidget(self.line_edit_ndlist, 5, 0)

        self.label_xyzlist = QLabel()
        self.label_xyzlist.setText(
            "xyz列表, (1: X, 2: Y, 3: Z, 10: Clear, 12: YA), 以空格隔开，输入一个以上的值，如1 2")
        grid_layout.addWidget(self.label_xyzlist, 6, 0)
        self.line_edit_xyzlist = QLineEdit()
        self.line_edit_xyzlist.setText("1")
        self.line_edit_xyzlist.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Fixed)
        grid_layout.addWidget(self.line_edit_xyzlist, 7, 0)

        self.btn_load_config = QPushButton("曝光时间配置")
        self.btn_load_config.clicked.connect(self.load_exposure_config)
        grid_layout.addWidget(self.btn_load_config, 7, 1)

        self.label_capture_times = QLabel(
            "capture_times:(multi frame averaging)")
        grid_layout.addWidget(self.label_capture_times, 8, 0)
        self.line_edit_capture_times = QLineEdit()
        self.line_edit_capture_times.setValidator(self.intValidator)
        self.line_edit_capture_times.setText("1")
        self.line_edit_capture_times.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Fixed)
        grid_layout.addWidget(self.line_edit_capture_times, 9, 0)

        self.label_half_size = QLabel("half_size:")
        grid_layout.addWidget(self.label_half_size, 10, 0)
        self.line_edit_half_size = QLineEdit()
        self.line_edit_half_size.setValidator(self.intValidator)
        self.line_edit_half_size.setText("3600")
        self.line_edit_half_size.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Fixed)
        grid_layout.addWidget(self.line_edit_half_size, 11, 0)

        self.label_vrange = QLabel("vrange:(多个输入如15 300，以空格隔开)")
        grid_layout.addWidget(self.label_vrange, 12, 0)
        self.line_edit_vrange = QLineEdit()
        self.line_edit_vrange.setText("15 300")
        self.line_edit_vrange.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Fixed)
        grid_layout.addWidget(self.line_edit_vrange, 13, 0)

        self.cb_captureffc = QCheckBox("启用FFC拍图")
        self.cb_captureffc.setChecked(False)
        grid_layout.addWidget(self.cb_captureffc, 14, 0)

        self.cb_calculate_synthetic = QCheckBox("计算FFC synthetic图像")
        self.cb_calculate_synthetic.setChecked(False)
        grid_layout.addWidget(self.cb_calculate_synthetic, 15, 0)

        self.btn_roi_config = QPushButton("ROI列表配置")
        self.btn_roi_config.clicked.connect(self._roi_config)
        grid_layout.addWidget(self.btn_roi_config, 15, 1)

        self.cb_calculate_uniformity = QCheckBox("计算FFC FourColor均匀性")
        self.cb_calculate_uniformity.setChecked(False)
        self.cb_calculate_uniformity.stateChanged.connect(self._useRX_config)
        grid_layout.addWidget(self.cb_calculate_uniformity, 16, 0)

        self.btn_rx_config = QPushButton("RX列表配置")
        self.btn_rx_config.clicked.connect(self._rx_config)
        grid_layout.addWidget(self.btn_rx_config, 16, 1)

        self.label_exposure_mode = QLabel(" exposure_mode：")
        grid_layout.addWidget(self.label_exposure_mode, 17, 0)
        self.line_edit_exposure_mode = QComboBox()
        self.line_edit_exposure_mode.addItems(self.exposure_mode)
        self.line_edit_exposure_mode.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Fixed)
        grid_layout.addWidget(self.line_edit_exposure_mode, 18, 0)

        self.label_exposure_time = QLabel("exposure_time(ms)：")
        grid_layout.addWidget(self.label_exposure_time, 19, 0)
        self.line_edit_exposure_time = QLineEdit()
        self.line_edit_exposure_time.setValidator(self.doubleValidator)
        self.line_edit_exposure_time.setText("100")
        self.line_edit_exposure_time.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Fixed)
        grid_layout.addWidget(self.line_edit_exposure_time, 20, 0)

        self.cb_useRX = QCheckBox()
        self.cb_useRX.setText("启用RX")
        self.cb_useRX.setChecked(False)
        self.cb_useRX.stateChanged.connect(self._useRX_state_changed)
        grid_layout.addWidget(self.cb_useRX, 21, 0)

        self.label_sphlist = QLabel()
        self.label_sphlist.setText(
            "平场图像采集 sph列表, (例如: -6 -5 -4 -3 -2 -1 0 1 2 3 4 5 6), 以空格隔开")
        grid_layout.addWidget(self.label_sphlist, 22, 0)

        self.line_edit_sphlist = QLineEdit()
        self.line_edit_sphlist.setText("-6 -5 -4 -3 -2 -1 0 1 2 3 4 5 6")
        self.line_edit_sphlist.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Fixed)
        grid_layout.addWidget(self.line_edit_sphlist, 23, 0)

        self.label_cyllist = QLabel()
        self.label_cyllist.setText(
            "平场图像采集 cyl列表, (例如: -4 -3.5 -3 -2.5 -2 -1.5 -1 -0.5 0), 以空格隔开")
        grid_layout.addWidget(self.label_cyllist, 24, 0)

        self.line_edit_cyllist = QLineEdit()
        self.line_edit_cyllist.setText(
            "-4 -3.75 -3.5 -3.25 -3 -2.75 -2.5 -2.25 -2 -1.75 -1.5 -1.25 -1 -0.75 -0.5 -0.25 0")
        self.line_edit_cyllist.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Fixed)
        grid_layout.addWidget(self.line_edit_cyllist, 25, 0)

        self.label_axislist = QLabel()
        self.label_axislist.setText(
            "平场图像采集 axis列表, (例如: 0 15 30 45 60 75 90 105 120 135 150 165), 以空格隔开")
        grid_layout.addWidget(self.label_axislist, 26, 0)

        self.line_edit_axislist = QLineEdit()
        self.line_edit_axislist.setText(
            "0 15 30 45 60 75 90 105 120 135 150 165")
        self.line_edit_axislist.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Fixed)
        grid_layout.addWidget(self.line_edit_axislist, 27, 0)

        h_layout = QHBoxLayout()
        self.cb_R = QRadioButton()
        self.cb_R.setText("R")
        self.cb_R.setChecked(False)

        h_layout = QHBoxLayout()
        self.cb_G = QRadioButton()
        self.cb_G.setText("G")
        self.cb_G.setChecked(False)

        h_layout = QHBoxLayout()
        self.cb_B = QRadioButton()
        self.cb_B.setText("B")
        self.cb_B.setChecked(False)

        h_layout = QHBoxLayout()
        self.cb_W = QRadioButton()
        self.cb_W.setText("W")
        self.cb_W.setChecked(True)

        self.rgbw_btngroup = QButtonGroup(self)
        self.rgbw_btngroup.addButton(self.cb_R, 1)
        self.rgbw_btngroup.addButton(self.cb_G, 2)
        self.rgbw_btngroup.addButton(self.cb_B, 3)
        self.rgbw_btngroup.addButton(self.cb_W, 4)
        self.rgbw_btngroup.idClicked.connect(
            self._rgbw_changed)  # type: ignore

        h_layout.addWidget(self.cb_R)
        h_layout.addWidget(self.cb_G)
        h_layout.addWidget(self.cb_B)
        h_layout.addWidget(self.cb_W)
        grid_layout.addLayout(h_layout, 28, 0)

        self.label_path = QLabel()
        self.label_path.setText("保存路径:")
        grid_layout.addWidget(self.label_path, 29, 0)

        self.line_edit_path = QLineEdit()
        self.line_edit_path.setReadOnly(True)  # 设置为只读
        self.line_edit_path.setPlaceholderText("未选择文件夹")
        self.line_edit_path.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Fixed)
        grid_layout.addWidget(self.line_edit_path, 30, 0)

        self.btn_browse = QPushButton("浏览...")
        self.btn_browse.clicked.connect(self._open_folder_dialog)
        grid_layout.addWidget(self.btn_browse, 30, 1)

        self.btn_capture = QPushButton("开始拍图及计算FFC,FourColor均匀性")
        self.btn_capture.clicked.connect(self._start_capture_calculate)
        grid_layout.addWidget(self.btn_capture, 31, 0)

        self.log_box = QPlainTextEdit()
        self.log_box.setReadOnly(True)
        grid_layout.addWidget(self.log_box, 32, 0)

        spacer = QSpacerItem(20, 40, QSizePolicy.Minimum,
                             QSizePolicy.Expanding)
        grid_layout.addItem(spacer)
        self.setLayout(grid_layout)

        self.label_sphlist.hide()
        self.line_edit_sphlist.hide()
        self.label_cyllist.hide()
        self.line_edit_cyllist.hide()
        self.label_axislist.hide()
        self.line_edit_axislist.hide()
        self.cb_calculate_synthetic.hide()
        self.btn_rx_config.hide()
        self.btn_roi_config.hide()
        self.label_exposure_mode.hide()
        self.label_exposure_time.hide()
        self.line_edit_exposure_mode.hide()
        self.line_edit_exposure_time.hide()

    # 回填UI

    def fill_ui_by_params(self, p):
        self.line_edit_binn.setText(p["binning"])
        self.line_edit_binnlist.setText(p["binning_list"])
        self.line_edit_ndlist.setText(p["nd_text"])
        self.line_edit_xyzlist.setText(p["xyz_text"])
        self.line_edit_capture_times.setText(p["capture_times"])
        self.line_edit_half_size.setText(p["half_size"])
        self.line_edit_vrange.setText(p["vrange"])
        self.cb_captureffc.setChecked(p["do_ffc"])
        self.cb_calculate_uniformity.setChecked(p["do_uniformity"])
        self.cb_useRX.setChecked(p["do_rx"])
        self.line_edit_sphlist.setText(p["sph_text"])
        self.line_edit_cyllist.setText(p["cyl_text"])
        self.line_edit_axislist.setText(p["axis_text"])
        light_val = p["light_source"]
        btn_id = LIGHT_ID_MAP[light_val]
        self.rgbw_btngroup.button(btn_id).setChecked(True)

        self.line_edit_path.setText(p["save_path"])

        serial_map = p.get("exposure_map_serial", {})
        self.exposure_map_obj = self.cfg_helper.build_exposure_map(serial_map)

        roi_serial = p.get("roi_map", {})
        self.roi_dict = {}
        for binn, roi_list in roi_serial.items():
            binning = BINN_SERIAL[binn]
            self.roi_dict.setdefault(binning, [])
            for roi_data in roi_list:
                # 解析每个roi数据
                roi = mlcm.pyCVRect(
                    roi_data['x'], roi_data['y'], roi_data['width'], roi_data['height'])
                self.roi_dict[binning].append(roi)

        rx_serial = p.get("rx_map", {})
        self.rx_dict = {}
        for nd_str, rx_list in rx_serial.items():
            nd_enum = mlcm.str_to_MLFilterEnum(nd_str)
            self.rx_dict[nd_enum] = rx_list

    # 读取当前UI所有参数，序列化
    def read_ui_params(self):
        exp_serial = {}
        for nd_enum, xyz_dict in self.exposure_map_obj.items():
            exp_serial[nd_enum.name] = {}
            for xyz_enum, s in xyz_dict.items():
                exp_serial[nd_enum.name][xyz_enum.name] = {
                    "exposure_mode": s.exposure_mode.name,
                    "exposure_time": s.exposure_time
                }
        roi_map = {}
        for binn, roi_list in self.roi_dict.items():
            roi_map[mlcm.Binning_to_Int(binn)] = [
                self.cfg_helper.serialize_pyCVRect(rect) for rect in roi_list]

        rx_map = {}
        for nd_enum, rx_list in self.rx_dict.items():
            rx_map[nd_enum.name] = rx_list

        return {
            "binning": self.line_edit_binn.text().strip(),
            "binning_list": self.line_edit_binnlist.text().strip(),
            "nd_text": self.line_edit_ndlist.text().strip(),
            "xyz_text": self.line_edit_xyzlist.text().strip(),
            "capture_times": self.line_edit_capture_times.text().strip(),
            "half_size": self.line_edit_half_size.text().strip(),
            "vrange": self.line_edit_vrange.text().strip(),
            "do_ffc": self.cb_captureffc.isChecked(),
            "do_uniformity": self.cb_calculate_uniformity.isChecked(),
            "do_rx": self.cb_useRX.isChecked(),
            "sph_text": self.line_edit_sphlist.text().strip(),
            "cyl_text": self.line_edit_cyllist.text().strip(),
            "axis_text": self.line_edit_axislist.text().strip(),
            "light_source": self.rgbw_btngroup.checkedButton().text(),
            "save_path": self.line_edit_path.text().strip(),
            "exposure_map_serial": exp_serial,
            "roi_map": roi_map,
            "rx_map": rx_map
        }

    def _rgbw_changed(self, btn_id):
        try:
            self.light_source = LIGHT_ID_MAP[btn_id]
            self.colorimeter.ml_bino_manage.ml_get_module_by_id(
                self.module_id).ml_set_light_source(self.light_source)
        except Exception as e:
            QMessageBox.critical(self, "MLColorimeter", f"exception: {e}",
                                 QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes)

    def _useRX_config(self):
        show_weights = [
            self.btn_rx_config,
            self.btn_roi_config,
            self.label_exposure_mode,
            self.label_exposure_time,
            self.line_edit_exposure_mode,
            self.line_edit_exposure_time
        ]
        checked = self.cb_calculate_uniformity.isChecked()
        for w in show_weights:
            w.setVisible(checked)

    def _start_capture_calculate(self):
        try:
            nd_enum = [int(nd)
                       for nd in self.line_edit_ndlist.text().strip().split()]
            self.nd_list = [mlcm.MLFilterEnum(nd) for nd in nd_enum]
            self.binn = mlcm.Binning(int(self.line_edit_binn.text()))
            self.capture_times = int(self.line_edit_capture_times.text())
            self.uniformity_path = self.line_edit_path.text()
            self.use_RX = self.cb_useRX.isChecked()
            if self.use_RX:
                self.sph_list = [
                    float(sph) for sph in self.line_edit_sphlist.text().strip().split()]
                self.cyl_list = [
                    float(cyl) for cyl in self.line_edit_cyllist.text().strip().split()]
                self.axis_list = [
                    int(axis) for axis in self.line_edit_axislist.text().strip().split()]
            else:
                self.sph_list = self.cyl_list = [0]
                self.axis_list = [0]
            xyz_enum = [int(xyz)
                        for xyz in self.line_edit_xyzlist.text().strip().split()]
            self.xyz_list = [mlcm.MLFilterEnum(xyz) for xyz in xyz_enum]
            self.half_size = int(self.line_edit_half_size.text())
            self.vrange = [
                float(vrange) for vrange in self.line_edit_vrange.text().strip().split()]
            # 新建日志文件
            self.log_file_path = os.path.join(
                self.cfg_helper.log_path, f"captureffc_uniformity_colorcamera_log.txt")

            self.btn_capture.setEnabled(False)
            self.is_running = True

            self.start_capture_ffc()

        except Exception as e:
            QMessageBox.critical(self, "MLColorimeter", "exception" + e,  # type: ignore
                                 QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes)
            self.btn_capture.setEnabled(True)
            self.is_running = False

    def start_capture_ffc(self):
        if self.cb_captureffc.isChecked():
            if not self.exposure_map_obj:
                QMessageBox.warning(self, "MLColorimeter",
                                    "曝光时间未设置", QMessageBox.Ok)
                self.btn_capture.setEnabled(True)
                self.is_running = False
                return
            ffc_parameters = {
                'colorimeter': self.colorimeter,
                'nd_list': self.nd_list,
                'binn': self.binn,
                'exposure_map': self.exposure_map_obj,
                'capture_times': self.capture_times,
                'save_path': self.eye1_path,
                'use_RX': self.use_RX,
                'sph_list': self.sph_list,
                'cyl_list': self.cyl_list,
                'axis_list': self.axis_list
            }
            ffc_thread = CaptureFFCThread(ffc_parameters)
            self.threads.append(ffc_thread)  # 添加到活动线程列表
            ffc_thread.finished.connect(self.start_calculate_synthetic)
            ffc_thread.error.connect(self._on_capture_error)
            ffc_thread.status_update.connect(self.flush_log)
            ffc_thread.start()
        else:
            self.start_calculate_synthetic()

    def start_calculate_synthetic(self):
        if self.use_RX and self.cb_calculate_synthetic.isChecked():
            synthetic_parameters = {
                'colorimeter': self.colorimeter,
                'nd_list': self.nd_list,
                'xyz_list': self.xyz_list,
                'save_path': self.eye1_path
            }
            synthetic_thread = CalSyntheticThread(synthetic_parameters)
            self.threads.append(synthetic_thread)
            synthetic_thread.finished.connect(self.start_calculate_uniformity)
            synthetic_thread.error.connect(self._on_capture_error)
            synthetic_thread.status_update.connect(self.flush_log)
            synthetic_thread.start()
        else:
            self.start_calculate_uniformity()

    def start_calculate_uniformity(self):
        if self.cb_calculate_uniformity.isChecked():
            if not self.roi_dict:
                QMessageBox.warning(self, "MLColorimeter",
                                    "ROI未配置", QMessageBox.Ok)
                self.btn_capture.setEnabled(True)
                self.is_running = False
                return
            if not self.rx_dict:
                QMessageBox.warning(self, "MLColorimeter",
                                    "RX未配置", QMessageBox.Ok)
                self.btn_capture.setEnabled(True)
                self.is_running = False
                return
            if not self.uniformity_path:
                QMessageBox.warning(self, "MLColorimeter",
                                    "保存路径不能为空", QMessageBox.Ok)
                return
            exposure_mode = self.get_current_exposure_mode()
            exposure_time = float(self.line_edit_exposure_time.text())
            self.exposure = mlcm.pyExposureSetting(
                exposure_mode=exposure_mode, exposure_time=exposure_time)
            binn_enum = [
                int(binn) for binn in self.line_edit_binnlist.text().strip().split()]
            self.binn_list = [mlcm.Binning(binn) for binn in binn_enum]
            uniformity_parameters = {
                'colorimeter': self.colorimeter,
                'half_size': self.half_size,
                'vrange': self.vrange,
                'nd_list': self.nd_list,
                'xyz_list': self.xyz_list,
                'uniformity_path': self.uniformity_path,
                'binn_list': [mlcm.Binning(int(binn)) for binn in self.line_edit_binnlist.text().strip().split()],
                'exposure': self.exposure,
                'roi_dict': self.roi_dict,
                'use_RX': self.use_RX,
                'rx_dict': self.rx_dict
            }
            uniformity_thread = CalUniformityThread(uniformity_parameters)
            self.threads.append(uniformity_thread)
            uniformity_thread.finished.connect(self.on_all_tasks_finished)
            uniformity_thread.error.connect(self._on_capture_error)
            uniformity_thread.status_update.connect(self.flush_log)
            uniformity_thread.start()
        else:
            self.on_all_tasks_finished()

    def on_all_tasks_finished(self):
        QMessageBox.information(self, "MLColorimeter", "完成!", QMessageBox.Ok)
        self.btn_capture.setEnabled(True)
        self.is_running = False  # 标识定标完成

    def _on_capture_finished(self):
        QMessageBox.information(self, "MLColorimeter", "完成!", QMessageBox.Ok)
        self.btn_capture.setEnabled(True)
        self.is_running = False  # 标识定标完成

    def _on_capture_error(self, error_message):
        QMessageBox.critical(self, "MLColorimeter",
                             "发生错误: " + error_message, QMessageBox.Ok)
        self.btn_capture.setEnabled(True)
        self.is_running = False  # 标识定标完成

    def flush_log(self, msg):
        cursor = self.log_box.textCursor()
        cursor.movePosition(cursor.End)

        fmt = QTextCharFormat()
        # 文字固定黑色，只靠前面emoji区分等级
        fmt.setForeground(QColor("#000000"))
        if "info" in msg.lower():
            prefix = "🟢 "
        elif "error" in msg.lower():
            prefix = "🔴 "
        elif "warn" in msg.lower():
            prefix = "🟡 "
        else:
            prefix = "⚪ "
        full_text = f"{prefix}{datetime.now().strftime('%Y-%m-%d_%H-%M-%S.%f')[:-3]} {msg}\n"
        cursor.insertText(full_text, fmt)
        self.log_box.setTextCursor(cursor)
        # 自动滚动到底部
        sb = self.log_box.verticalScrollBar()
        sb.setValue(sb.maximum())

        # 写入本地txt日志
        if self.log_file_path:
            try:
                with open(self.log_file_path, "a", encoding="utf-8") as f:
                    f.write(full_text)
            except Exception as log_err:
                # 日志写入失败不打断主流程
                print(f"write log file failed: {log_err}")

    def closeEvent(self, event):
        if self.is_running:
            # 如果正在进行定标，拦截关闭事件
            event.ignore()
            QMessageBox.warning(self, "警告", "定标进行中，请勿关闭窗口", QMessageBox.Ok)
        else:
            # ==============关闭窗口保存当前UI参数====================
            p = self.read_ui_params()
            self.cfg_helper.save_params(p)
            event.accept()

    def _rx_config(self):
        try:
            nd_text = self.line_edit_ndlist.text().strip().split()
            if not nd_text:
                QMessageBox.warning(self, "MLColorimeter",
                                    "nd列表不能为空", QMessageBox.Ok)
                return
            nd_enum = [int(nd)
                       for nd in self.line_edit_ndlist.text().strip().split()]
            nd_list = [mlcm.MLFilterEnum(nd) for nd in nd_enum]
            self.rx_config_window = RXConfigWindow(
                nd_list, rx_dict=self.rx_dict)
            # 连接信号
            self.rx_config_window.config_saved.connect(self.update_rx_config)
            self.rx_config_window.exec_()
        except Exception as e:
            QMessageBox.critical(self, "MLColorimeter", "exception" + e,  # type: ignore
                                 QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes)

    def _roi_config(self):
        try:
            binn_text = self.line_edit_binnlist.text().strip().split()
            if not binn_text:
                QMessageBox.warning(self, "MLColorimeter",
                                    "binning列表不能为空", QMessageBox.Ok)
                return
            binn_enum = [
                int(binn) for binn in self.line_edit_binnlist.text().strip().split()]
            binn_list = [mlcm.Binning(binn) for binn in binn_enum]
            self.roi_config_window = ROIConfigWindow(
                binn_list, roi_dict=self.roi_dict)
            # 连接信号
            self.roi_config_window.roi_config_saved.connect(
                self.update_roi_config)
            self.roi_config_window.exec_()
        except Exception as e:
            QMessageBox.critical(self, "MLColorimeter", "exception" + e,  # type: ignore
                                 QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes)

    def update_rx_config(self, rx_map):
        self.rx_dict = {}
        try:
            for nd_str, rx_list in rx_map.items():
                nd_enum = mlcm.str_to_MLFilterEnum(nd_str)
                self.rx_dict[nd_enum] = rx_list
        except Exception as e:
            QMessageBox.critical(self, "MLColorimeter", "exception" + e,  # type: ignore
                                 QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes)

    def update_roi_config(self, roi_map):
        self.roi_dict = {}
        try:
            for binn, roi_list in roi_map.items():
                self.roi_dict[binn] = roi_list
        except Exception as e:
            QMessageBox.critical(self, "MLColorimeter", "exception" + e,  # type: ignore
                                 QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes)

    def _open_folder_dialog(self):
        # 打开文件夹选择对话框
        folder_path = QFileDialog.getExistingDirectory(
            self,
            self.dialog_title,
            self.default_path if self.default_path else "",  # 初始路径
            options=QFileDialog.ShowDirsOnly | QFileDialog.DontResolveSymlinks,  # type: ignore
        )

        if not folder_path:
            return
        self.save_path = folder_path
        self.line_edit_path.setText(folder_path)

    def _useRX_state_changed(self):
        show_weights = [
            self.label_sphlist,
            self.line_edit_sphlist,
            self.label_cyllist,
            self.line_edit_cyllist,
            self.label_axislist,
            self.line_edit_axislist,
            self.cb_calculate_synthetic,
            self.cb_calculate_synthetic
        ]
        checked = self.cb_useRX.isChecked()
        for w in show_weights:
            w.setVisible(checked)
        self.cb_calculate_synthetic.setChecked(checked)

    def load_exposure_config(self):
        try:
            nd_list = self.line_edit_ndlist.text().strip().split()
            xyz_list = self.line_edit_xyzlist.text().strip().split()
            self.exposure_config_window = ExposureConfigWindow(
                nd_list, xyz_list, self.exposure_map_obj)
            # 连接信号
            self.exposure_config_window.config_saved.connect(
                self.update_config)
            self.exposure_config_window.exec_()
        except Exception as e:
            QMessageBox.critical(self, "MLColorimeter", "exception" + e,  # type: ignore
                                 QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes)

    def update_config(self, exposure_map):
        # print("Received exposure map:", exposure_map)
        self.exposure_map_obj = self.cfg_helper.build_exposure_map(
            exposure_map)

    def get_current_exposure_mode(self):
        # 获取当前选择的项
        selected_mode = self.line_edit_exposure_mode.currentText()
        if selected_mode == 'Auto':
            return mlcm.ExposureMode.Auto
        else:
            return mlcm.ExposureMode.Fixed
