# Macintosh

![Macintosh 皮肤预览](./demo.png)

一款致敬 macOS Sequoia 经典 **Macintosh** 动态壁纸、基于元书输入法（Hamster3）内置 `backdropStyle.theme: macintosh` 打造的 Schema v2 键盘皮肤，深度适配 iOS 26+ 系统顶部连续圆角与 Liquid Glass 容壳，完整支持 iPhone / iPad 竖屏、横屏、分体与浮动键盘，并提供浅色（1984 经典光谱）与深色（夜幕霓虹光谱）双外观。

## 设计亮点

- **原生级 macOS Macintosh 动态光谱与 5 幕微距像素剧场（零离屏渲染、总位图 `< 0.90 MB`）**：
  - **8 色 1984 Apple 闭环光谱 + iOS 26+ 17 点 $C^2$ 无缝顶部大气渐隐**：浅色模式流畅循环草木绿、麦金黄、复古橙、珊瑚红、兰花粉、紫罗兰、钴蓝与青碧 8 段明亮光谱；深色模式采用同色系夜幕霓虹调校。顶缘按画布高度自适应约 `134 pt` 的 17 点同色相五次 `smootherstep`（`6u⁵ - 15u⁴ + 10u³`）纯 Alpha 大气渐隐（`0..25 pt` 顶冠保持 `< 2.5%` 液态玻璃通透感，候选栏呈轻盈薄雾，中段过渡自然隐入首两排键帽后方，彻底消除圆角割裂与马赫带横纹）。
  - **精致比例 `Chicago 12pt` 字库与高精像素格**：内建完整 ASCII `Chicago 12pt` 像素字体，采用紧凑克制的像素比例悬浮于中下部按键间隙后方（支持通过 `iconScale: 0.4~1.5` 自由微调），每颗像素保留独立网格间隙与 45° 预烘焙软投影。
  - **5 幕 `-14°` 倾斜经典场景多轮自动混排巡航**：涵盖 `boot`（半调棋盘格桌面 + `?` 软盘翻转 Happy Mac）、`welcome`（双线框 `Welcome to Macintosh.` 对话框）、`calculator`（`Calculator 1984`）、`controlPanel`（System 1 控制面板与活动音量滑块）与 `icons`（Susan Kare 经典图标拼贴）。默认开启 `shufflesScenes: true`：连续观看每轮自动切换异序排列且绝不相邻重复，每次收起重新呼出键盘自动轮换全新顺序与图标排布。
- **全透明顶栏与高可读雾透雕塑键帽**：
  - **预编辑区、工具栏与横向候选栏全透底**：三区域统一使用 `transparentBg`，在 `preediting` 输入态不再出现白色遮挡条，底层动态光谱与像素巡航完整透出；首选候选字以柔和雾透圆角胶囊高亮，候选筛选面板同步透底，工具栏「菜单（`⌘`） / 收起」采用雾透胶囊按键。
  - **浅色（Platinum-Ivory 雾透象牙）与深色（Obsidian-Nocturne 烟熏曜石）双键帽**：高对比字符与角标配护边单层微影，在全光谱流转下均锐利易读；所有键帽采用 `8.5 pt` 连续圆角与 `underEdge` 零内影底缘落影，点按气泡与长按符号网格启用瞬态原生毛玻璃（`thinLight` / `thinDark`）。
- **完整手势与全角中文标点光学居中**：
  - 26 字母键支持数字与常用符号上滑、长按 3 格大小写与角标快选；
  - 句逗键显示矢量空心句号圆环与全角逗号 `，`（点击输入 `,`、上滑 `.`），长按弹出 7 格常用中文标点网格（`，、；。：“”`，默认高亮正中句号 `。` 并经 CoreText 精确光学居中）；
  - 空格上滑次选上屏与预编辑「选定」、中英键随 `ascii_mode` 切换与预编辑「次」、回车强调态点亮经典苹果蓝并支持空框自动禁用（`returnKeyEnabled: false`）。

## 自定义背景显示内容

内置 `backdropStyle.macintosh` 支持按需定制轮播场景、对话框像素文本、自定义图片资源或内联 ASCII 像素画（均为可选字段，省略时自动播放内置 5 幕经典场景）：

```yaml
backdropStyle:
  theme: macintosh
  preferredFPS: 30
  pauseInLowPowerMode: true
  macintosh:
    preset: spectrum1984
    motion: glide
    density: balanced
    iconScale: 0.92     # 像素缩放倍率（支持 0.4 ~ 1.5）
    speed: 1.0
    showsScanlines: false
    shufflesScenes: true # 默认开启多轮异序自动混排与重呼键盘轮换；设为 false 可锁定固定顺序
    # 1. 指定播放场景及顺序（可选：boot / welcome / calculator / controlPanel / icons / custom）
    scenes: [welcome, calculator, custom]
    # 2. 自定义 welcome 经典对话框中的 Chicago 12pt ASCII 像素文本（最多 48 字符）
    text: "Hello, Hamster3!"
    # 3. 载入当前外观 resources/ 下的自定义像素图/徽标（自动量化为 1-bit 像素格与 45° 软影，最多 8 张）
    files:
      - my_logo.png
    # 4. 直接内联 ASCII 像素点阵（# 实心、+ 半调、: 微点、. 空白，最多 12 组，每组 <= 56x96）
    patterns:
      - - "..##..##.."
        - ".########."
        - ".########."
        - "..######.."
        - "...####..."
        - "....##...."
```

## 安装与使用

将 `Macintosh.cskin` 传到 iPhone 或 iPad，选择用**元书输入法**打开即可导入并启用。
