# 05 · 零件库与单泵替换试验

`零件试配.html` 可直接离线查看。`out/Two-05.blend` 是 7 组分离的零件，不是整机。Blender 单位 1 mm；`out/*-study.stl` 是外形试验网格，没有内部流道、可制造密封结构或公差，不能直接打印投用。原机基准与手册来源见上级 README。

- [ULKA E5 产品页](https://www.cemegroup.com/solenoid-pump/e5-60)，参考原厂 E 系列图第 1 页、EX5 对应型号表第 3 页，`refs/ULKA-E.pdf`。标称 122 mm 与 18+50+55 mm 相差 1 mm，本版优先总长；内部台阶位置为推算。[GrabCAD 社区条目](https://grabcad.com/library/pump-ulka-ex5-1) 无法下载，没有用于本模型。
- [ULKA HF](https://www.cemegroup.com/solenoid-pump/hf-42)，`refs/ULKA-HF.pdf`。总长 97 mm，基于系列外形，确认实物后缀再定。泵的端子、局部轮廓和圆角简化，非制造几何。
- E61 与三通块仅据 diyPresso Two 手册 p12、15、24、27、43、62、98 和[官方参考照片](https://www.diypresso.com/product/e61-lever-brewing-group-full-assembly/) 重建。M8 和 M6 仅是规格，不能推定中心距、孔型、定位耳等。diyPresso B.V. / Pieter Raat、Bernard Hulshof、Joop van Heekeren，手册衍生部分 CC BY-SA 4.0。
- RS-15 复用明纬 STEP，MKR 复用上一轮按 Arduino EAGLE 重建的裸板（CC BY-SA 4.0，详见 `../04-原厂件试配/说明.md`）。80 mm 型材样段取自 Chris Palmer 的 [NopSCADlib](https://github.com/nophead/NopSCADlib) E2020t（GPL-3.0-or-later），不保证槽型相同。原厂资料仅作本地工程参考。
- `out/试配.csv` 是同一时间仅换一台泵的结果，0.05 mm³ 阈值；两泵同时替换请看 `../06-双泵联装/`。不同工况计数不可相加。

复算：在本目录依次运行 `../../lab python src/catalog.py`、`./run-mcp`、`../../lab python src/report.py`。`run-mcp` 使用锁定 wheel 的 MCP for Blender 2.6.5 和 Blender 5.1.1，在隔离网络及临时 Xvfb 会话用 stdio MCP 驱动原插件，输出调用记录 `out/mcp-log.json`。不向桌面常驻开放端口。仅执行可信的本地脚本。`--test` 仅检查连接；`--assembly` 单独写入第六版输出目录。