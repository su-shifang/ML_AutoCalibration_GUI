import mlcolorimeter as mlcm
from typing import List, Dict, Literal, Optional, Callable
import cv2
import os
import numpy as np
from datetime import datetime
import matplotlib.pyplot as plt
import re
import configparser
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
# ===== 新增：阈值与样式常量 =====
GRAY_WARN_THRESHOLD = 3000
RED_FONT = Font(name="微软雅黑", size=10, color="FF9C0006", bold=True)
RED_FILL = PatternFill(start_color="FFFFC7CE",
                       end_color="FFFFC7CE", fill_type="solid")
NORMAL_FONT = Font(name="微软雅黑", size=10)
MsgLevel = Literal["INFO", "WARN", "ERROR"]


def datetime_str():
    return datetime.now().strftime('%Y-%m-%d_%H-%M-%S.%f')[:-3]


def write_ffc_gray_to_excel(excel_path: str, rows: list):
    """
    ===== 新增函数 =====
    把 FFC 灰度结果写入 Excel，灰度 < 3000 的行标红
    rows: [(image_path, light_source, nd_str, xyz_str, average_gray), ...]
    """
    header = ["FFC Image", "LightSource", "ND", "ColorFilter",
              "CenterROI Gray", "Result"]

    # 文件存在则追加，不存在则新建
    if os.path.exists(excel_path):
        wb = load_workbook(excel_path)
        ws = wb.active
    else:
        wb = Workbook()
        ws = wb.active
        ws.title = "FFCGray"
        ws.append(header)
        # 表头样式
        for cell in ws[1]:
            cell.font = Font(name="微软雅黑", size=10, bold=True)
            cell.alignment = Alignment(horizontal="center", vertical="center")
        # 列宽
        ws.column_dimensions["A"].width = 60
        ws.column_dimensions["B"].width = 12
        ws.column_dimensions["C"].width = 10
        ws.column_dimensions["D"].width = 13
        ws.column_dimensions["E"].width = 15
        ws.column_dimensions["F"].width = 10

    for image_path, light_source, nd_str, xyz_str, average_gray in rows:
        is_warn = average_gray < GRAY_WARN_THRESHOLD
        ws.append([
            image_path,
            light_source,
            nd_str,
            xyz_str,
            round(average_gray, 3) if isinstance(
                average_gray, (int, float)) else average_gray,
            "NG" if is_warn else "OK"
        ])

        row_idx = ws.max_row
        for col_idx in range(1, len(header) + 1):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.alignment = Alignment(
                horizontal="center" if col_idx > 1 else "left",
                vertical="center")
            if is_warn:
                cell.font = RED_FONT
                cell.fill = RED_FILL
            else:
                cell.font = NORMAL_FONT

    wb.save(excel_path)


def parse_folder_rule(folder_rule: str) -> List[str]:
    """
    解析文件夹命名规则

    Args:
        folder_rule: 命名规则字符串，如 "Aperture_NDFilter_ColorFilter_LightSource"
                    或 "Aperture_LightSource" 或 ""（空字符串）

    Returns:
        规则部分列表，如 ["Aperture", "NDFilter", "ColorFilter", "LightSource"]
    """
    if not folder_rule or not folder_rule.strip():
        return []  # 空规则

    # 按_分割并过滤空字符串
    parts = [part.strip() for part in folder_rule.split("_") if part.strip()]

    # 验证规则部分是否有效
    valid_parts = {"Aperture", "NDFilter", "ColorFilter", "LightSource"}
    for part in parts:
        if part not in valid_parts:
            raise RuntimeError(
                f"警告: 规则中包含无效字段 '{part}'，有效字段为: {', '.join(valid_parts)}")
    return parts


def generate_folder_name(folder_rule: str, aperture: str = "",
                         lightsource: str = "", nd: str = "", xyz: str = "") -> str:

    # 解析规则
    rule_parts = parse_folder_rule(folder_rule)

    # 如果没有规则，返回默认名称或空字符串
    if not rule_parts:
        return ""  # 或者返回空字符串，根据你的需求

    # 定义字段映射和默认值
    field_mapping = {
        "Aperture": aperture,
        "NDFilter": nd,
        "ColorFilter": xyz,  # ColorFilter对应XYZFilter字段
        "LightSource": lightsource
    }

    # 定义字段值的特殊处理函数
    def process_field_value(rule_part: str, value: str) -> str:
        """处理字段值"""
        if not value or str(value).strip() == "":
            return ""

        value = str(value).strip()

        return value

    # 生成文件夹名各部分
    folder_parts = []

    for rule_part in rule_parts:
        if rule_part in field_mapping:
            # 获取对应的字段值
            value = field_mapping[rule_part]
            if value == "":
                continue
            # 处理字段值
            processed_value = process_field_value(rule_part, value)
            folder_parts.append(processed_value)
        else:
            # 如果规则部分不在映射中，直接使用（虽然应该不会发生）
            folder_parts.append(rule_part)

    # 用下划线连接所有部分
    folder_name = "_".join(folder_parts)

    # 清理文件名中的非法字符
    folder_name = re.sub(r'[<>:"/\\|?*]', '_', folder_name)

    # 如果最终名称为空，返回默认值
    if not folder_name or folder_name == "_":
        return ""

    return folder_name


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


