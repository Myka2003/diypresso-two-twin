# diyPresso Two｜装配研究 01

本地入口：双击 `预览.html` 或运行 `/home/riff/项目/数字孪生/lab view`。无需联网。原表和手册链接相对于本目录。完整重建执行 `cd ~/项目/数字孪生 && ./lab build`，需 Nix、FreeCAD、Poppler 和 C++ 编译器；环境及共享几何见上级的 env.nix、src/parts.py、src/models.py。预览内嵌 Three.js 0.160.1（MIT，原许可在上级 vendor/）。

## 使用与可信度

- `out/Two.FCStd` 以六章分组，可单独隐藏、查看单件的 ManualPage 与 Scope；为静态实体而非带运动约束的原厂装配。`out/Two.step` 是整机简化布局，`out/Frame.step` 为基础骨架。几何源 `src/machine.py`，长度单位 mm，+Z 朝上，−Y 朝前。爆炸距离为观察设置，不是装配运动路径。
- `src/parts.psv` 按手册页内分栏人工转录；`out/BOM.csv` 为带来源和三维状态的导出，编号由本项目编制，前两位是 PDF 页码，非厂商料号。p12–18 套件 148 行，p19 附件 10 行。逐页与原 PDF 数量频次核对，但不替代型号、头型、线端、尺寸及单件人工核验。p20–21 工具不计入。采购前确认随总成附带哪些零件，不重复买。
- `out/2020.csv` 六组长度出自 p12；净长未加锯缝、端面余量。360、251 mm 端部说明见 p24、25、33。p24–27 有预埋 T 型螺母的先后要求。框架按 20 mm 接头推算外廓 266 × 380 × 347；前柱距后柱中心 197 是按对称 45° 过渡推算，不是标注尺寸。型材槽、中心孔、连接件轮廓均示意。p48 的 145 mm 是装配基准提示，不当成部件外形尺寸。
- 其余按手册 p36、40、49–54、62–70、88、92、98 和官网型号复原相对布局。面板厚度分配、开窗、折弯、E61、锅炉、热块、泵、称台、控制板等只作占位；附带手柄不纳入机身外廓。未复原固定孔、泵阀内腔、线束、软管、接地、细紧固件及多数打印件。实体间无正体积重叠不等于支承可靠、间隙充足、可装入或可运行。没有可投产的 STL、下料图或接线图。请勿从占位体直接加工。
- `out/checks.txt` 为本次重建结果。`out/trace.csv` 是独立的本机状态机测试。`src/bench.sh` 逐个核对归档中的 dp_fsm.h、dp_brew.h/.cpp、dp_steam_process.h/.cpp；原文件不改动，通过 `src/bench.cpp` 替换外设输入、时钟和输出，使用类初始化时长，不加载用户整机参数。萃取时水箱减量注入 35 g 仅测试读数，并非杯中出液量。蒸汽到温和缺水是注入的布尔条件；回放只显示状态机请求，不是 SSR 实际通电、压力、温度或功率。没有运行 PID、完整固件、电子/热流体模型或接入真机。

## 待确认，不擅自补件

1. p18 原表只有 CA1/2/3/4/6，p74、76 提及 CA5。先核对是否随总成提供。p17 USB 与 p19 附件 USB 保留两条，p86 有后板安装。p90 与 p95 的盖帽归属需对照包装。
2. 装配手册 p7 列 2300 W、22 kg；用户指南标 2300 W、18 kg；官网也有 2500 W 及其他重量。官网 1300 W 锅炉和 1200 W 热块的功率不能直接作为整机供电结论。以当地版本铭牌、原厂确认和实物为准。本项目不验证市电、耐压、热保护或食品接触安全。
3. 首要资料：型材截面和攻丝图、角块/45°块模型、底板和前板折弯孔位、模块接口尺寸。取得图纸或实测数据后再做约束装配、线管路径与动态检查。

## 来源与许可

- [diyPresso B.V. 官方下载页](https://www.diypresso.com/downloads/)，diyPresso Two Assembly Manual V1.1.2，Pieter Raat、Bernard Hulshof、Joop van Heekeren，© 2026 diyPresso B.V. 原件 `refs/Assembly-1.1.2.pdf`；[用户指南](https://www.diypresso.com/wp-content/uploads/2026/10/diyPresso-Two-User-guide-1.1.pdf) `refs/User-guide-1.1.pdf`；[型号补充](https://www.diypresso.com/product/diypresso-two/)。本项目中文转录、布局重绘及装配设计衍生内容按手册 p4 的 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 分享。非原厂发布、认证或背书。
- [官方 v2.0.0](https://github.com/diyPresso/diyPresso-One/releases/tag/v2.0.0)，提交 52460ba698388fbe8d7b2630c6c66943ee0a5d5a，仓库名含 One 但 dp_hardware.h 定义 MODEL_TWO。归档及解压件在 refs/，校验见 SHA256SUMS。上游软件保留原 LICENSE.md、文件头及第三方库各自声明，分发前核清其许可；不将软件按手册许可处理。
