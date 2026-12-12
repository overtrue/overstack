# 减少打印支撑 / Reducing print supports

双、三抽屉采用平底和 45° 导槽，隔板新增斜撑底脚。单抽屉 NC09、NC10 需使用同一版。H 系列板架承架分成前后段，399 mm 横梁改为整件。层间凹座、尾锁、HT 顶件拼缝沿用上一版。

重切 42 个工程，X2D、P2S 各 8 个 Basic 和 8 个 Matte 版本，H2S、H3C 各 9 个 Basic 版本，H2C 为 8 个 Basic 版本。合计 58 组、123 盘。其余工程沿用既有切片，按当前规则复核。详见[打印对比与试装](print-optimization.md)。实物装配和承重待验证。

Drawers now have flush floors, sloped guide roofs and braced runners. Use a matched set of NC09 and NC10. H-series plate carriers print in two sections. The 399 mm beams print whole. The recessed seats, rear keys and HT rail seam remain compatible. The 42 updated projects cover 58 printer and filament combinations across 123 plates. [Slice comparisons](print-optimization.md). Physical fit and load tests are pending.

83 个工程均按单色摆盘，新增每盘俯视图、耗材和时间。已核对 121 组切片共 212 盘的零件编号、首层外墙和裙边。以上包括可选层、试件和不同机型，同一套底座只需打印所选组合。 / The guides for all 83 projects now show the top view, material and duration per single-color plate. Checks covered part assignments, first-layer walls and brims on 212 plates from 121 slices. These include optional modules, test parts and alternative machines. Print only the modules for your chosen stack.

## 过往改版 / Earlier revisions

### 45° 层间凹座 / Recessed stacking seat

399 mm 和 495 mm 的普通、洞洞板端框和设备顶件现以 45° 斜面直接堆叠。端框顶面凹深 1.4 mm，单侧水平余量 0.30 mm，平面承重。旧弧脚与圆销工程退出当前下载。HT 整套现有 49 件，四层加顶件总高 246 mm。X2D PETG Matte 前角试件为 10.05 g、32 分 35 秒，整盘零支撑。

Both widths use mating 45° seats instead of separate stacking pins. The layers retain their 40 and 60 mm pitch. The HT example has 49 parts and stands 246 mm tall. Use matching sloped frames and tops when upgrading. The revised interface is awaiting a physical print. [前角试印 / Front corner trial](ht-top-printing.md)

已重切 78 个受影响工程。X2D、P2S 各 18 个，分别切 PETG Basic 和 Matte。H2S、H2C、H3C 各 14 个，切 PETG Basic。按机型和耗材合计 114 组、244 盘。 / The 78 revised projects were sliced in Bambu Studio for these five printers. The material variants bring the total to 114 slices covering 244 plates. [整层切片对照 / Layer comparisons](256-printing.md)

X2D 的无 HT 顶件用 PETG Matte 比圆销版多约 20 分钟。60 mm 选装洞洞板保留外侧贴板的摆向以减少孔内支撑，两块合计比圆销版多 0.68 g 支撑。

### 层间销斜倒角 / Chamfered stacking pins

两种宽度的端框一体销和顶件定位销采用 0.7 mm × 45° 斜倒角。HT 活动销 F06、F07 两端相同，原配合孔可直接使用。X2D PETG Matte 前角试件共 10.97 g，约 34 分钟，销上零支撑。

Both widths use a 0.7 mm × 45° lead on the locating pins. The two removable HT dowels fit the existing sockets either end first. Their chamfers are support-free in the X2D PETG Matte front-corner slice. [前角试件 / Front-corner trial](ht-top-printing.md)

H 系列的五槽层把左右 40 mm 端框各自放在外侧大面上。H2S 无 HT 版仍是两盘，总耗材由 540 g 降至 520 g，约快 29 分钟。

The H-series five-slot projects place each 40 mm end frame on its outer face. The AMS-only H2S slice takes about 29 minutes less and uses 20 g less across the same two plates.

## HT 顶件拼缝 / HT top rail seams

根据 PETG Matte 试打，F02、F05 改用两处带横肩的 T 形榫，竖直装入。两段直边贴合，后段底部的斜搭边遮住接缝。每根轨在 CAD 中的前后游隙为 0.15 mm。四件试配盘 `fit-check/ht-rails` 同时覆盖内外轨。正式件使用同版 F02 和 F05。

