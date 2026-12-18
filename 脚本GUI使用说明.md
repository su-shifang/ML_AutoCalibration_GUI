[TOC]

# 脚本GUI使用说明

## 1 概述

本软件为模组测试脚本的图形化界面（GUI）版本，集成单色定标、FFC 采集与均匀性计算、四色定标、暗场采集、自动过焦等多项测量功能，适配单色及彩色相机。全部参数均可在可视化界面中配置，无需手动执行底层脚本。

该 GUI 程序发布为压缩包形式，包命名规则为 `ML_AutoCalibration_GUI_2.1.4_cp312`：其中版本号为 2.1.4，目标运行 Python 环境版本为 3.12。解压后，`_internal` 目录存放程序依赖的运行库；主程序 exe 命名格式为「项目名__版本号.exe」，直接双击即可启动。

<img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261217135130785.png" alt="image-20261217135130785" style="zoom: 50%;" />

双击启动：

<img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261217135333503.png" alt="image-20261217135333503" style="zoom: 25%;" />

### 1.1 模组连接

1. 点击顶部 `Settings` → 【浏览】，选中待测模组的 `EYE1` 本级文件夹；
2. 确认目录后弹窗自动关闭，`Connect` 按钮激活；
3. 点击 `Connect`，弹窗反馈连接成功 / 失败；
4. 切换模组：先点 `Disconnect` 断连 → 重新选择 `EYE1` 目录 → 再次 `Connect`。

<div align="center">
<img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261217140249444.png" alt="image-20261217140249444" style="zoom: 30%;" />
<br />
图1-1 选择EYE1文件夹
</div>


### 1.2 功能总览

主界面：当前分为三个模块，单色相机测量脚本界面、彩色相机测量脚本界面、工具脚本界面。
<div align="center">
<img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261217143816183.png" alt="image-20261217143816183" style="zoom: 30%;" />
<br />
图1-2 单色相机
</div>
<div align="center">
<img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261217144009350.png" alt="image-20261217144009350" style="zoom:30%;" />
<br />
图1-3 彩色相机
</div>
<div align="center">
<img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261218151152698.png" alt="image-20261218151152698" style="zoom:30%;" />
<br />
图1-4 工具脚本
</div>

## 2 脚本说明与使用

### 2.1 单色相机脚本

#### 2.1.1 capture_dark_heatmap

此界面用于拍暗场热力图

<img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261217144821424.png" alt="image-20261217144821424" style="zoom: 40%;" />

1. 相机设置

   - `binning_selector`、`binning_mode`、`pixel_format`：下拉选择，**一般直接使用默认值即可，无需修改**
   - `binning`：输入数字 0～4
     - 0 → ONE_BY_ONE
     - 1 → TWO_BY_TWO
     - 2 → FOUR_BY_FOUR
     - 3 → EIGHT_BY_EIGHT
     - 4 → SIXTEEN_BY_SIXTEEN

2. 拍图参数设置

   - **多帧平均次数：**采集图像的平均帧数。
   - **曝光时间列表：**至少填写一个值，单位 ms；多个值用空格隔开。例：`10 20 30`。
   - **binning列表：**至少填写一个 0～4 的整数；多个值用空格隔开。例：`0 1 2`
   - **nd列表：**至少填写一个 4～8 的整数；多个值用空格隔开。例：`4 5 6`
   - **xyz列表：**至少填写 `1、2、3、10 12` 其中一个；多个值用空格隔开。例：`1 2 3 10`
   - **保存路径：**点【浏览】选存放文件夹，选定后点右下角【选择文件夹】确认。

3. 运行与状态查看

   全部参数配置完成后，点击【开始拍图】启动测试。 

   运行日志实时展示：🟢 绿色：步骤正常运行  🔴红色：步骤异常报错

#### 2.1.2 captureffc_uniformity_plot

此界面用于FFC拍图、FFC均匀性计算以及FourColor均匀性计算

<img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261217150654417.png" alt="image-20261217150654417" style="zoom:40%;" />

