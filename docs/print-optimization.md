# 打印调整与实切对照 / Print changes and slicing results

- 双、三抽屉的前沿与底面齐平。H 系列以完整底板着床，256 mm 机型用前后分段。导槽上缘、侧轨下方和隔板底脚均为 45° 斜面。检查两端定位舌是否落入横梁，试滑到 180 mm，抬高 7 mm 再取出。
- 单抽屉先放平 NC10，再将 NC09 的两侧燕尾和五个底板榫竖直落入。底板仍厚 2 mm，搭接区上下各 0.9 mm，中间留 0.2 mm。新旧半件不能混装。可先试打 256 mm 工程中的 `fit-check/256-joints`，W 组用于检查同类底板搭接。
- H 系列五槽、八槽改用已在 256 mm 方案使用的分段承架。每侧多一道接缝，前段 a 从上方落入后段 b，装入端框前检查每个托槽是否齐平。399 mm 的前后横梁改为各一整根 J，免去两处拼接。A03、B05 顶面贴板，装配前试按卡舌。
- 选装洞洞板底面着床，挂孔短跨桥接。先检查孔顶下垂，再清理尾锁槽。保持工程内的支撑设置，其他零件仍按各自的工程打印。

H-series double and triple drawers rest directly on the floor. Split drawers seat vertically. Use NC09 and NC10 from the same revision and lower the front into the rear. Check the tabs and slide to the 180 mm stop. Lift 7 mm to remove. Join each plate carrier vertically before inserting it, then check each ledge. The H-series carriers gain one joint per side. Each 399 mm J beam now prints whole. A03 and B05 print top down. Check the spring moves. Keep pegboard ends base down and clear the rear key pockets after printing.

## 试切取舍 / Orientation trials

H2S 单片隔板，PETG Basic，含单盘准备时间。隔板底脚兼作托条下方的斜撑，着床面积按 STL 的平面计算。 / One divider per plate on the H2S. Contact is measured from the STL.

| 隔板 / Divider | 着床 mm² | 时间 h | 总耗材 g | 支撑 g |
| --- | ---: | ---: | ---: | ---: |
| 原定位舌 / Tabs | 129.6 | 2.975 | 97.50 | 6.119 |
| 原顶面 / Inverted | 2296.0 | 3.488 | 104.21 | 13.644 |
| 45° 底脚 / Braced foot | 2036.8 | 2.484 | 97.80 | 0.638 |

## 整盘对比 / Complete projects

左侧为 `7ae0d2e` 的凹座版，右侧为本版。对比同机型、同耗材的 Bambu Studio 02.09.01.70 实际切片。使用 0.4 mm 喷嘴、0.20 mm 层高、四道墙、20% 螺旋体填充、3 mm 外裙边。未提高速度、加速度或流量。时间按整套工程逐盘相加，含切片器计入的准备时间。总耗材取切片器报告，支撑含接触层，按 G-code 的挤出量估算。不同工程是可选方案，不能相加作为一套成品的成本。

The left value is the previous recessed-seat version at `7ae0d2e`. The right value is the current slice for the same printer and filament. Times include per-plate preparation. Support estimates include interface extrusion at 1.25 g/cm³ for Basic or 1.37 g/cm³ for Matte. These are alternative projects. Physical fit, bridge quality, support removal and load capacity still need testing.

58 组对照中，35 组少用料，35 组少打至少一盘。50 组支撑减少，4 组持平。为把小板带 HT 八槽架合到两盘，4 组支撑增加了 0.14 至 0.15 g。48 组用时缩短，另外 10 组最多增加约 10 分钟。23 组总耗材增加，最多增加 14.54 g。X2D PETG Matte 的 60 mm 洞洞板多用 4.53 g，节省约 3.5 小时。

Of 58 comparisons, 35 saved filament and 35 saved at least one plate. Support fell in 50, stayed unchanged in four and rose by 0.14 to 0.15 g in the four two-plate 256 mm HT eight-slot layouts. 48 were faster and ten added up to about ten minutes. 23 used more filament, with a maximum increase of 14.54 g. The X2D PETG Matte 60 mm pegboard uses 4.53 g more and saves about 3.5 hours.

## 打印前核对 / Before printing

