import mlcolorimeter as mlcm
from typing import List, Dict, Callable, Optional, Literal
import os
import cv2
import numpy as np
from datetime import datetime
import matplotlib.pyplot as plt
import matplotlib
from openpyxl import Workbook, load_workbook
matplotlib.use('Agg')

MsgLevel = Literal["INFO", "WARN", "ERROR"]

__all__ = ["cal_synthetic_mean_images2",
           "capture_ffc_images2", "cal_uniformity2"]  # type: ignore


def datetime_str():
    return datetime.now().strftime('%Y-%m-%d_%H-%M-%S.%f')[:-3]


def datetime_str2():
    return datetime.now().strftime('%Y-%m-%d_%H-%M-%S')


def measurement2(
    colorimeter: mlcm.ML_Colorimeter,
    half_size: int,
    vrange: List,
    nd: mlcm.MLFilterEnum,
    xyz_list: List[mlcm.MLFilterEnum],
    RX_str: str,
    binn: mlcm.Binning,
    exposure: mlcm.pyExposureSetting,
    module_id: int,
    cali_config: mlcm.pyCalibrationConfig,
    save_config: mlcm.pySaveDataConfig,
    roi_dict: Dict[mlcm.Binning, List[mlcm.pyCVRect]],
    ffc_ws,
    fourcolor_ws,
    ffc_wb,
    fourcolor_wb,
    ffc_xlsx,
    fourcolor_xlsx,
    uniformity_path: str,
    status_callback:  Optional[Callable[[MsgLevel, str], None]] = None
):
    try:
        ml_mono = colorimeter.ml_bino_manage.ml_get_module_by_id(module_id)
        # capture data
        capture_data_dict = dict()
        ret = ml_mono.ml_set_exposure(exposure)
        if not ret.success:
            raise RuntimeError(f"ml_set_exposure error, msg: {ret.message}")

        ret = ml_mono.ml_capture_image_syn()
        if not ret.success:
            raise RuntimeError(
                f"ml_capture_image_syn error, msg: {ret.message}")

        capture_data_dict = ml_mono.ml_get_colorcamera_CaptureData()
        # set capture data for measurement
        ret = colorimeter.ml_set_CaptureData(module_id, capture_data_dict)
        if not ret.success:
            raise RuntimeError(f"ml_set_CaptureData error, msg: {ret.message}")

        # load calibration data by calbration config
        ret = colorimeter.ml_load_calibration_data(cali_config)
        if not ret.success:
            raise RuntimeError(
                f"ml_load_calibration_data error, msg: {ret.message}")

        # execute calibration process for capture data by calibration config
        ret = colorimeter.ml_image_process(cali_config)
        if not ret.success:
            raise RuntimeError(f"ml_image_process error, msg: {ret.message}")

        # get calibration data after calibration process
        processed_data = colorimeter.ml_get_processed_data(module_id)

        # save calibration data
        ret = colorimeter.ml_save_processed_data(
            module_id, processed_data, save_config)
        if not ret.success:
            raise RuntimeError(
                f"ml_save_processed_data error, msg: {ret.message}")

        roi_list = roi_dict[binn]

        for xyz in xyz_list:
            img = processed_data[mlcm.CalibrationEnum.FFC][xyz].image
            line = []
            color_filter = mlcm.MLFilterEnum_to_str(xyz)
            nd_filter = mlcm.MLFilterEnum_to_str(nd)
            line.append(RX_str)
            line.append(color_filter)
            line.append(nd_filter)
            line.append(ml_mono.ml_get_light_source())

            gray_list = []
            for rect in roi_list:
                roi_img = img[rect.y: rect.y+rect.height,
                              rect.x: rect.x+rect.width]
                gray = cv2.mean(roi_img)[0]
                gray_list.append(gray)
                line.append(gray)
            line.append(np.mean(gray_list))
            line.append(np.std(gray_list, ddof=1))
            line.append(min(gray_list))
            line.append(max(gray_list))
            line.append(min(gray_list) / max(gray_list))

            uniformity = 1 - 0.5 * \
                (max(gray_list) - min(gray_list)) / np.mean(gray_list)
            line.append(uniformity)

            ffc_ws.append(line)
            line = []
            gray_list = []

            row, col = img.shape[0], img.shape[1]
            center_row, center_col = int(row / 2), int(col / 2)
            half_size = half_size / mlcm.Binning_to_Int(binn)  # type: ignore

            fig = plt.figure(figsize=(16, 4))
            plt.subplot(1, 2, 1)
            plt.imshow(img, cmap="jet", vmin=vrange[0], vmax=vrange[1])
            plt.xlabel("Col(pixel)")
            plt.ylabel("Row(pixel)")
            plt.colorbar(label="(FFC)")
            plt.title("FFC_" + mlcm.Binning_to_str(binn) +
                      "_" + mlcm.MLFilterEnum_to_str(xyz))
            plt.subplot(1, 2, 2)
            plt.plot(
                img[center_row, int(center_col - half_size): int(center_col + half_size)]
            )
            plt.plot(
                img[int(center_row - half_size): int(center_row + half_size), center_col]
            )
            plt.grid(which="both")
            plt.xlabel("Position(pixel)")
            plt.ylabel("gray value")
            plt.ylim(vrange)
            plt.legend(["Along-Col", "Along-Row"])
            # 显示图形
            # plt.show(block=True)
            # 保存图形
            plt.savefig(
                uniformity_path + "\\FFC_ " +
                mlcm.Binning_to_str(binn) + "_" +
                mlcm.MLFilterEnum_to_str(xyz) + ".png",
                bbox_inches="tight",
            )
            plt.close(fig)

        ffc_wb.save(ffc_xlsx)

        fourcolor_img_list = []
        fourcolor_img_name_list = ["Luminance", "Cx", "Cy"]
        luminance_img = processed_data[mlcm.CalibrationEnum.FinalResult][mlcm.MLFilterEnum.Y].image
        fourcolor_img_list.append(luminance_img)

        for xyz in [mlcm.MLFilterEnum.X, mlcm.MLFilterEnum.Y]:
            img = processed_data[mlcm.CalibrationEnum.Chrom][xyz].image
            fourcolor_img_list.append(img)

        for i in range(len(fourcolor_img_list)):
            line = []
            color_filter = mlcm.MLFilterEnum_to_str(xyz)
            nd_filter = mlcm.MLFilterEnum_to_str(nd)
            line.append(RX_str)
            line.append(fourcolor_img_name_list[i])
            line.append(nd_filter)
            line.append(ml_mono.ml_get_light_source())

            gray_list = []
            for rect in roi_list:
                roi_img = fourcolor_img_list[i][rect.y: rect.y +
                                                rect.height, rect.x: rect.x+rect.width]
                gray = cv2.mean(roi_img)[0]
                gray_list.append(gray)
                line.append(gray)

            line.append(np.mean(gray_list))
            line.append(np.std(gray_list, ddof=1))
            line.append(min(gray_list))
            line.append(max(gray_list))
            line.append(min(gray_list) / max(gray_list))
            fourcolor_ws.append(line)
            line = []

        fourcolor_wb.save(fourcolor_xlsx)
    except Exception as e:
        # 只要发生任何异常，都会先推送ERROR消息给UI
        err_msg = f"{type(e).__name__}: {str(e)}"
        update_status("ERROR", err_msg, status_callback)
        raise