1. 参数配置说明

   - **多帧平均次数：**采集图像的平均帧数。

   - **平场图像采集binning：**输入0-4范围内的整数。

   - **计算FFC、FourColor均匀性binning列表：**至少填写一个 0～4 的整数；多个值用空格隔开。例：`0 1 2`

   - **nd列表：**至少填写一个 4～8 的整数；多个值用空格隔开。例：`4 5 6`

   - **xyz列表：**至少填写 `1、2、3、10 12` 其中一个；多个值用空格隔开。例：`1 2 3 10`

   - **保存路径：**点【浏览】选存放文件夹，选定后点右下角【选择文件夹】确认。

   - **启用RX：**待测模组带有 RX 模块时勾选。勾选后展开 sph、cyl、axis 列表，按模组要求填写。

     <img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261217151235540.png" alt="image-20261217151235540" style="zoom:40%;" />

   - **功能选项：**【启用FFC拍图】、【计算FFC九点均匀性】、【计算FFC分位均匀性】、【计算FourColor均匀性】为独立流程，按需勾选，流程说明见下文。

   - **光源：**勾选本次测试对应的光源。

   - **像素个数和坐标轴范围：**填写绘图（Plot）所需像素数量、坐标轴显示范围。

2. 流程说明

   - **FFC拍图流程**

     勾选【启用FFC拍图】

     <img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261217151814581.png" alt="image-20261217151814581" style="zoom:33%;" />

     1. 点击【曝光时间配置】，配置曝光时间，具体使用参考3.1。
     2. 全部参数确认无误，点击【开始拍图及计算 FFC，FourColor 均匀性】启动流程。

   - **计算FFC synthetic图像**

     ✅ 前提：待测模组带有 RX 模块。

     - 如果已经采集好 FFC 图片：可单独勾选此项，直接计算 Mean 图。
     - 如果还没有采集 FFC 图片：**需要和【启用 FFC 拍图】一起勾选**，程序会先采集 FFC 图，再自动计算 Mean 图。

   - **计算FFC九点均匀性、计算FFC分位均匀性、计算FourColor均匀性**

     三项可单独勾选，也可任意组合勾选。

     **FFC 九点均匀性、FourColor 均匀性**：均为九点均匀性计算，配套参数一致；勾选二者中任意一项，弹出相同配置窗口。

     **弹窗配置说明**

     - 未勾选【启用 RX】：仅需配置 ROI 列表。
     - ROI 列表需要配合「FFC、FourColor 均匀性计算 binning 列表」进行设置

     <img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261217154105742.png" alt="image-20261217154105742" style="zoom:40%;" />

     <img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261217154226332.png" alt="image-20261217154226332" style="zoom: 40%;" />

     1. ROI列表配置，参考3.2
     2. RX列表配置，参考3.3

   - **FFC 分位均匀性**：基于校正后的 afterFFC 图像，提取像素的 P5、P50、P95 数值。

     勾选【FFC 分位均匀性】后，可选择启用 ROI 限制：

     不勾选：对整张图像计算分位均匀性

     <img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261217184250312.png" alt="image-20261217184250312" style="zoom:40%;" />

     勾选：仅在圆形 ROI 范围内计算

     圆形 ROI 参数：圆心 X 坐标、圆心 Y 坐标、半径

     <img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261217184414184.png" alt="image-20261217184414184" style="zoom:40%;" />

#### 2.1.3 monocalibration

单色定标界面

<img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261217184749060.png" alt="image-20261217184749060" style="zoom: 40%;" />

1. 参数配置说明

   **相机参数设置**

   - `binning_selector`、`binning_mode`、`pixel_format`：下拉选择，**一般直接使用默认值即可，无需修改**
   - `binning`：输入数字 0～4
     - 0 → ONE_BY_ONE
     - 1 → TWO_BY_TWO
     - 2 → FOUR_BY_FOUR
     - 3 → EIGHT_BY_EIGHT
     - 4 → SIXTEEN_BY_SIXTEEN

   **AE参数设置**

   - **启用**：勾选则使用界面填写的自动曝光参数；不勾选则使用默认参数
   - **自动曝光时间(ms)：**自动曝光的初始时间
   - **max_time(ms)：**曝光时间上限
   - **rate：**自动曝光帧率
   - **use_roi：**勾选后，自动曝光仅使用配置文件内 ROI 区域进行计算
   - **pixel_count：**自动曝光收敛判定所需读取的像素数量

   **定标参数设置**

   - **光阑(3mm)：**待测模组的光阑规格
   - **无nd滤光片：**模组不含 ND 滤光片时勾选
   - **nd列表：**至少填写一个 4～8 的整数；多个值用空格隔开。例：`4 5 6`
   - **无xyz滤光片：**模组不含 XYZ 滤光片时勾选
   - **xyz列表：**至少填写 `1、2、3、10 12` 其中一个；多个值用空格隔开。例：`1 2 3 10`
   - **输入对应xyz下的亮度：**有多少个 xyz 就填写多少个亮度值，顺序一一对应；无 XYZ 滤光片时只填 1 个值
   - **Radiance：**色度值，填写单个数值
   - **灰度值：**测试灰度比例，多个值用空格隔开
   - **图像中心坐标：**相机成像中心坐标，也是灰度计算 ROI 的中心
   - **ROI宽高：**灰度计算区域的宽度、高度
   - **FFC校正：**勾选后，单色定标灰度计算使用经过 FFC 校正后的图像
   - **RX：**勾选 FFC 校正后才可启用；模组带有 RX 模块时勾选，填写 sph、cyl、axis 列表
   - **保存路径：**点【浏览】选存放文件夹，选定后点右下角【选择文件夹】确认。

