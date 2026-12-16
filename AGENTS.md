# Skins 制作与维护规范

本文件约定 `Skins/` 目录下中文拼音键盘皮肤的默认设计与验收标准。新建或优化中文拼音皮肤时默认按本标准执行。

## 1. 逗号键：显示与动作分离

- **动作保持不变**：iPhone 26 键拼音 `commaButton` 的动作必须保持英文标点 `action: { character: ',' }` 与 `swipeUpAction: { character: '.' }`，由 RIME 按当前中英状态自动转换上屏标点；iPad 全键盘的中文双标签标点键同样保持原有 `action`、`swipeUpAction`、`uppercased.action` 不变。
- **键面显示标准**：
  - 矢量 / 文字皮肤默认采用「上空心句号圆环（`buttonStyleType: geometry`，正圆描边、透明填充）+ 下中文全角逗号 `，`（`buttonStyleType: text`）」双前景层。
  - 位图 / 精灵图皮肤（如 `fileImage` 切片键面）在切片画布正中绘制同等比例的「上空心句号圆环 + 下中文全角逗号 `，`」，确保非透明像素紧致包围盒的中心严格落在 `(rect.w / 2, rect.h / 2)`。
  - iPad 26 键 / 全键盘拼音键面的逗号键及中文双标签标点键均显示中文全角符号（如 `，`、`、`、`；`、`：`、`。`、`《`、`》`、`【`、`】`、`「`、`」`、`？`）。

## 2. 全角中文标点 CoreText 光学对齐

`PingFang SC` 中的全角中文标点（`，`、`、`、`；`、`。`、`：`、`“`、`”`、`【`、`】`、`《`、`》`、`？` 等）在 `1em` 排版框内并不居中（例如 `，` 与 `、` 显著偏左下，`“` 与 `”` 偏上）。

- **定位写法**：显式声明固定 `size: { width, height }` 与非负 `insets`（省略 `center`）。`KeyboardRenderer.createButtonSublayer` 先以 `insets` 收缩 `refFrame` 再取 `refFrame.mid` 为图层中心，点值偏移量恒为：
  - `shiftX = (left - right) / 2`（令 `left - right = -2 * dx` 抵消水平偏移 `dx`）
  - `shiftY = (top - bottom) / 2`（令 `top - bottom = -2 * dy` 抵消纵向偏移 `dy`）
  - 省略 `center` 可避免偏移量随屏宽缩放漂移；显式给足 `size` 可避免 `insets` 收缩造成 `CATextLayer` 裁切。
- **对齐验收阈值（CoreText `@3x` 真实光栅化墨迹包围盒）**：
  - 同一按键上下两个符号的真实墨迹水平中心差 `<= 0.25pt`，且各自相对按键水平中心 `W/2` 偏差 `<= 0.25pt`。
  - 上下组合外包框 `[topInkMinY, bottomInkMaxY]` 的垂直中点与按键高度中心 `H/2` 偏差 `<= 0.25pt`。
  - 长按面板与角标中所有全角标点零贴边裁切，视觉中心与目标位置偏差 `<= 0.34pt`（`@3x` 1 物理像素内）。
- **测量提醒**：验证几何必须复刻 `StringLayer.draw(in:)`（`CATextLayer` 覆写 `contentsAreFlipped() -> true` 并以 `CTLineGetTypographicBounds` 计算 `yOffset = (bounds.height - ceil(ascent + descent + leading)) / 2` 后调用 `super.draw(in:)`）。裸 `CTLineDraw` 与 `CATextLayer` 存在约 `2.3pt` 纵向差异，Pillow 渲染器亦不能替代真实 CoreText 几何校验。

### 常用 `PingFang SC` 实测光学补偿速查（`@3x` `StringLayer`）

#### iPhone 逗号键（上空心句号圆环 + 下全角逗号 `，`，整组在键内垂直居中）

| 方向 | 行高 `H` | 圆环 `geometry` | 逗号 `text`（regular） | `，` 实测 `(dx, dy)` |
| --- | --- | --- | --- | --- |
| 竖屏 | `54pt`（`keyboardHeight: 216`） | `size: { width: 5.8, height: 5.8 }`, `borderSize: 1.5`, `insets: { bottom: 11.6 }` | `fontSize: 22.5`, `size: { width: 36, height: 44 }`, `insets: { left: 13.67, bottom: 10.61 }` | `(-6.83, +10.67)` |
| 横屏 | `40pt`（`keyboardHeight: 160`） | `size: { width: 5.0, height: 5.0 }`, `borderSize: 1.35`, `insets: { bottom: 9.8 }` | `fontSize: 20`, `size: { width: 36, height: 40 }`, `insets: { left: 12.0, bottom: 11.2 }` | `(-6.00, +10.00)` |