按机型、功能层和材料选择工程，每盘单色。装配图用颜色区分位置，无需换色。每层工程的 README 里有每盘用料、时间和原始俯视图。用 3MF 打开工程并保留方向，避免导入装配模型后自动重排。每道层缝只用两片相同的尾锁，底层没有下方接缝，已有足够锁片时可在切片前跳过多余锁片。

Choose a project by printer, layer and material. Each plate uses one color. Assembly colors mark positions. The project README lists filament, time and the slicer’s top view for each plate. Open the 3MF as a project and keep the saved orientation. Allow two rear keys per seam. The bottom layer has no lower seam, so leave out any surplus keys before slicing.

- X2D、P2S 单抽屉的 NC09 和 NC10 各与一根横梁同盘，第三盘放两根侧轨和其余端框。带 HT 八槽架第二盘收齐四段承架。 / Each 256 mm single-drawer half shares its plate with one flat beam. Plate 3 holds the side rails and remaining end sections. The HT eight-slot layer places all four carrier sections on plate 2.
- H 系列带 HT 五槽架合为一盘。H2S、H3C 的无 HT 顶框开口交错摆放，H2C 按双喷嘴公共范围保留两盘。H2C 无 HT 双抽屉第一盘为框架和横梁，第二盘平放两只抽屉。 / All H-series printers fit the five-slot HT layer on one plate. The AMS-only top frames nest on H2S and H3C. H2C keeps them on two plates for common nozzle clearance. Its AMS-only double drawer has the frame on plate 1 and both drawers on plate 2.
- 试切 H2S 单抽屉整件方案仍需两盘，耗材 1053.98 g、支撑 3.75 g、用时 26.53 h。保留分段方案，少用 19.74 g、少拆 2.14 g 支撑，代价是多约 15 分钟及一道搭接。 / The H2S one-piece single-drawer trial still needed two plates, 1053.98 g and 26.53 h, including 3.75 g of support. The chosen split saves 19.74 g of material and 2.14 g of support at the cost of about 15 minutes and one joint.

### X2D

| 工程 / Project | PETG | 盘 / Plates | 时间 / h | 总耗材 / g | 支撑 / g |
| --- | --- | ---: | ---: | ---: | ---: |
| ams2pro-ht/02-eight-slot-plate-layer | Basic | 3 → 2 | 34.4 → 34.334 | 1196.02 → 1196.08 | 12.346 → 12.482 |
| ams2pro-ht/02-eight-slot-plate-layer | Matte | 3 → 2 | 36.169 → 36.259 | 1310.83 → 1310.89 | 13.531 → 13.681 |
| ams2pro-ht/04-double-drawer-layer | Basic | 4 → 3 | 38.03 → 37.863 | 1353.16 → 1351.81 | 8.169 → 2.95 |
| ams2pro-ht/04-double-drawer-layer | Matte | 4 → 3 | 40.173 → 40.113 | 1483.07 → 1481.59 | 8.953 → 3.233 |
| ams2pro-ht/05-triple-drawer-layer | Basic | 3 → 3 | 43.993 → 44.159 | 1579.22 → 1583.67 | 8.944 → 4.152 |
| ams2pro-ht/05-triple-drawer-layer | Matte | 3 → 3 | 46.747 → 46.847 | 1730.82 → 1735.69 | 9.803 → 4.551 |
| ams2pro/1-drawer-layer | Basic | 4 → 3 | 28.996 → 28.681 | 1040.93 → 1034.92 | 7.521 → 1.877 |
| ams2pro/1-drawer-layer | Matte | 4 → 3 | 30.76 → 30.411 | 1140.87 → 1134.28 | 8.243 → 2.057 |
| ams2pro/2-drawer-layer | Basic | 3 → 3 | 34.877 → 34.892 | 1243.12 → 1242.75 | 8.201 → 2.983 |
| ams2pro/2-drawer-layer | Matte | 3 → 3 | 37.024 → 36.877 | 1362.46 → 1362.05 | 8.988 → 3.269 |
| common/pegboard-40 | Basic | 2 → 2 | 9.645 → 7.088 | 237.99 → 232.16 | 30.715 → 1.523 |
| common/pegboard-40 | Matte | 2 → 2 | 10.085 → 7.47 | 260.84 → 254.44 | 33.663 → 1.669 |
| common/pegboard-60 | Basic | 2 → 2 | 13.643 → 10.164 | 332.36 → 336.5 | 42.217 → 1.523 |
| common/pegboard-60 | Matte | 2 → 2 | 14.248 → 10.719 | 364.27 → 368.8 | 46.271 → 1.669 |
| fit-check/256-joints | Basic | 1 → 1 | 1.45 → 1.449 | 40.93 → 40.86 | 0.014 → 0.014 |
| fit-check/256-joints | Matte | 1 → 1 | 1.513 → 1.512 | 44.86 → 44.78 | 0.016 → 0.016 |