def cal_synthetic_mean_images2(
    colorimeter: mlcm.ML_Colorimeter,
    nd_list: List[mlcm.MLFilterEnum],
    xyz_list: List[mlcm.MLFilterEnum],
    save_path: str,
    status_callback:  Optional[Callable[[MsgLevel, str], None]] = None
):
    update_status("INFO", "cal_synthetic_mean_images colorcamera start...",
                  status_callback)
    try:
        module_id = 1
        mono = colorimeter.ml_bino_manage.ml_get_module_by_id(module_id)
        for nd in nd_list:
            for xyz in xyz_list:
                colorimeter.ml_cal_synthetic_mean_images(
                    module_id=module_id,
                    save_path=save_path,
                    aperture=mono.ml_get_aperture(),
                    nd=nd,
                    xyz=xyz,
                    sphere_list=[0],
                    light_source=mono.ml_get_light_source()
                )
                update_status(
                    "INFO", f"calculate mean images for: {mlcm.MLFilterEnum_to_str(xyz)}", status_callback)
            update_status(
                "INFO", f"calculate mean images for ND: {mlcm.MLFilterEnum_to_str(nd)}", status_callback)
        update_status(
            "INFO", "calculate ffc synthetic mean finish", status_callback)
    except Exception as e:
        # 只要发生任何异常，都会先推送ERROR消息给UI
        err_msg = f"{type(e).__name__}: {str(e)}"
        update_status("ERROR", err_msg, status_callback)
        raise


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

# ffc


def build_rx_combinations(sph_list: List[float], cyl_list: List[float], axis_list: List[int]) -> List[mlcm.pyRXCombination]:
    '''扁平化生成所有RX组合，消除三层嵌套循环'''
    rx_list: List[mlcm.pyRXCombination] = []
    seen: set[tuple[float, float, int]] = set()
    for sph in sph_list:
        key = (sph, 0.0, 0)
        if key not in seen:
            seen.add(key)
            rx_list.append(mlcm.pyRXCombination(sph=sph, cyl=0, axis=0))
    for cyl in cyl_list:
        for axis in axis_list:
            key = (0.0, round(cyl, 2), axis)
            if key not in seen:
                seen.add(key)
                rx_list.append(mlcm.pyRXCombination(sph=0, cyl=cyl, axis=axis))
    return rx_list