def calculate_ffc_center_gray(
        eye1_path: str,
        save_path: str,
        aperture_list: List[str],
        light_source_list: List[str],
        nd_list: List[mlcm.MLFilterEnum],
        xyz_list: List[mlcm.MLFilterEnum],
        roi: mlcm.pyCVRect,
        status_callback:  Optional[Callable[[MsgLevel, str], None]] = None
):
    update_status("INFO", "calculate_ffc_center_gray start...",
                  status_callback)
    excel_rows = []
    try:
        ffc_path = os.path.join(eye1_path, "FFC")
        if not os.path.exists(ffc_path):
            raise RuntimeError(f"FFC path not exist: {ffc_path}")
        ini_path = os.path.join(eye1_path, "config.ini")
        if not os.path.exists(ini_path):
            raise RuntimeError(f"ini path not exist: {ini_path}")
        config = configparser.ConfigParser()
        config.read(ini_path, encoding="utf-8")
        ffc_folder_rule = ""
        if "FFC" in config:
            ffc_folder_rule = config['FFC'].get('Folder_Rule', '').strip()
        else:
            raise RuntimeError(f"ini file not contain FFC section: {ini_path}")
        for aperture in aperture_list:
            for light_source in light_source_list:
                for nd in nd_list:
                    nd_str = mlcm.MLFilterEnum_to_str(nd)
                    for xyz in xyz_list:
                        xyz_str = mlcm.MLFilterEnum_to_str(xyz)
                        ffc_file_name = generate_folder_name(
                            ffc_folder_rule, aperture, light_source, nd_str, xyz_str)
                        current_ffc_path = os.path.join(
                            ffc_path, ffc_file_name)
                        if not os.path.exists(current_ffc_path):
                            raise RuntimeError(
                                f"FFC file not exist: {current_ffc_path}")
                        current_ffc_image = os.path.join(
                            current_ffc_path, "ffc.tif")
                        if not os.path.exists(current_ffc_image):
                            raise RuntimeError(
                                f"FFC image not exist: {current_ffc_image}")
                        ffc_img = cv2.imread(current_ffc_image, -1)
                        if ffc_img is None:
                            raise RuntimeError(
                                f"Failed to read FFC image: {current_ffc_image}")
                        average_gray = process_image(
                            ffc_img, roi.x, roi.y, roi.width, roi.height)
                        update_status(
                            "INFO", f"{current_ffc_image} | FFC gray: {average_gray}", status_callback)
                        excel_rows.append(
                            (current_ffc_image, light_source, nd_str, xyz_str, average_gray))
        update_status(
            "INFO", f"calculate_ffc_center_gray finish", status_callback)
    except Exception as e:
        # 只要发生任何异常，都会先推送ERROR消息给UI
        err_msg = f"{type(e).__name__}: {str(e)}"
        update_status("ERROR", err_msg, status_callback)
        raise

    finally:
        # 无论成功失败，已收集到的结果都保存
        if excel_rows:
            try:
                file_name = f"{aperture}_{light_source}_ffc_gray_{datetime_str()}.xlsx"
                excel_path = os.path.join(save_path, file_name)
                write_ffc_gray_to_excel(excel_path, excel_rows)
                update_status(
                    "INFO",
                    f"FFC gray result saved to excel: {excel_path}",
                    status_callback)
            except Exception as we:
                update_status(
                    "ERROR",
                    f"write excel failed: {type(we).__name__}: {str(we)}",
                    status_callback)


if __name__ == '__main__':
    eye1_path = r"E:\config\EYE1"
    # ffc中心灰度计算结果表保存路径
    result_path = r"E:\testout\ffc_gray"
    os.makedirs(result_path, exist_ok=True)
    light_source_list = ["R", "G", "B", "W"]
    nd_list = [mlcm.MLFilterEnum.ND0, mlcm.MLFilterEnum.ND1,
               mlcm.MLFilterEnum.ND2, mlcm.MLFilterEnum.ND3, mlcm.MLFilterEnum.ND4]
    xyz_list = [mlcm.MLFilterEnum.X, mlcm.MLFilterEnum.Y,
                mlcm.MLFilterEnum.Z, mlcm.MLFilterEnum.Clear]
    aperture_list = ["2.65mm"]

    roi = mlcm.pyCVRect(6688, 4764, 400, 400)
    calculate_ffc_center_gray(
        eye1_path, result_path, aperture_list, light_source_list, nd_list, xyz_list, roi)
    print("[INFO] calculate_ffc_center_gray finish")
