import sys
import os
import json
from typing import Dict, Literal, Optional
from datetime import datetime
import mlcolorimeter as mlcm

MsgLevel = Literal["INFO", "WARN", "ERROR"]

BINN_SERIAL = {
    "1": mlcm.Binning.ONE_BY_ONE,
    "2": mlcm.Binning.TWO_BY_TWO,
    "4": mlcm.Binning.FOUR_BY_FOUR,
    "8": mlcm.Binning.EIGHT_BY_EIGHT,
    "16": mlcm.Binning.SIXTEEN_BY_SIXTEEN
}

LIGHT_ID_MAP = {
    "R": 1,
    "G": 2,
    "B": 3,
    "W": 4
}
BINNING_SELECTOR = ['Logic', 'Sensor']
BINNING_MODE = ['AVERAGE', 'SUM']
PIXEL_FORMAT = ['MLMono8', 'MLMono10', 'MLMono12', 'MLMono16',
                'MLRGB24', 'MLBayer', 'MLBayerGB8', 'MLBayerGB12']
EXPOSURE_MODE = ['Auto', 'Fixed']
BINNING = ['ONE_BY_ONE', 'TWO_BY_TWO', 'FOUR_BY_FOUR']
ND_LIST = ['ND0', 'ND1', 'ND2', 'ND3', 'ND4', 'ND5']


def get_exe_dir() -> str:
    if hasattr(sys, '_MEIPASS'):
        exe_path = sys.executable
    else:
        exe_path = __file__
    return os.path.dirname(os.path.abspath(exe_path))


class UiConfigHelper:
    def __init__(self, cfg_name: str):
        self.json_path = os.path.join(get_exe_dir(), "config")
        self.log_path = os.path.join(
            get_exe_dir(), "log", datetime.now().strftime("%Y-%m-%d"))
        os.makedirs(self.json_path, exist_ok=True)
        os.makedirs(self.log_path, exist_ok=True)
        self.cfg_path = os.path.join(self.json_path, cfg_name)

    @property
    def config_root(self) -> str:
        return self.json_path

    @property
    def log_root(self) -> str:
        return self.log_path

    def save_params(self, param_dict: Dict):
        try:
            with open(self.cfg_path, "w", encoding="utf-8") as f:
                json.dump(param_dict, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"保存参数失败: {e}")

    def load_params(self, default_dict: Dict) -> Dict:
        if not os.path.exists(self.cfg_path):
            return default_dict.copy()
        try:
            with open(self.cfg_path, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            out = default_dict.copy()
            out.update(loaded)
            return out
        except Exception as e:
            print(f"加载参数异常，使用默认: {e}")
            return default_dict.copy()

    def build_exposure_map(self, raw_map):
        """序列化dict -> {MLFilterEnum: {MLFilterEnum: pyExposureSetting}}"""
        exp_map = {}
        for nd_name, xyz_dict in raw_map.items():
            nd_enum = mlcm.str_to_MLFilterEnum(nd_name)
            exp_map[nd_enum] = {}
            for xyz_name, setting_data in xyz_dict.items():
                xyz_enum = mlcm.str_to_MLFilterEnum(xyz_name)
                emode = mlcm.ExposureMode.Fixed if setting_data[
                    "exposure_mode"] == "Fixed" else mlcm.ExposureMode.Auto
                exp_map[nd_enum][xyz_enum] = mlcm.pyExposureSetting(
                    exposure_mode=emode,
                    exposure_time=setting_data["exposure_time"]
                )
        return exp_map

    def serialize_pyCVRect(self, rect: mlcm.pyCVRect):
        return {
            'x': rect.x,
            'y': rect.y,
            'width': rect.width,
            'height': rect.height
        }