# uniformity


def build_uniformity_rx_combinations(
    sph_list: List[float],
    cyl_list: List[float],
    axis_list: List[int]
) -> List[mlcm.pyRXCombination]:
    """均匀性测量：生成全部球镜、柱镜、轴位组合（含球柱联合）"""
    rx_list: List[mlcm.pyRXCombination] = []
    seen = set()
    for sph in sph_list:
        for cyl in cyl_list:
            for axis in axis_list:
                key = (round(sph, 2), round(cyl, 2), axis)
                if key not in seen:
                    seen.add(key)
                    rx_list.append(mlcm.pyRXCombination(
                        sph=sph, cyl=cyl, axis=axis))
    return rx_list


def capture_ffc_images2(
    colorimeter: mlcm.ML_Colorimeter,
    nd_list: List[mlcm.MLFilterEnum],
    binn: mlcm.Binning,
    exposure_map: Dict[mlcm.MLFilterEnum, mlcm.pyExposureSetting],
    capture_times: int,
    save_path: str,
    use_RX: bool = False,
    sph_list: Optional[List[float]] = None,
    cyl_list: Optional[List[float]] = None,
    axis_list: Optional[List[int]] = None,
    status_callback:  Optional[Callable[[MsgLevel, str], None]] = None
):
    update_status(
        "INFO", "capture_ffc_images colorcamera start...", status_callback)
    try:
        module_id = 1
        mono = colorimeter.ml_bino_manage.ml_get_module_by_id(module_id)

        sph_list = sph_list or []
        cyl_list = cyl_list or []
        axis_list = axis_list or []

        # 生成RX组合
        rx_list: List[mlcm.pyRXCombination] = []
        if use_RX and sph_list and cyl_list and axis_list:
            rx_list = build_rx_combinations(sph_list, cyl_list, axis_list)
        else:
            rx_list = [mlcm.pyRXCombination(0, 0, 0)]
        for nd in nd_list:
            ret = mono.ml_move_nd_syn(nd)
            if not ret.success:
                raise RuntimeError(f"ml_move_nd_syn error, msg: {ret.message}")

            ret = mono.ml_set_binning(binn)
            if not ret.success:
                raise RuntimeError(f"ml_set_binning error, msg: {ret.message}")

            for rx in rx_list:
                rx_str = mlcm.pyRXCombination_to_str(rx)
                ret = colorimeter.ml_capture_ffc_colorcamera2(
                    module_id=module_id,
                    save_path=save_path,
                    nd=nd,
                    rx=rx,
                    avg_count=capture_times,
                    exposure_map=exposure_map[nd]  # type: ignore
                )
                if not ret.success:
                    raise RuntimeError(
                        f"ml_capture_ffc_colorcamera error, msg: {ret.message}")
                update_status(
                    "INFO", f"capture image for {rx_str}", status_callback)

        update_status(
            "INFO", "capture color camera ffc images finish", status_callback)
    except Exception as e:
        # 只要发生任何异常，都会先推送ERROR消息给UI
        err_msg = f"{type(e).__name__}: {str(e)}"
        update_status("ERROR", err_msg, status_callback)
        raise


