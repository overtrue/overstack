# 256 mm · X2D / P2S

这套拆件覆盖 399 mm 无 HT 和 495 mm 带 HT 的各五种主层。X2D、P2S 分别导入对应机型的 Bambu Studio 工程。用 Bambu PETG Matte 时选文件名含 `petg-matte` 的版本。无 HT 版提供单、双抽屉，带 HT 版提供双、三抽屉。

## 先试层间凹座

`fit-check/stack-seat` 只有 P1、P2 两件。上层底边直接落入下层 1.4 mm 深的 45° 凹口，单侧水平余量 0.30 mm。X2D PETG Matte 两件共 10.05 g，32 分 35 秒，零支撑。 / Lower P2 directly into P1 to try the recessed seat. The X2D matte PETG trial uses 10.05 g and prints in an estimated 32:35 without supports.

![层间凹座剖面 / Section of the recessed seat](images/stack-seat-section.png)

每道层缝从背面插入两片相同的蝴蝶锁片。 / Use two identical rear bowties per seam. [通用锁片 STL / Rear key STL](../models/common/rear-lock.stl)

## 各层怎么拼

- 同一编号的 a 是前段、b 是后段。先将两个截面对齐，从上面合拢燕尾，再将整件装入底座。接缝按徒手下插设计，无需螺丝或胶。
- 五槽、八槽板托分别拆为前后两段，从各自的外端面开始打印。装配后检查每条托槽的接缝齐平，再插入打印板。
- 单、双、三抽屉分成前后两半，两处侧壁燕尾和底板上的宽舌一次合拢。上下各 0.9 mm 的底板搭边相叠，中间预留 0.2 mm。导槽上缘改为 45° 斜面，保留止挡、180 mm 行程和 7 mm 抬升取出空间。
- 单抽屉将后半 NC10 放平，前半 NC09 的五个底板榫和两侧燕尾一起竖直落入。新旧半件不能混装。399 mm 各层的前、后横梁分别做成一整根 J，平放对角打印，装配时少拼两处。已经能稳定整件打印的侧轨、侧盒也保留整件。
- 设备顶件左侧 F01 及无 HT 两侧均分成前后段。a/b 合拢后再滑合左右顶片。HT 右侧用同版 F02、F05，底面贴板，竖直合拢两处 T 形榫。可先用 `fit-check/ht-rails` 试内外轨的拼缝。将整块顶件对准凹座竖直放下。

The 256 mm parts are marked in each layer guide and Bambu plate. Lower matching front (a) and rear (b) dovetails together before fitting the completed part. Drawer-wall tails and overlapping floor tongues engage in one motion. J identifies a one-piece flat beam. The ten layer folders contain an exploded preview, an interactive assembled GLB and the cutting list. [Layers and part IDs](../models/256/README.md)

每盘单色。各工程 README 里可核对零件编号、切片俯视图和每盘预计用料。单抽屉前后半件分盘，各搭配一根平放横梁。 / Each plate uses one color. Check the part IDs, top views and filament estimates in the project README. Each half of the single drawer prints with one flat beam.

## 实际整层切片

箭头左侧为优化前的 45° 凹座版，右侧为本次更新。带 HT 八槽架改为两盘，单抽屉改为三盘。其余未改动的板架和顶件沿用原切片。Basic 的两次切片使用同一机型、0.4 mm 喷嘴、0.20 mm 层高、四道墙、20% 填充和 3 mm 外裙边。时间逐盘相加，含切片器计入的准备时间。Matte 列为本版按机型独立切片的结果。支撑含接触层，按 1.75 mm 丝径换算，Basic 密度为 1.25 g/cm³，Matte 使用官方 GFG03 的 1.37 g/cm³。