The revised F02 and F05 seat vertically against straight faces with an overlapping ledge below the joint. The T-head shoulders limit axial play to 0.15 mm per rail in CAD. Print the four-piece `fit-check/ht-rails` project before replacing the matching pair. [试配方法 / Fit test](ht-top-printing.md)

## 全系列通用尾锁 / One rear key for all layers

399 mm 和 495 mm 的板架、抽屉及顶件共用同款蝴蝶锁片。每道层缝打印两片，普通、洞洞板和过渡端框均可互换使用。 / Both widths use the same rear bowtie on every rack, drawer and top. Print two per seam for the plain, pegboard or transition ends. [通用尾锁 STL / Rear key STL](../models/common/rear-lock.stl)

## 256 mm 拆件与四角定位 / 256 mm cuts and corner pins

X2D、P2S 的两种宽度共十种主层各自重拆、摆盘并切片。圆销替代四角弧脚，HT 前后两只活动销可以互换。两种材料的项目、旧顶件过渡框与试件见[小板打印说明](256-printing.md)。

## AMS HT 顶件右侧 / HT-side device top

原 F02 的 PETG Matte 实打遇到支撑难拆，层间定位脚和圆角有缝。右侧前后段 F02、F05 平放打印，F06、F07 两只 Ø6 mm 定位销先放进下层圆孔。F03、F04 共用各层已有的蝴蝶锁片。F05 在锁片上方留出 45° 斜顶与 1.5 mm 短桥。完整 HT 方案共 51 件。

The original matte PETG print had stuck supports and gaps around the vertical locating foot and corners. F02 and F05 print flat. Place either of the two 6 mm dowels in either lower hole. Both rear positions on the top take the same bowtie used by the other layers. The F05 socket has a 45° roof and a 1.5 mm bridge above the common key. The complete HT set contains 51 parts.

五种机型均提供完整顶件、仅右侧替换件和一盘试件。切片对照使用 PETG Basic。新版 PETG Matte 实打、装配和承重仍待验证。 / All five printers have complete-top, right-side replacement and single-plate test projects. The slice comparison uses PETG Basic. Physical matte-finish, fit and load tests of this revision are pending.

## 历史版本 / Previous revisions

### AMS 2 Pro + HT 抽屉选型 / Drawer options

495 mm 的 AMS 2 Pro + HT 版提供双抽屉和三抽屉。单抽屉只在 399 mm 无 HT 版提供。HT 完整组合有 48 件，高 249 mm，可放 13 张打印板，配五只主抽屉和两只侧抽屉。其余零件沿用原编号。

The 495 mm HT set offers double and triple drawers. The single drawer is available in the 399 mm AMS-only set. The complete HT stack is 249 mm high and contains 48 parts, with room for 13 plates, five main drawers and two side bins. Existing part IDs are retained.

五种机型各少一个 HT 工程。其余 60 个工程沿用原切片，本次重新核对了模型、摆盘与 G-code。实物试装和承重仍待验证。

Each of the five printers drops one HT project. The 60 retained projects use their existing slices, checked against the models, layouts and G-code. Physical fit and load capacity remain untested.

按同一套摆盘规则重新检查五种机型的全部 65 个工程：薄连接片平放，长条件避免高立，按轮廓和支撑间距合盘，并比较实际切片时间、耗材和支撑。工程、逐盘预览、对比数据和下载包同步更新；尚未实物验证。 / Rechecked all 65 projects across five printers: flat connecting plates, lower rail orientations and shared plates with support clearance. Compared sliced time, material and support use, and updated projects, plate previews, comparisons and downloads. Physical validation is still pending.

修复 HT 单抽屉拼接槽薄壁：改为左右两半，槽周围加厚，内侧加强筋凸起 0.8 mm；旧前后两半需成对替换。三抽屉模型不变，侧放40°后通过制造检查。41种不同几何均通过 PETG/FDM 检查，装配和运动检查通过；两层按五种机型重新切片，教程和下载包同步更新，尚未实物验证。 / Fixed the HT single-drawer joint with reinforced left/right halves and a local 0.8 mm interior ridge; replace both old front/rear halves. Triple-drawer geometry is unchanged and passes manufacturing checks side-down at 40 degrees. All 41 distinct geometries pass PETG/FDM checks, with assembly and motion checks passed. Both layers are resliced for all five printers, with updated guides and downloads. Physical validation is pending.