def cal_uniformity2(
    colorimeter: mlcm.ML_Colorimeter,
    half_size: int,
    vrange: List[float],
    nd_list: List[mlcm.MLFilterEnum],
    xyz_list: List[mlcm.MLFilterEnum],
    uniformity_path: str,
    binn_list: List[mlcm.Binning],
    exposure: mlcm.pyExposureSetting,
    roi_dict: Dict[mlcm.Binning, List[mlcm.pyCVRect]],
    use_RX: bool = False,
    rx_dict: Optional[Dict[mlcm.MLFilterEnum, List]] = None,
    status_callback:  Optional[Callable[[MsgLevel, str], None]] = None
):
    update_status("INFO", "cal_uniformity start...", status_callback)
    try:
        module_id = 1
        mono = colorimeter.ml_bino_manage.ml_get_module_by_id(module_id)

        cali_path = mono.ml_get_config_path()

        for nd in nd_list:
            ffc_xlsx = os.path.join(
                uniformity_path, f"ffc_uniformity-{datetime_str2()}-{mlcm.MLFilterEnum_to_str(nd)}_{mono.ml_get_aperture()}.xlsx")
            fourcolor_xlsx = os.path.join(
                uniformity_path, f"fourcolor_uniformity-{datetime_str2()}-{mlcm.MLFilterEnum_to_str(nd)}_{mono.ml_get_aperture()}.xlsx")

            ret = mono.ml_move_nd_syn(nd)
            if not ret.success:
                raise RuntimeError(f"ml_move_nd_syn error, msg: {ret.message}")

            # 获取当前ND对于的RX参数
            sph_list, cyl_list, axis_list = [], [], []
            if use_RX and nd in rx_dict:
                sph_list, cyl_list, axis_list = rx_dict[nd]

            for binn in binn_list:
                ret = mono.ml_set_binning(binn)
                if not ret.success:
                    raise RuntimeError(
                        f"ml_set_binning error, msg: {ret.message}")

                ffc_wb = Workbook()
                ffc_wb.save(ffc_xlsx)
                ffc_wb = load_workbook(ffc_xlsx)
                ffc_wb.remove(ffc_wb["Sheet"])
                title = str(pow(2, int(binn))) + "X" + str(pow(2, int(binn)))
                ffc_ws = ffc_wb.create_sheet(title=title)
                ffc_title = ["RX", "ColorFilter", "NDFilter", "Light Source", "ROI1", "ROI2", "ROI3",
                             "ROI4", "ROI5", "ROI6", "ROI7", "ROI8", "ROI9", "Mean", "Std", "Min", "Max", "Min/Max", "Uniformity"]
                ffc_ws.append(ffc_title)

                fourcolor_wb = Workbook()
                fourcolor_wb.save(fourcolor_xlsx)
                fourcolor_wb = load_workbook(fourcolor_xlsx)
                fourcolor_wb.remove(fourcolor_wb["Sheet"])
                title = str(pow(2, int(binn))) + "X" + str(pow(2, int(binn)))
                fourcolor_ws = fourcolor_wb.create_sheet(title=title)
                fourcolor_title = ["RX", "CxCyLuminance", "NDFilter", "Light Source", "ROI1", "ROI2", "ROI3",
                                   "ROI4", "ROI5", "ROI6", "ROI7", "ROI8", "ROI9", "Mean", "Std", "Min", "Max", "Min/Max", "Uniformity"]
                fourcolor_ws.append(fourcolor_title)

                rx_list: List[mlcm.pyRXCombination]
                if not use_RX:
                    rx_list = [mlcm.pyRXCombination(0, 0, 0)]
                else:
                    rx_list = build_uniformity_rx_combinations(
                        sph_list, cyl_list, axis_list)

                for rx in rx_list:
                    ret = mono.ml_set_rx_syn(rx)
                    if not ret.success:
                        raise RuntimeError(
                            f"ml_set_rx_syn error, msg: {ret.message}")
                    RX_str = mlcm.pyRXCombination_to_str(rx)
                    update_status(
                        "INFO", f"Start measurement for rx: {RX_str}", status_callback)
                    # calibration config for measurement
                    cali_config = mlcm.pyCalibrationConfig(
                        input_path=cali_path,
                        aperture_list=[mono.ml_get_aperture()],
                        nd_filter_list=[nd],
                        color_filter_list=xyz_list,
                        rx=rx,
                        light_source_list=[mono.ml_get_light_source()],
                        dark_flag=True,
                        ffc_flag=True,
                        color_shift_flag=True,
                        distortion_flag=True,
                        exposure_flag=True,
                        four_color_flag=True,
                    )
                    # save config
                    save_config = mlcm.pySaveDataConfig(
                        save_path=uniformity_path + f"\\res",
                        save_raw=False,
                        save_result=True,
                        save_calibration=False
                    )

                    measurement2(
                        colorimeter=colorimeter,
                        half_size=half_size,
                        vrange=vrange,
                        nd=nd,
                        xyz_list=xyz_list,
                        RX_str=RX_str,
                        binn=binn,
                        exposure=exposure,
                        module_id=module_id,
                        cali_config=cali_config,
                        save_config=save_config,
                        roi_dict=roi_dict,
                        ffc_ws=ffc_ws,
                        fourcolor_ws=fourcolor_ws,
                        ffc_wb=ffc_wb,
                        fourcolor_wb=fourcolor_wb,
                        ffc_xlsx=ffc_xlsx,
                        fourcolor_xlsx=fourcolor_xlsx
                    )  # type: ignore
        update_status(
            "INFO", "cal_uniformity colorcamera finished", status_callback)
    except Exception as e:
        # 只要发生任何异常，都会先推送ERROR消息给UI
        err_msg = f"{type(e).__name__}: {str(e)}"
        update_status("ERROR", err_msg, status_callback)
        raise