2. 流程说明

   完成参数设置后，点击【单色定标】开始流程。

#### 2.1.4 calculate_sph_cyl_coef

计算球面柱面系数

<img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261218091355727.png" alt="image-20261218091355727" style="zoom:40%;" />

**参数设置说明**

- **nd列表：**至少填写一个 4～8 的整数；多个值用空格隔开。例：`4 5 6`
- **xyz列表：**至少填写 `1、2、3、10 12` 其中一个；多个值用空格隔开。例：`1 2 3 10`
- **曝光设置：**参考3.1章节
- **sph列表：**待测模组待计算系数的 sph 值列表
- **cyl列表：**待测模组待计算系数的 cyl值列表
- **循环次数：**单个 sph /cyl 计算的平均采集次数
- **roi设置：**x、y 为 ROI 左上角坐标；width、height 为 ROI 宽、高
- **保存路径：**点【浏览】选存放文件夹，选定后点右下角【选择文件夹】确认。

#### 2.1.5 capture_center

拍图，RX中心图或不同滤光片设置下的图

<img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261218100921347.png" alt="image-20261218100921347" style="zoom:40%;" />

**参数设置说明**

- **nd列表：**至少填写一个 4～8 的整数；多个值用空格隔开。例：`4 5 6`
- **xyz列表：**至少填写 `1、2、3、10 12` 其中一个；多个值用空格隔开。例：`1 2 3 10`
- **曝光时间设置：**参考3.1章节
- **启用RX：**需要采集 RX 中心图时勾选；勾选后配置 sph、cyl、axis 列表。ROI 参数：x、y 为 ROI 左上角坐标，width、height 为 ROI 宽、高
- **保存路径：**点【浏览】选存放文件夹，选定后点右下角【选择文件夹】确认。

#### 2.1.6 capture images fixedLUM

获取在固定曝光下校正后的原图和FFC图

<img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261218101327027.png" alt="image-20261218101327027" style="zoom:40%;" />

**相机参数设置**

- `binning_selector`、`binning_mode`、`pixel_format`：下拉选择，**一般直接使用默认值即可，无需修改**
- `binning`：输入数字 0～4
  - 0 → ONE_BY_ONE
  - 1 → TWO_BY_TWO
  - 2 → FOUR_BY_FOUR
  - 3 → EIGHT_BY_EIGHT
  - 4 → SIXTEEN_BY_SIXTEEN

**参数配置说明**

- **nd列表：**至少填写一个 4～8 的整数；多个值用空格隔开。例：`4 5 6`
- **xyz列表：**至少填写 `1、2、3、10 12` 其中一个；多个值用空格隔开。例：`1 2 3 10`
- **曝光时间列表（ms）：**至少填写一个曝光时间；多个数值用空格隔开
- **保存路径：**点【浏览】选存放文件夹，选定后点右下角【选择文件夹】确认。
- **启用RX：**待测模组带有 RX 模块时勾选，勾选后填写 sph、cyl、axis 列表。
- **校正选项：**按需勾选 `dark_flag`(必选)、`ffc_flag`(必选)、`color_shift_flag`、`distortion_flag`、`exposure_flag`、`four_color_flag`。

#### 2.1.7 field_curve

自动过焦

<img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261218102347307.png" alt="image-20261218102347307" style="zoom:40%;" />

**相机参数设置**

