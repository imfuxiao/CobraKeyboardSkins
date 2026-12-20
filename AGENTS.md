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
  - **iOS 26+ `zh-Hans` 半宽标点压缩陷阱**：在简体中文系统（`zh-Hans`）下，`.PingFangUIDisplaySC` / `.PingFangUITextSC` 会对独立全角中文标点自动施加半宽排版压缩（例如 `22.5pt` 的 `，` 在 `en` 下 advance ≈ `21.4pt`、`dx ≈ -7.0pt`，而在 `zh-Hans` 下 advance 缩半为 `10.85pt`、`dx ≈ -1.67pt`）；`xcrun simctl spawn` 默认以 `en` 运行，直接套用默认 locale 测出的大 `left` 补偿会在真实简体中文设备上将逗号向右推偏约 `5.3pt`（繁体 `zh-Hant` 下 `.PingFangUIDisplayTC` 还会改变逗号纵置基线）。因此实测全角中文标点偏移时必须显式传入 `-AppleLanguages "(zh-Hans)"`；对于已包含精灵图集的皮肤，建议左下角双符号逗号键直接采用第 1 节的同轴居中 `fileImage` 切片（如 `comma_period` / `comma_period_hi`），彻底脱离系统语言与字体差异。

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

## 4. iOS 26+ 系统键盘顶部圆角与候选栏透底规范

iOS 26+ 宿主为第三方键盘容器强制施加顶部连续圆角（顶冠约 `17~25 pt`）与 Liquid Glass 容壳，而扩展内的 `KeyboardView`、`KeyboardBackdropView` 为严格保持零离屏渲染均维持直角（`cornerRadius == 0`）。此外，当用户启用「内嵌输入」时 `preeditHeight = 0`，`toolbarStyle`、`horizontalCandidatesStyle` 与 `CandidateFilterPanel` 会直接顶格紧贴容器最顶端 `y = 0`。设计带 `backdropStyle` 或顶部背景色的皮肤时，必须遵守以下规则：

- **顶栏三区域透底铁律（动态/全幅背景皮肤）**：
  - `preeditStyle`、`toolbarStyle`、`horizontalCandidatesStyle` 的 `backgroundStyle` 必须统一指向 `transparentBg`（使用 `#RRGGBB01` 低 Alpha 哑色，严禁 `#00000000` 以防命中穿透）。
  - 严禁在 `horizontalCandidatesStyle` 或 `preeditStyle` 上铺设不透明或半不透明白底/深底遮罩条（例如 `candidateBarBg`、`preeditVeilBg`）：否则在 `preediting` 输入态会直接遮挡底层 `backdropStyle` 动画，并在 iOS 26+ 顶部左右圆角处暴露直角切边与视觉割裂。
  - 候选字在动态背景上的可读性应通过高对比文字色，配合 `candidateCellStyle` 的柔和半透圆角胶囊高亮（`preferredBackgroundColor`、`highlightBackgroundColor`）解决，而非整栏盖白底。
- **候选筛选面板同步透底**：动态/透底背景皮肤中的 `candidateFilterPanelStyle` 应省略顶层 `backgroundColor`（引擎默认回退 `Colors.touchedColor`），仅在选中项、按压项与分组胶囊上使用半透底色，避免展开筛选面板时在 `y = 0` 盖出直角实底。
- **全幅动态/图片背景顶边渐隐规范**：
  - `staticImage` 全幅底图皮肤：设置 `topEdgeFadeHeight: 0.20~0.25`（离线 `smoothstep(t^1.35)` 纯 Alpha 羽化）；可按需叠加 `overlayColor`（仅在存在 `staticImage` 时由 `KeyboardBackdropView` 同步顶边羽化）。
  - 纯程序化动态背景皮肤（无 `staticImage`）：**必须省略 `overlayColor`**（`overlayLayer` 在无静态底图时不做顶边羽化，会直接露出顶边直角）。若动态主题自绘铺满顶缘的高饱和均匀色场（如 `macintosh`），仅在 `~64 pt`（候选栏与首排键交界）做低分段三次 `smoothstep` 仍会产生二阶导数马赫带横纹与饱和度断层——必须在保持 RGB 色相恒定的前提下，将纯 Alpha 大气渐隐延伸至首两排键帽后方（约 `134 pt`，即 `fadeEnd = min(0.56, max(0.26, 134 / H))`），配置 `>= 15` 个采样点的 $C^2$ 连续五次 `smootherstep`（`6u⁵ - 15u⁴ + 10u³`，首尾一二阶导数均归零，确保 `0..25 pt` 顶冠 Alpha `< 2.5%`、中段过渡自然隐入磨砂键帽下方），并在顶部薄雾区延迟深色润色层介入；同时前景不透明像素/精灵/粒子重心锚定中下部按键区并避让 `y < 24~28 pt` 的系统圆角冠部。
- **实色区域皮肤顶边过渡**：不依赖全幅 `backdropStyle` 的实色区域皮肤（参考 `胭云`），统一采用 3 段式无缝过渡：`preedit` 极淡（`#RRGGBB03`）+ `toolbar` 5 段 `smoothstep`（位置 `0.00 / 0.25 / 0.50 / 0.75 / 1.00`）+ `keyboard` 实色衔接。

## 5. 构建、预览图与校验清单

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
