# 接口试配 / Interface fit specimens

这些小件由 `tools/build_fit_checks.py` 从当前参数模型截取，不是重新估算间隙的替代模型。STL 保留装配坐标；摆盘工程沿用对应正式零件的打印朝向。截取只保留局部接口，不用于承重验证。

These specimens are cropped from the current analytic model. STL files retain assembly coordinates; the print profile follows the corresponding production part's print orientation. They test local fits, not load capacity.

| IDs | 检查 / Check |
| --- | --- |
| FIT02 + FIT03 | 燕尾公母件：从上方装入，检查卡滞和晃动 / Vertical dovetail insertion, binding and play |
| FIT04 | 五槽板托：用实际钢板边缘逐槽检查间隙 / Check each ledge with the actual steel plate edge |
| FIT05 + FIT06 + [FIT07](../common/rear-lock.stl) | 上下锁片槽及锁片：两块对齐后从后方插入 / Align upper/lower pockets, insert the key from the rear |
| FIT08 + FIT09 | 下层 45° 凹座与上层底边，竖直落座 / Lower the upper bevel into the recessed seat |

孔板另用 `models/common/pegboard_fit_coupon.stl` 的 FIT01 试件。不要把锁片向后可拔出误认为自锁；不要敲打接口。完成去毛刺和支撑清理后再记录配合。

Use the separate FIT01 pegboard coupon for hooks. Rear keys are removable, not captive. Deburr and remove supports before judging fit; do not hammer the interfaces together.

[摆盘工程 / Print profiles](../../print-profiles/) · [零件与打印方向 / Parts and orientations](parts.json)

![接口试配盘 / Interface test plate](../../print-profiles/x2d/fit-check/interfaces/plate_1.png)

FIT08、FIT09 截取自左端框。 / FIT08 and FIT09 reproduce the left end-frame seat.

## AMS HT 顶件右后角 / HT top rear corner

将 HT02 竖直放入 HT01 的 45° 凹口，再从后方插入通用蝴蝶锁片 HT03。把 HT05 和 HT06 竖直拼合，检查外轨的直边。

Lower HT02 into HT01, then insert the HT03 bowtie from behind. Join HT05 and HT06 vertically to test the outer rail. [试件清单 / Parts](ht-top-parts.json) · [切片对照 / Slice comparison](../../docs/ht-top-printing.md)

## HT 前后段拼缝 / HT rail seams

`fit-check/ht-rails` 单盘四件。把 HT05 放入 HT06 试外轨，HT07 放入 HT08 试内轨。轻推直边靠拢，放平后轻拉两段，检查透光与游隙。试好后用同版 F02、F05 替换。

Print the four pieces flat. Lower HT05 into HT06 for the outer rail and HT07 into HT08 for the inner rail. Press the faces together, check the joint against a light, then pull gently to feel the play. [两对试件 / Rail coupons](ht-rail-parts.json)