- `binning_selector`、`binning_mode`、`pixel_format`、`exposure_time`：下拉选择，**一般直接使用默认值即可，无需修改**
- `binning`：输入数字 0～4
  - 0 → ONE_BY_ONE
  - 1 → TWO_BY_TWO
  - 2 → FOUR_BY_FOUR
  - 3 → EIGHT_BY_EIGHT
  - 4 → SIXTEEN_BY_SIXTEEN
- `exposure_time(ms)`：自动曝光初始时间或固定曝光时间，根据exposure_mode进行设置

**过焦参数设置**

- **focus_max、focus_min：**过焦的最大值、最小值
- **inf_pos：**无穷远位置
- **focal_length：**畸变校正后焦距值
- **pixel_size：**像素尺寸
- **focal_space：**焦平面参数
- **use_chess_mode：**勾选代表当前为棋盘格
- **use_lpmm_unit：**勾选后单位为lp/mm
- **coarse_step：**粗调步长
- **use_fine_adjust：**勾选开启精调
- **fine_step：**精调步长（开启精调后生效）
- **average_count：**图像采集平均次数
- **save_result_image：**勾选则保存结果图像
- **save_roi：**仅在保存结果图像时生效；输入 4 个空格分隔数值，依次为 ROI 左上角 X 坐标、Y 坐标、宽度、高度
- **image_save_path：**图像保存路径，点【浏览】选存放文件夹，选定后点右下角【选择文件夹】确认。

**ROI参数设置**

参考3.2章节

- **保存路径：**点【浏览】选存放文件夹，选定后点右下角【选择文件夹】确认。

#### 2.1.8 fourcolor calibration

四色定标

<img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261218132518256.png" alt="image-20261218132518256" style="zoom:40%;" />

**相机参数设置**

- `binning_selector`、`binning_mode`、`pixel_format`：下拉选择，**一般直接使用默认值即可，无需修改**
- `binning`：输入数字 0～4
  - 0 → ONE_BY_ONE
  - 1 → TWO_BY_TWO
  - 2 → FOUR_BY_FOUR
  - 3 → EIGHT_BY_EIGHT
  - 4 → SIXTEEN_BY_SIXTEEN

**定标参数设置**

- **nd列表：**至少填写一个 4～8 的整数；多个值用空格隔开。例：`4 5 6`
- **xyz列表：**至少填写 `1、2、3、10 12` 其中一个；多个值用空格隔开。例：`1 2 3 10`
- **曝光时间配置**：参考3.1章节
- **avg_count：**采图平均次数
- **roi设置：**x、y 为 ROI 左上角坐标；width、height 为 ROI 宽、高
- **is_do_ffc：**勾选表示在计算前进行平场校正
- **保存路径：**点【浏览】选存放文件夹，选定后点右下角【选择文件夹】确认
- **NMatrix路径：**点击【浏览】选中 `NMatrix_xyL.json` 文件，选定后点【打开】确认

#### 2.1.9 calculate_ffcUniformity_plot

不同binning下FFC九点均匀性计算：脚本运行前提为图像已提前采集完成；图片命名示例：`80%_ND0_X_FFC.tif`，其中 `80%` 代表灰度占比。

<img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261218134133585.png" alt="image-20261218134133585" style="zoom:40%;" />

**参数配置说明**

- **FFC图像保存路径：**点【浏览】选FFC图像所在文件夹，选定后点右下角【选择文件夹】确认

- **xyz滤光片：**待处理 FFC 图片对应的滤光片类型，例如 `X Y Z Clear YA`，多个用空格隔开

- **binning：**本次计算使用的 binning，通过下拉框选择

- **half_size：**中心剖面图的截取半宽，控制剖面范围大小

- **灰度范围：**填写两个数值，代表灰度区间的下限、上限。示例：输入 `8 9`，对应灰度 80%～90%

- **步长：**灰度范围遍历步长，例如步长为2，那么灰度范围为80%

- **提交：**点击【提交】按钮，输入80%灰度显示范围，点击【OK】显示在界面中

  <img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261218135250285.png" alt="image-20261218135250285" style="zoom:40%;" />

- **roi设置：**九点均匀性计算，共需配置 9 组 ROI

#### 2.1.10 circle_polynomial_fit_online

在线圆拟合和多项式拟合

<img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261218140200134.png" alt="image-20261218140200134" style="zoom:40%;" />

**参数配置说明**