> 若使用 `fontWeight: medium` 或不同字号，需按上述 `StringLayer` 方法重新实测 `(dx, dy, h)` 换算 `insets`。

#### 长按 7 格全角标点（`fontSize: 20`, `regular`, 格子 `size: { width: 36, height: 42 }`）

| 符号 | 实测 `(dx, dy)` | 推荐 `insets`（配合 `size: { width: 36, height: 42 }`） |
| --- | --- | --- |
| `，` | `(-6.00, +10.00)` | `{ left: 12.0, bottom: 20.0 }` |
| `、` | `(-5.00, +9.33)` | `{ left: 10.0, bottom: 18.67 }` |
| `；` | `(-5.00, +4.17)` | `{ left: 10.0, bottom: 8.33 }` |
| `。` | `(-5.00, +9.33)` | `{ left: 10.0, bottom: 18.67 }` |
| `：` | `(-4.83, +2.67)` | `{ left: 9.67, bottom: 5.33 }` |
| `“` / `”` | `(+0.17, -3.83)` | `{ top: 7.67, right: 0.33 }` |

#### 字母键角标 `v` 键顿号 `、`（`fontSize: 9`, `regular`, 目标 `y = 0.2 * H`）

- 实测 `(dx, dy) = (-2.33, +3.00)`，`size: { width: 28, height: 28 }`：
  - 竖屏（`H = 54pt`）：`insets: { left: 4.67, bottom: 38.4 }`
  - 横屏（`H = 40pt`）：`insets: { left: 4.67, bottom: 30.0 }`

## 3. 逗号键长按「月虹」7 格标准

- **固定符号序列（7 格）**：`['，', '、', '；', '。', '：', '“', '”']`。
- **默认高亮格**：正中第 4 格句号 `。`，即 `selected: { row: 0, col: 3 }`。
- **面板定位**：推荐省略 `anchor` 并设 `offset: { x: 0, y: 0 }`（走引擎键上方自动水平防溢出定位）；若沿用显式 `anchor`（如 `anchor: { row: 0, col: 2 }`），须同步配套负向 `offset.y` 将面板抬至按键上方。
- **滑动步进（`moveStep`）**：7 格面板默认高亮 `col: 3` 且 `commaButton` 位于屏幕偏左（`midX ≈ 0.25 * W`），必须显式配置缩小后的水平步进（手机 `36pt` 格宽配 `moveStep: { horizontal: 22, vertical: 45 }`，iPad `40~42pt` 格宽配 `moveStep: { horizontal: 24, vertical: 49 }`），避免手指滑到屏幕最左边缘仍不足 `2.5 * cellStep` 而无法选中最左侧 `，`。
- **格内居中**：7 个格子的 `text` 前景层全部按第 2 节标准配置固定 `size` + 非负 `insets` 光学居中。

## 4. 构建、预览图与校验清单

- **Jsonnet 皮肤**（如 `胭云`、`莫吉托`）：
  1. 修改 `jsonnet/` 源码；
  2. 运行 `make -C Skins/<皮肤名> compile`；
  3. 运行 `python3 Skins/<皮肤名>/scripts/gen_demo.py`（脚本绘制全角中文标点时，须用临时灰度画布 `getbbox()` 取非零像素紧致包围盒居中，勿直接用 `draw.textbbox()`）；
  4. 运行 `make -C Skins/<皮肤名> build` 并将 `Skins/<皮肤名>/build/<皮肤名>.cskin` 同步到 `Skins/build/`。
- **纯 YAML 皮肤**（如 `听雨`、`暮紫玻璃`、`石墨玻璃`）：
  1. 同步维护 `light/` 与 `dark/` 成对 YAML 及 `resources/` 资源（保留原有键序与注释，勿用 `PyYAML.dump` 整文件重排）；
  2. 同步更新 `demo.png` 并目视审查；
  3. 运行 `validate_skin.py`（要求 0 错误、0 警告）并通过 `package_skin.sh Skins/<皮肤名> Skins/build` 重新打包。
- **提交前验收**：
  1. `validate_skin.py` 全部通过（0 错误、0 警告）；
  2. `python3 -m unittest Skins/tests/long_press_test.py Skins/tests/hint_alignment_test.py Skins/tests/backdrop_style_test.py Skins/tests/schema_v2_test.py -v` 全部通过；
  3. 检查 `Skins/build/<皮肤名>.cskin` 不含 `.orig`、`.DS_Store`、`.backdrop_*` 等临时文件，并目视复核 `demo.png`。
