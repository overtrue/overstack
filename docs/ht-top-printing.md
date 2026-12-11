# AMS HT 顶件右侧 / HT-side device top

## 层间凹座 / Recessed stacking seat

左右端框的顶面各有一道深 1.4 mm 的凹座，45° 斜边沿侧面绕到前后圆角。上层底边直接落入凹座，单侧水平余量 0.30 mm。重量由平面承托。HT 外轨拼缝留出一段完整底面，两处 T 形榫能坐平。最后从背面插入两片相同的蝴蝶锁片。

The sloped edges of each layer nest into 1.4 mm deep seats on the two end frames. The 45° flanks guide the layer with 0.30 mm horizontal clearance per side. The flat faces carry the load. The HT rail joint has a solid base between the two sections of rim. Insert the two common bowties from the rear after the layer sits flat.

![层间凹座装配剖面 / Section of the nesting seat](images/stack-seat-section.png)

## 前角试印 / Front corner trial

在 X2D 或 P2S 选 `fit-check/stack-seat`。P1 是下端框，P2 是 F02 的前角。把 P2 放进 P1，轻推检查左右和前后游隙，再竖直提起。两件共一盘，X2D PETG Matte 为 32 分 35 秒、10.05 g，P2S 为 32 分 08 秒、10.05 g，两者均为零支撑。新接口尚待实打。

For the front corner, seat P2 directly in P1 and check the play in both directions. The two coupons share one plate. The matte PETG estimates are 32:35 on X2D and 32:08 on P2S, both at 10.05 g and zero support.

旧圆销、弧脚件使用各自配套的端框和顶件。升级 HT 侧时，端框和顶件的接触面都要换成斜面版。原通用尾部锁片可继续用。

The earlier round-pin and curved-foot parts use their matching seats. To upgrade the HT side, use the sloped end frames and matching device top together. The common rear keys fit the new seam.

## 先试两根轨的拼缝 / Rail seam test

PETG Matte 实打时，F02 与 F05 拼好后两根轨的直边仍然透光。旧槽将整圈外扩了 0.30 mm，斜边还允许两段拉开。现版的直边合拢时相贴，T 形榫的横肩限制前后移动。单独检查每根轨，CAD 中沿轨向可拉开 0.15 mm。内轨每侧留 0.20 mm，外轨每侧留 0.24 mm。后段底部有 0.65 mm 斜搭边，前段有配套导角。装好后从正上方看，榫周围的装配间隙下方有材料遮挡。

先打印 `fit-check/ht-rails`。外轨是 HT05 + HT06，内轨是 HT07 + HT08，四件均按正式零件原高截取。将公榫竖直放下，轻推直边贴合，再轻拉检查游隙。两对都能徒手装入、底面齐平后，再成对打印新版 F02 和 F05。已有旧 F05 可先用 HT05、HT07 试插，旧槽的前后游隙仍会较大。

The original dovetails left daylight along the straight rail faces on a matte PETG print. The new faces meet, and each T-head allows 0.15 mm of axial travel in CAD. A tapered ledge at the bottom of F05 sits under the clearance around the head, closing the direct light path in the model. Try the outer HT05/HT06 and inner HT07/HT08 pairs before printing a matching F02 and F05. Lower each head by hand, press the faces together on a flat surface and check play with a light pull. The male samples can also be tried in an existing F05, which allows more play.

四件小样共一盘。PETG Matte 切片预计 X2D 需 44 分钟，P2S 需 42 分钟，两者均为 15.10 g、零支撑。 / The four coupons share one plate. The matte PETG slices estimate 44 minutes on X2D and 42 minutes on P2S, both at 15.10 g with zero supports.

新版拼缝小样已用 PETG Matte 实打，反馈是“效果不错”。整件 F02 和 F05 待试装。只补打这两件时，X2D 的 `ams2pro-ht/06-device-top` 工程第 2 盘是 F02，第 3 盘是 F05。

The revised rail coupons printed well in matte PETG. Full-size assembly is still pending. To reprint just the two sections, use plates 2 (F02) and 3 (F05) in the X2D `ams2pro-ht/06-device-top` project.