- `pixel_format`：下拉选择，**一般直接使用默认值即可，无需修改**
- `binning`：输入数字 0～4
  - 0 → ONE_BY_ONE
  - 1 → TWO_BY_TWO
  - 2 → FOUR_BY_FOUR
  - 3 → EIGHT_BY_EIGHT
  - 4 → SIXTEEN_BY_SIXTEEN
- **nd列表：**至少填写一个 4～8 的整数；多个值用空格隔开。例：`4 5 6`
- **xyz列表：**至少填写 `1、2、3、10 12` 其中一个；多个值用空格隔开。例：`1 2 3 10`
- **cyl列表：**圆拟合对应的cyl配置列表
- **axis列表：**圆拟合对应的axis配置列表
- **roi设置**：x、y 为 ROI 左上角坐标；width、height 为 ROI 宽、高，即拟合后图像的保存区域
- **fit_type：**通过下拉框选择拟合类型
- **fit_file_path：**点【浏览】选择拟合配置文件，选定后点右下角【打开】确认
- **保存路径：**点【浏览】选存放文件夹，选定后点右下角【选择文件夹】确认

### 2.2 彩色相机脚本

#### 2.2.1 calculate_sph_cyl_coefficient_colorcamera

计算sph和cyl系数

<img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261218140917611.png" alt="image-20261218140917611" style="zoom:40%;" />

**参数配置说明**

- **ND：**下拉框选择当前ND
- **曝光时间（ms）：**固定曝光时间
- **avg_count：**图像采集平均次数
- **sph列表：**sph配置列表
- **axis列表：**axis配置列表
- **roi设置**：x、y 为 ROI 左上角坐标；width、height 为 ROI 宽、高，为灰度计算区域
- **保存路径：**点【浏览】选存放文件夹，选定后点右下角【选择文件夹】确认

#### 2.2.2 capture_RX_center_colorcamera

具体参数配置可参考2.1.5

#### 2.2.3 capture_ffc_CalUniformityPlot_ColorCamera

具体参数配置可参考2.1.2

#### 2.2.4 mono_calibration_colorcamera

具体参数配置可参考2.1.3

### 2.3 工具脚本

#### 2.3.1 image_detection

检测图像能否打开，是否损坏

<img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261218143316038.png" alt="image-20261218143316038" style="zoom:40%;" />

**参数说明**

- **检测图像路径：**点【浏览】选检测图片所在文件夹，选定后点右下角【选择文件夹】确认
- **保存路径：**点【浏览】选存放文件夹，选定后点右下角【选择文件夹】确认

#### 2.3.2 config_detection

色度计EYE1下配置文件检测

<img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261218155046118.png" alt="image-20261218155046118" style="zoom:40%;" />

**参数配置说明**

- **EYE1根目录：**点【选择文件夹】选择当前模组EYE1路径，选定后点右下角【选择文件夹】确认

- **Excel输出目录：**点【选择文件夹】选存放文件夹，选定后点右下角【选择文件夹】确认

- **输出Excel文件名：**保存结果文件命名

- **关键字映射rule_map：**在界面点击【打开模块规则编辑器】

  <img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20260918104022785.png" alt="image-20260918104022785" style="zoom: 25%;" />

  <img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20260918104124485.png" alt="image-20260918104124485" style="zoom:25%;" />

  在模块规则编辑器中一次选择对应的项，若不存在可新增，比如此时的ColorShift中有2.5mm的光阑，Aperture中没有，可以在右侧自定义选项中输入2.5mm，点击”+“添加到Aperture中。NDFilter、ColorFilter、LightSource中操作同理。**重新打开模块规则编辑器会恢复默认**。

  <img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20260918105429523.png" alt="image-20260918105429523" style="zoom:33%;" />

  依次打开EYE1下的文件夹，比如ColorShift

  <img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20260918104734239.png" alt="image-20260918104734239" style="zoom:33%;" />

  

  操作

  <img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20260918105050793.png" alt="image-20260918105050793" style="zoom:25%;" />

  <img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20260918105640487.png" alt="image-20260918105640487" style="zoom:25%;" />

  继续操作

  Dark、DarkList和Distortion下没有Folder_Rule，与fule_map的定义无关；

  打开FFC文件夹：
  <img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20260918105831144.png" alt="image-20260918105831144" style="zoom:25%;" />

  <img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20260918110028277.png" alt="image-20260918110028277" style="zoom:25%;" />

  打开FourColor文件夹：
  <img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20260918110102676.png" alt="image-20260918110102676" style="zoom:33%;" />

  <img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20260918110153123.png" alt="image-20260918110153123" style="zoom:25%;" />

  打开Luminance文件夹

  <img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20260918110236097.png" alt="image-20260918110236097" style="zoom:25%;" />

  <img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20260918110342706.png" alt="image-20260918110342706" style="zoom:33%;" />

  打开Radiance文件夹

  <img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20260918110410328.png" alt="image-20260918110410328" style="zoom:25%;" />

  <img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20260918110508889.png" alt="image-20260918110508889" style="zoom:33%;" />

  所有的模块添加结束后，关闭编辑器

  <img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20260918110606800.png" alt="image-20260918110606800" style="zoom:25%;" />

  此时主界面中会显示所选的每个模块的配置，即rule_map。

  这里可以点击【保存JSON配置文件】将当前模块的配置保存，这样检测同系列模组时这个json文件可以通用，下次检测时直接点击【加载JSON配置文件】，选择保存好的json文件。

  <img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20260917141003199.png" alt="image-20260917141003199" style="zoom:25%;" />

  <img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20260917141029412.png" alt="image-20260917141029412" style="zoom:25%;" />

  该工具操作说明可参考公盘**EYE1文件校验工具使用说明.pdf**文件

