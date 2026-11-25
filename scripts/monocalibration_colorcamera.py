import mlcolorimeter as mlcm
import cv2
import os
import json
import logging
import numpy as np
import tkinter as tk
from tkinter import messagebox
import pandas as pd
from datetime import datetime
from typing import List, Optional, Callable, Literal
import time
MsgLevel = Literal["INFO", "WARN", "ERROR"]


# Function to show a message box with the light source information


def show_message(light_source):
    # Create a hidden root window
    root = tk.Tk()
    root.withdraw()  # Hide the root window
    # Show the message box
    messagebox.showinfo("提示", "请切换光源到: " + light_source)
    root.destroy()

# 配置日志


def setup_logging(log_dir):
    os.makedirs(log_dir, exist_ok=True)
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(os.path.join(log_dir, "serial.log")),
            logging.StreamHandler(),
        ],
    )

# 创建文件夹


def create_directory(path):
    os.makedirs(path, exist_ok=True)

# 保存json数据到文件


def save_json(data, file_path):
    with open(file_path, 'w') as json_file:
        json.dump(data, json_file, indent=4)


def process_image(img, img_x=6688, img_y=4764, roi_width=250, roi_height=250):
    roi_center_x = int(roi_width / 2)
    roi_center_y = int(roi_height / 2)
    roi_list = []
    for x, y in [(img_x, img_y)]:
        y1, y2 = int(y - roi_center_y), int(y + roi_center_y)
        x1, x2 = int(x - roi_center_x), int(x + roi_center_x)
        roi = img[y1: y2, x1: x2]
        grays = cv2.mean(roi)[0]
        roi_list.append(grays)
    return np.mean(roi_list)


def save_results_to_excel(results, out_path):
    results_df = pd.DataFrame(results)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_excel_path = "monocalibration_results" + "_" + timestamp + ".xlsx"
    os.makedirs(out_path, exist_ok=True)
    result_file = os.path.join(out_path, output_excel_path)

    results_df.to_excel(result_file, index=False)
    logging.info(f"Calibration results saved to {result_file}")


def update_status(level: MsgLevel, message: str, callback: Optional[Callable[[MsgLevel, str], None]] = None):
    '''全局统一状态日志打印/回调'''
    msg = f"[{level}] {message}"
    if callback is not None:
        try:
            callback(level, msg)
        except Exception:
            # 回调出错不中断采集，降级打印到控制台
            print(msg)
    else:
        print(msg)