| 机型 | 设备 | 层 | 盘数 | Basic 时间 h | Basic 总耗材 g | Basic 支撑 g | Matte 时间 h | Matte 总耗材 g | Matte 支撑 g |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| X2D | 399 | 单抽屉 | 4 → 3 | 29.0 → 28.7 | 1040.9 → 1034.9 | 7.5 → 1.9 | 30.4 | 1134.3 | 2.1 |
| X2D | 399 | 双抽屉 | 3 → 3 | 34.9 → 34.9 | 1243.1 → 1242.8 | 8.2 → 3.0 | 36.9 | 1362.0 | 3.3 |
| X2D | 399 | 五槽 | 2 → 2 | 16.2 → 16.2 | 522.8 → 522.8 | 6.8 → 6.8 | 17.0 | 573.0 | 7.4 |
| X2D | 399 | 八槽 | 2 → 2 | 22.7 → 22.7 | 742.8 → 742.8 | 9.7 → 9.7 | 23.7 | 814.1 | 10.6 |
| X2D | 399 | 设备顶件 | 1 → 1 | 8.8 → 8.8 | 273.9 → 273.9 | 0.7 → 0.7 | 9.3 | 300.2 | 0.7 |
| X2D | 495 + HT | 五槽 | 2 → 2 | 23.7 → 23.7 | 780.4 → 780.4 | 8.4 → 8.4 | 24.8 | 855.3 | 9.2 |
| X2D | 495 + HT | 八槽 | 3 → 2 | 34.4 → 34.3 | 1196.0 → 1196.1 | 12.3 → 12.5 | 36.3 | 1310.9 | 13.7 |
| X2D | 495 + HT | 双抽屉 | 4 → 3 | 38.0 → 37.9 | 1353.2 → 1351.8 | 8.2 → 3.0 | 40.1 | 1481.6 | 3.2 |
| X2D | 495 + HT | 三抽屉 | 3 → 3 | 44.0 → 44.2 | 1579.2 → 1583.7 | 8.9 → 4.2 | 46.8 | 1735.7 | 4.6 |
| X2D | 495 + HT | 设备顶件 | 3 → 3 | 10.0 → 10.0 | 289.1 → 289.1 | 0.9 → 0.9 | 10.3 | 316.8 | 1.0 |
| P2S | 399 | 单抽屉 | 4 → 3 | 28.8 → 28.6 | 1040.9 → 1034.9 | 7.5 → 1.9 | 30.1 | 1134.3 | 2.1 |
| P2S | 399 | 双抽屉 | 3 → 3 | 34.7 → 34.8 | 1243.1 → 1242.8 | 8.2 → 3.0 | 36.5 | 1362.0 | 3.3 |
| P2S | 399 | 五槽 | 2 → 2 | 16.1 → 16.1 | 522.8 → 522.8 | 6.8 → 6.8 | 16.8 | 573.0 | 7.4 |
| P2S | 399 | 八槽 | 2 → 2 | 22.5 → 22.5 | 742.8 → 742.8 | 9.7 → 9.7 | 23.4 | 814.1 | 10.6 |
| P2S | 399 | 设备顶件 | 1 → 1 | 8.8 → 8.8 | 273.9 → 273.9 | 0.7 → 0.7 | 9.2 | 300.2 | 0.7 |
| P2S | 495 + HT | 五槽 | 2 → 2 | 23.6 → 23.6 | 780.4 → 780.4 | 8.4 → 8.4 | 24.5 | 855.3 | 9.2 |
| P2S | 495 + HT | 八槽 | 3 → 2 | 34.2 → 34.1 | 1196.0 → 1196.1 | 12.3 → 12.5 | 35.8 | 1310.9 | 13.7 |
| P2S | 495 + HT | 双抽屉 | 4 → 3 | 37.9 → 37.7 | 1353.2 → 1351.8 | 8.2 → 3.0 | 39.8 | 1481.6 | 3.2 |
| P2S | 495 + HT | 三抽屉 | 3 → 3 | 43.8 → 44.0 | 1579.2 → 1583.7 | 8.9 → 4.2 | 46.4 | 1735.7 | 4.6 |
| P2S | 495 + HT | 设备顶件 | 3 → 3 | 10.0 → 10.0 | 289.1 → 289.1 | 0.9 → 0.9 | 10.3 | 316.8 | 1.0 |

每行是一套完整层工程，含随层提供的锁片。两种宽度分别使用，按需要打印选定的层。Matte 和 Basic 均未进行新版实物承重或配合试验。

每个项目按对应机型的预设切片。试件只用于检查局部配合，打印整层前请检查长边是否翘起。 / Use the project for your printer. A coupon checks local fit only. Check long edges for warping before seating a full layer.

## 选型和摆向依据

五槽 A03 和八槽 B05 共用的前横梁带一只可按动的卡舌。底面朝下时，树状支撑进入卡舌上方的 0.6 mm 间隙。将顶面贴板后保留 5,856 mm² 着床面积，槽内无支撑。单件 X2D Basic 对比为 45.1 分钟、23.97 g；窄边摆放为 50.0 分钟、30.44 g。

256 mm 隔板分为前后两段，分别用对应端面着床。两头的定位舌必须同时落入横梁槽。 / Print the two divider sections on their outer ends and seat both tabs in the beam sockets.

双抽屉的前后段分别以面板和后壁着床，避免把树状支撑包进内腔。承架前后段也分别朝相反方向打印，优先保证托槽畅通。 / The drawer halves rest on the front and rear faces respectively. Each pair of carriers also starts from opposite ends to keep the slots clear.

普通端框的前、后半件均以底面着床，斜口朝上。X2D Matte 单件对比中，60 mm 右端框两半分别需 3.23、3.27 h，支撑分别为 0、0.17 g。用前后端面着床则需 4.01、3.94 h，支撑分别为 2.50、2.85 g。H2S 的整件端框同样以底面着床，左右及两种高度均已单独试切。

选装洞洞板整件底面着床，45° 凹口朝上。保留尾锁槽支撑，5 mm 挂孔用短跨桥接。检查挂孔顶部是否下垂，拆净槽内支撑再插锁片。 / Print the pegboard base down. Inspect the 5 mm bridges and clear the supported rear pocket before fitting the key.

旧版 HT 顶件和新版 PETG Matte 拼缝小样都有实打反馈。上表是 Bambu Studio 的 G-code 估算。材料批次、热收缩、设备实际净空与负载仍需实测。[HT 顶件试印记录 / HT trial prints](ht-top-printing.md)