Added X2D 0.4 mm / PETG Bambu Studio projects, organized as complete functional layers with named plates, source hashes and slice previews. Small interface specimens cover dovetails, plate ledges, rear keys and stacking feet, alongside the pegboard coupon. Only fully sliced projects enter `overstack-print-profiles-preview.zip`; physical fit and MakerWorld publication remain pending. The former HT single- and triple-drawer blockers are resolved in the latest update above.

Checked both widths and common parts against rebuilt source geometry. Download bundles now check internal documentation links as well as file hashes. Corrected an outdated HT geometry statement in the bilingual documentation.

Replaced the staggered pegboard layout with a straight grid: 12 holes in two rows on 40 mm ends, 18 holes in three rows on 60 mm ends. Every 40/60 mm stacking order keeps the same 20 mm row pitch across seams. Updated the fit coupon, illustrations and downloads. Hook fit, cross-seam loads and full SKÅDIS compatibility remain unverified.

Replaced the 30 mm three-slot layer with a 40 mm five-slot layer in both widths. The five slots use 6 mm pitch with 7 mm top clearance for plates up to 1.5 mm thick; six slots would require at least 46 mm at this spacing. Old 30 mm parts are removed from current downloads. Replace the low end frames and carriers together. Complete stacks now hold 13 plates and measure 309 mm (HT) or 249 mm (AMS-only) high.

Rounded the exposed upper lip ends on both device tops to R3 mm. Updated STL, 3MF and GLB files; all eight tips pass exported-geometry checks and all four revised top parts pass generic PETG/FDM checks. Physical fit and printed surface finish remain untested.

Added a 399 × 287 mm AMS-only set with five/eight-slot plate layers, single/double drawers and a dedicated top. There is no three-drawer option in this width. The 495 mm HT set keeps its existing footprint and joints.

Both widths share the 40/60 mm end frames and rear keys. Pegboard ends use 5 × 15 mm slots in aligned columns, a 5 mm panel, 40 mm horizontal pitch and 20 mm vertical pitch. A fit coupon is included; actual accessory fit and payload remain untested.

Downloads: `overstack-ams2pro+ht.zip` is the original HT set, `overstack-ams2pro.zip` includes the AMS-only set plus common parts, and `overstack-common.zip` contains the common plain/pegboard ends and keys. Open the README inside each package before slicing.

The AMS-only export passes complete assembly and layer-pair checks. All 36 new exported parts pass generic PETG/FDM checks, with support, bridge and knife-edge warnings remaining. X2D/PETG slice coverage is listed in the print-profile index; device-fit and load tests remain pending.

Overstack packages the parametric AMS storage base with 58 numbered parts, six layer assemblies, 12 standalone Chinese/English assembly booklets, exploded illustrations and reproducible source.

All illustrations were rerendered with corrected face normals and soft area lighting. All eight drawers now have 2 mm solid floors. Existing joinery, slide grooves and stops are retained. The model builds without external mesh inputs.

This is a digital prototype, not a print-tested release. Physical fit, device clearance and load capacity remain unverified. Geometry-only 3MF files are not slicer projects. Generic PETG/FDM checks now pass for all 41 distinct geometries; overhang and bridge warnings remain.

Equipment previews / 设备效果图：新增当前紧凑组合和完整组合摆放 AMS 2 Pro、AMS HT 的高清渲染，使用 Engineered Reality 的原尺寸 STEP，并附素材说明。设备源文件不包含在下载包中。 / Added compact and full-stack renders using Engineered Reality’s unscaled STEP assemblies, with asset credits. Device source files are not redistributed.

AMS-only preview / 无 HT 效果图：补充 399 mm 宽紧凑组合摆放 AMS 2 Pro 的高清渲染，并同步中英文 README、素材说明和模型下载包。 / Added an AMS 2 Pro render on the 399 mm compact stack, with bilingual README, asset credits and model download packages updated.

切片方案按两档打包：X2D 256 mm 标准板与 H 系列大板（H2S、H2C 独立工程）。小于 256 × 256 mm 不支持。HT 单抽屉、三抽屉已在本次更新中解除阻塞；尚未实物验证。 / Print profiles are packaged in two editions: X2D 256 mm and H-series, with separate H2S and H2C projects. Smaller beds are unsupported. The latest update resolves the HT single- and triple-drawer blockers; physical validation is pending.

切片目录统一按机型命名，新增 P2S 与 H3C 独立配置。标准板包包含 X2D、P2S，大板包包含 H2S、H2C、H3C。 / Print-profile directories now use printer names. Added separate P2S and H3C profiles: the standard-bed package covers X2D and P2S; the large-bed package covers H2S, H2C and H3C.