### P2S

| 工程 / Project | PETG | 盘 / Plates | 时间 / h | 总耗材 / g | 支撑 / g |
| --- | --- | ---: | ---: | ---: | ---: |
| ams2pro-ht/02-eight-slot-plate-layer | Basic | 3 → 2 | 34.213 → 34.113 | 1196.02 → 1196.08 | 12.346 → 12.482 |
| ams2pro-ht/02-eight-slot-plate-layer | Matte | 3 → 2 | 35.768 → 35.822 | 1310.83 → 1310.89 | 13.531 → 13.681 |
| ams2pro-ht/04-double-drawer-layer | Basic | 4 → 3 | 37.909 → 37.747 | 1353.16 → 1351.81 | 8.169 → 2.95 |
| ams2pro-ht/04-double-drawer-layer | Matte | 4 → 3 | 39.819 → 39.786 | 1483.07 → 1481.59 | 8.953 → 3.233 |
| ams2pro-ht/05-triple-drawer-layer | Basic | 3 → 3 | 43.846 → 43.972 | 1579.22 → 1583.67 | 8.944 → 4.152 |
| ams2pro-ht/05-triple-drawer-layer | Matte | 3 → 3 | 46.283 → 46.369 | 1730.82 → 1735.69 | 9.803 → 4.551 |
| ams2pro/1-drawer-layer | Basic | 4 → 3 | 28.837 → 28.579 | 1040.93 → 1034.92 | 7.521 → 1.877 |
| ams2pro/1-drawer-layer | Matte | 4 → 3 | 30.428 → 30.146 | 1140.87 → 1134.28 | 8.243 → 2.057 |
| ams2pro/2-drawer-layer | Basic | 3 → 3 | 34.722 → 34.767 | 1243.12 → 1242.75 | 8.201 → 2.983 |
| ams2pro/2-drawer-layer | Matte | 3 → 3 | 36.634 → 36.541 | 1362.46 → 1362.05 | 8.988 → 3.269 |
| common/pegboard-40 | Basic | 2 → 2 | 9.668 → 7.031 | 237.99 → 232.16 | 30.715 → 1.523 |
| common/pegboard-40 | Matte | 2 → 2 | 9.925 → 7.355 | 260.84 → 254.44 | 33.663 → 1.669 |
| common/pegboard-60 | Basic | 2 → 2 | 13.678 → 10.096 | 332.36 → 336.5 | 42.217 → 1.523 |
| common/pegboard-60 | Matte | 2 → 2 | 14.027 → 10.563 | 364.27 → 368.8 | 46.271 → 1.669 |
| fit-check/256-joints | Basic | 1 → 1 | 1.433 → 1.431 | 40.93 → 40.86 | 0.014 → 0.014 |
| fit-check/256-joints | Matte | 1 → 1 | 1.479 → 1.478 | 44.86 → 44.78 | 0.016 → 0.016 |

### H2S