#### 2.3.3 capture_ffc_center_gray

FFC原图中心区域灰度计算

<img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261218160053442.png" alt="image-20261218160053442" style="zoom:40%;" />

**参数配置说明**

- **EYE1 根目录**：点击【选择文件夹】，选定待测模组 EYE1 所在路径并确认
- **结果输出目录**：点击【选择文件夹】，选定结果存放路径并确认
- **aperture 列表**：填写 EYE1 路径下 FFC 文件夹内全部光阑，多个值用空格隔开
- **nd 列表**：填写 EYE1 路径下 FFC 文件夹内全部 ND；多个数值用空格隔开。示例：`4 5 6`
- **xyz 列表**：填写 EYE1 路径下 FFC 文件夹内全部 XYZ；多个数值用空格隔开。示例：`1 2 3 10`
- **光源列表**：填写 EYE1 路径下 FFC 文件夹内全部光源，多个值用空格隔开
- **roi 设置**：FFC 中心灰度计算所用 ROI；x、y 为 ROI 左上角坐标，width、height 为 ROI 宽、高

## 3 配置弹窗说明

### 3.1 曝光时间配置

1. 点击界面的【曝光时间配置】或【曝光设置】，设置不同 ND、XYZ 滤光片对应的曝光模式和曝光时间（ND、XYZ 取自当前界面填写的 nd 列表、xyz 列表）。

<img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261217152238471.png" alt="image-20261217152238471" style="zoom:40%;" />

2. 设置完成后，点【Save Config】保存配置文件；后续可使用【Load Config】直接加载保存好的配置

<img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261217152445509.png" alt="image-20261217152445509" style="zoom: 30%;" />

### 3.2 ROI列表配置

<img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261217154508095.png" alt="image-20261217154508095" style="zoom: 30%;" />

根据界面设置的**计算FFC、FourColor均匀性binning列表**参数设置ROI列表配置

ROI 参数说明：

- `x_input`：ROI 左上角 X 坐标（必填）
- `y_input`：ROI 左上角 Y 坐标（必填）
- `width_input`：ROI 区域宽度（必填）
- `height_input`：ROI 区域高度（必填）
- `roi_count`：已添加 ROI 数量，自动显示，不可手动修改

操作按钮：

- **Add ROI**：填好上面四项参数后点击，添加 ROI 到列表，数量自动更新
- **Delete ROI**：选中列表里一行 ROI 后点击，删除该项，数量自动更新

配置完成后，点击【Save Config】保存配置；下次可点【Load Config】直接读取已有配置

<img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261217154917178.png" alt="image-20261217154917178" style="zoom:40%;" />

### 3.3 RX列表配置

<img src="C:\Users\shifang.su\AppData\Roaming\Typora\typora-user-images\image-20261217161909260.png" alt="image-20261217161909260" style="zoom: 40%;" />

设置不同 ND滤光片对应的sph、cyl、axis列表（ND 取自界面填写的 nd 列表）

配置完成后，点击【Save Config】保存配置；下次可点【Load Config】直接读取已有配置