def mono_calibration_color(
        colorimeter: mlcm.ML_Colorimeter,
        nd_list: List[mlcm.MLFilterEnum],
        gray_range: List[float],
        apturate: str,
        light_source: str,
        luminance: List[float],
        radiance: float,
        eye1_path: str,
        out_path: str,
        image_point: List[int],
        roi_size: List[int],
        exposure_offset: float = 0,
        exposure_times: float = 100,
        gray_offset: float = 0,
        binn_selector: mlcm.BinningSelector = mlcm.BinningSelector.Logic,
        binn_mode: mlcm.BinningMode = mlcm.BinningMode.AVERAGE,
        binn: mlcm.Binning = mlcm.Binning.ONE_BY_ONE,
        status_callback: Optional[Callable[[MsgLevel, str], None]] = None
):
    try:
        update_status(
            "INFO", "mono_calibration colorcamera start", status_callback)
        if len(image_point) < 2 or len(roi_size) < 2:
            raise ValueError(
                "image_point and roi_size must cotain at least 2 elements")
        image_x = int(image_point[0])
        image_y = int(image_point[1])
        roi_width = int(roi_size[0])
        roi_height = int(roi_size[1])
        module_id = 1
        mono = colorimeter.ml_bino_manage.ml_get_module_by_id(module_id)
        # set light source
        ret = mono.ml_set_light_source(light_source)
        if not ret.success:
            raise RuntimeError(
                f"ml_set_light_source error, msg: {ret.message}")
        ret = mono.ml_set_binning_selector(binn_selector)
        if not ret.success:
            raise RuntimeError(
                f"ml_set_binning_selector error, msg: {ret.message}")

        # Set binning mode for camera.
        ret = mono.ml_set_binning_mode(binn_mode)
        if not ret.success:
            raise RuntimeError(
                f"ml_set_binning_mode error, msg: {ret.message}")

        ret = mono.ml_set_binning(binn)
        if not ret.success:
            raise RuntimeError(f"ml_set_binning error, msg: {ret.message}")

        pixel_format = mlcm.MLPixelFormat.MLBayerRG12
        ret = mono.ml_set_pixel_format(pixel_format)
        if not ret.success:
            raise RuntimeError(
                f"ml_set_pixel_format error, msg: {ret.message}")

        exposure = mlcm.pyExposureSetting(
            exposure_mode=mlcm.ExposureMode.Auto, exposure_time=exposure_times
        )
        results = []
        for nd in nd_list:
            # switch nd filter
            ret = mono.ml_move_nd_syn(nd)
            if not ret.success:
                raise RuntimeError(
                    f"ml_move_nd_syn error, msg: {ret.message}")
            for gray in gray_range:
                aeparams = mlcm.pyAEParams(dynamic_range=gray, target_max=gray +
                                           0.05, target_min=gray - 0.05, max_time=190000, rate=1000000)
                ret = mono.ml_update_AE_params(aeparams)
                if not ret.success:
                    raise RuntimeError(
                        f"ml_update_AE_params error at gray={gray}, msg: {ret.message}")
                ret = mono.ml_set_exposure(exposure=exposure)
                if not ret.success:
                    raise RuntimeError(
                        f"ml_set_exposure error, msg: {ret.message}")
                ret = mono.ml_capture_image_syn()
                if not ret.success:
                    raise RuntimeError(
                        f"ml_capture_image_syn error, msg: {ret.message}")
                get_image = mono.ml_get_image()
                if len(get_image.shape) == 2:  # 灰度值
                    raise RuntimeError(
                        f"current image is not 3 channel, channel count: {len(get_image.shape)}")
                # 彩色图像
                elif len(get_image.shape) == 3 and get_image.shape[2] == 3:
                    update_status("INFO", f"当前图像通道数：{get_image.shape[2]}")
                    X, Y, Z = cv2.split(get_image)
                else:
                    raise RuntimeError(f"Unexpected number of channels.")
                # 三个单通道图像
                exposure_time = mono.ml_get_exposure_time() + exposure_offset
                average_gray_X = process_image(
                    X, image_x, image_y, roi_width, roi_height) + gray_offset
                process_channel(
                    exposure_time=exposure_time,
                    average_gray=average_gray_X,
                    luminance=luminance[0],
                    radiance=radiance,
                    gray=gray,
                    nd_enum=nd,
                    results=results,
                    channel_name="X"
                )
                update_status(
                    "INFO", f"{mlcm.MLFilterEnum_to_str(nd)}_X_channel_averageGray:{str(average_gray_X)}_exposureTime:{str(exposure_time)}", status_callback)

                average_gray_Y = process_image(
                    Y, image_x, image_y, roi_width, roi_height) + gray_offset
                process_channel(
                    exposure_time=exposure_time,
                    average_gray=average_gray_Y,
                    luminance=luminance[1],
                    radiance=radiance,
                    gray=gray,
                    nd_enum=nd,
                    results=results,
                    channel_name="Y"
                )
                update_status(
                    "INFO", f"{mlcm.MLFilterEnum_to_str(nd)}_Y_channel_averageGray:{str(average_gray_Y)}_exposureTime:{str(exposure_time)}", status_callback)

                average_gray_Z = process_image(
                    Z, image_x, image_y, roi_width, roi_height) + gray_offset
                process_channel(
                    exposure_time=exposure_time,
                    average_gray=average_gray_Z,
                    luminance=luminance[2],
                    radiance=radiance,
                    gray=gray,
                    nd_enum=nd,
                    results=results,
                    channel_name="Z"
                )
                update_status(
                    f"{mlcm.MLFilterEnum_to_str(nd)}_Z_channel_averageGray:{str(average_gray_Z)}_exposureTime:{str(exposure_time)}")
        time.sleep(1)
        update_status("写入配置中...")

        # 将results中灰度值在80%的luminance_k和radiance_k写入配置文件，b为0
        for item in results:
            if item["Gray Range"] == "80.0%":
                # 文件夹命名格式为Aperture_NDFilter_LightSource
                nd_filter = item["NDFilter"]
                xyz_filter = item["Channel"]
                file_name = "" + apturate + "_" + nd_filter + \
                    "_" + xyz_filter + "_" + light_source
                luminance_k = item["K(L)"]
                radiance_k = item["K(R)"]
                luminance_config_path = os.path.join(eye1_path, "Luminance")
                create_directory(luminance_config_path)
                radiance_config_path = os.path.join(eye1_path, "Radiance")
                create_directory(radiance_config_path)

                luminance_file_path = os.path.join(
                    luminance_config_path, file_name)
                os.makedirs(luminance_file_path, exist_ok=True)
                # 完整的文件路径
                luminance_json_file_path = os.path.join(
                    luminance_file_path, "Luminance.json")
                # 创建要写入的字典
                data = {
                    "Luminance": [[float(luminance_k), 0]]
                }
                save_json(data, luminance_json_file_path)

                radiance_file_path = os.path.join(
                    radiance_config_path, file_name)
                os.makedirs(radiance_file_path, exist_ok=True)
                # 完整的文件路径
                radiance_json_file_path = os.path.join(
                    radiance_file_path, "Radiance.json")
                # 创建要写入的字典
                data1 = {
                    "Radiance": [[float(radiance_k), 0]]
                }
                save_json(data1, radiance_json_file_path)
        time.sleep(1)
        update_status("写入完成，保存数据表")
        save_results_to_excel(results, out_path)
    except Exception as e:
        # 只要发生任何异常，都会先推送ERROR消息给UI
        err_msg = f"{type(e).__name__}: {str(e)}"
        update_status("ERROR", err_msg, status_callback)
        raise


def process_channel(exposure_time, average_gray, luminance, radiance, gray, nd_enum, results, channel_name):
    gray_ET = average_gray / exposure_time if exposure_time > 0 else 0
    luminance_k = luminance / gray_ET if gray_ET > 0 else 0
    radiance_k = radiance / gray_ET if gray_ET > 0 else 0
    results.append({
        "Gray Range": f"{gray * 100}" + "%",
        "NDFilter": mlcm.MLFilterEnum_to_str(nd_enum),
        "Channel": channel_name,
        "AVEGray": average_gray,
        "ExposureTime": exposure_time,
        "G/ET": gray_ET,
        "Luminance": luminance,
        "K(L)": luminance_k,
        "Radiance": radiance,
        "K(R)": radiance_k
    })