| 工程 / Project | PETG | 盘 / Plates | 时间 / h | 总耗材 / g | 支撑 / g |
| --- | --- | ---: | ---: | ---: | ---: |
| ams2pro-ht/01-five-slot-plate-layer | Basic | 3 → 1 | 24.686 → 22.538 | 767.45 → 780.99 | 35.355 → 8.371 |
| ams2pro-ht/02-eight-slot-plate-layer | Basic | 3 → 2 | 37.045 → 32.331 | 1200.44 → 1188.53 | 58.837 → 12.479 |
| ams2pro-ht/04-double-drawer-layer | Basic | 4 → 3 | 43.982 → 33.787 | 1452.22 → 1366.89 | 98.183 → 5.855 |
| ams2pro-ht/05-triple-drawer-layer | Basic | 4 → 3 | 51.147 → 39.521 | 1688.78 → 1590.89 | 120.602 → 8.514 |
| ams2pro/1-drawer-layer | Basic | 2 → 2 | 27.207 → 26.781 | 1041.84 → 1034.24 | 6.902 → 1.608 |
| ams2pro/2-drawer-layer | Basic | 3 → 2 | 39.102 → 31.205 | 1313.48 → 1250.0 | 76.58 → 5.883 |
| ams2pro/5-slot-plate-layer | Basic | 2 → 1 | 17.753 → 15.377 | 517.87 → 518.3 | 38.081 → 6.719 |
| ams2pro/8-slot-plate-layer | Basic | 2 → 1 | 25.235 → 21.482 | 732.44 → 735.87 | 56.549 → 9.687 |
| ams2pro/device-top | Basic | 2 → 1 | 7.218 → 7.246 | 242.85 → 243.59 | 1.277 → 1.194 |

### H2C

| 工程 / Project | PETG | 盘 / Plates | 时间 / h | 总耗材 / g | 支撑 / g |
| --- | --- | ---: | ---: | ---: | ---: |
| ams2pro-ht/01-five-slot-plate-layer | Basic | 3 → 1 | 25.484 → 23.521 | 783.61 → 797.45 | 36.099 → 8.56 |
| ams2pro-ht/02-eight-slot-plate-layer | Basic | 3 → 2 | 38.306 → 33.546 | 1225.69 → 1213.3 | 60.076 → 12.488 |
| ams2pro-ht/04-double-drawer-layer | Basic | 4 → 3 | 45.088 → 35.137 | 1482.78 → 1396.07 | 100.25 → 5.991 |
| ams2pro-ht/05-triple-drawer-layer | Basic | 4 → 3 | 52.371 → 41.008 | 1724.34 → 1625.22 | 123.14 → 8.673 |
| ams2pro/1-drawer-layer | Basic | 2 → 2 | 28.311 → 27.825 | 1063.78 → 1056.0 | 7.047 → 1.642 |
| ams2pro/2-drawer-layer | Basic | 4 → 2 | 40.344 → 32.386 | 1341.21 → 1276.31 | 78.191 → 6.007 |
| ams2pro/5-slot-plate-layer | Basic | 2 → 1 | 18.193 → 16.038 | 528.77 → 529.22 | 38.883 → 6.879 |
| ams2pro/8-slot-plate-layer | Basic | 2 → 1 | 26.178 → 22.305 | 747.85 → 751.36 | 57.739 → 9.891 |

### H3C

| 工程 / Project | PETG | 盘 / Plates | 时间 / h | 总耗材 / g | 支撑 / g |
| --- | --- | ---: | ---: | ---: | ---: |
| ams2pro-ht/01-five-slot-plate-layer | Basic | 3 → 1 | 20.777 → 19.142 | 766.46 → 781.0 | 34.358 → 8.371 |
| ams2pro-ht/02-eight-slot-plate-layer | Basic | 3 → 2 | 31.251 → 27.867 | 1198.38 → 1188.61 | 56.774 → 12.569 |
| ams2pro-ht/04-double-drawer-layer | Basic | 4 → 3 | 38.261 → 29.622 | 1452.22 → 1366.91 | 98.183 → 5.855 |
| ams2pro-ht/05-triple-drawer-layer | Basic | 4 → 3 | 44.169 → 34.469 | 1688.8 → 1590.91 | 120.602 → 8.514 |
| ams2pro/1-drawer-layer | Basic | 2 → 2 | 23.57 → 23.23 | 1041.86 → 1034.24 | 6.902 → 1.608 |
| ams2pro/2-drawer-layer | Basic | 3 → 2 | 33.847 → 27.242 | 1313.48 → 1250.01 | 76.58 → 5.883 |
| ams2pro/5-slot-plate-layer | Basic | 2 → 1 | 15.086 → 13.154 | 517.87 → 518.3 | 38.081 → 6.719 |
| ams2pro/8-slot-plate-layer | Basic | 2 → 1 | 21.386 → 18.25 | 732.44 → 735.86 | 56.549 → 9.673 |
| ams2pro/device-top | Basic | 2 → 1 | 6.166 → 6.184 | 242.86 → 243.59 | 1.277 → 1.194 |
