import mlcolorimeter as mlcm
from typing import List, Dict, Optional, Callable, Literal
import cv2
import os
from datetime import datetime

MsgLevel = Literal["INFO", "WARN", "ERROR"]


def datetime_str():
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S.%f")[:-3]


def datetime_str():
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S.%f")[:-3]


def capture_RX_center(
    colorimeter: mlcm.ML_Colorimeter,
    save_path: str,
    nd_list: List[mlcm.MLFilterEnum],
    xyz_list: List[mlcm.MLFilterEnum],
    cyl_list: List,
    axis_list: List,
    roi: mlcm.pyCVRect,
    exposure_map_obj: Dict[mlcm.MLFilterEnum,
                           Dict[mlcm.MLFilterEnum, mlcm.pyExposureSetting]] = {},
    status_callback: Optional[Callable[[
        MsgLevel, str], None]] = None  # 状态回调函数
):
    run_time_tag = datetime_str()  # 测试开始时生成一次时间戳，保证同一次测试多组文件时间戳一致

    def update_status(level: MsgLevel, message: str):  # 更新状态的内部函数
        msg = f"[{level}] {message}"  # 格式化状态消息
        if status_callback is not None:  # 如果有回调函数，则调用回调
            try:
                status_callback(level, msg)  # 尝试调用回调函数
            except Exception:
                # 回调出错不中断采集，降级打印到控制台
                print(msg)  # 如果回调失败，打印到控制台
        else:
            print(msg)
    try:
        update_status(
            "INFO", f"capture RX center for colorcamera start, time: {run_time_tag}")
        mono = colorimeter.ml_bino_manage.ml_get_module_by_id(1)
        pixel_format = mlcm.MLPixelFormat.MLBayerRG12
        ret = mono.ml_set_pixel_format(pixel_format)
        if not ret.success:
            raise RuntimeError(
                f"ml_set_pixel_format error, ret: {ret.message}")

        for nd in nd_list:
            ret = mono.ml_move_nd_syn(nd)
            if not ret.success:
                raise RuntimeError(f"ml_move_nd_syn error, ret: {ret.message}")

            for xyz in xyz_list:
                ret = mono.ml_move_xyz_syn(xyz)
                if not ret.success:
                    raise RuntimeError(
                        f"ml_move_xyz_syn error, ret: {ret.message}")

                out_path = os.path.join(
                    save_path, f"{mlcm.MLFilterEnum_to_str(nd)}_{mlcm.MLFilterEnum_to_str(xyz)}")
                os.makedirs(out_path, exist_ok=True)

                ret = mono.ml_set_exposure(exposure_map_obj[nd][xyz])
                if not ret.success:
                    raise RuntimeError(
                        f"ml_set_exposure error, ret: {ret.message}")

                for cyl in cyl_list:
                    for axis in axis_list:
                        rx = mlcm.pyRXCombination(0, cyl, axis)
                        ret = mono.ml_set_rx_syn(rx)
                        if not ret.success:
                            raise RuntimeError(
                                f"ml_set_rx_syn error, ret: {ret.message}")

                        ret = mono.ml_capture_image_syn()
                        if not ret.success:
                            raise RuntimeError(
                                f"ml_capture_image_syn error, ret: {ret.message}")

                        get_image = mono.ml_get_image()
                        X, Y, Z = cv2.split(get_image)  # type: ignore
                        img_path = os.path.join(
                            out_path, f"{mlcm.pyRXCombination_to_str(rx)}.tif")
                        roi_img = Y[roi.y:roi.y +
                                    roi.height, roi.x:roi.x+roi.width]
                        cv2.imwrite(img_path, roi_img)
                        update_status(
                            "INFO", f"capture image for: {mlcm.pyRXCombination_to_str(rx)}")
                update_status(
                    "INFO", f"capture image for: {mlcm.MLFilterEnum_to_str(xyz)}")
            update_status(
                "INFO", f"capture image for: {mlcm.MLFilterEnum_to_str(nd)}")
        update_status("INFO", "capture RX center finish")
    except Exception as e:
        # 只要发生任何异常，都会先推送ERROR消息给UI
        err_msg = f"{type(e).__name__}: {str(e)}"
        update_status("ERROR", err_msg)
        raise
