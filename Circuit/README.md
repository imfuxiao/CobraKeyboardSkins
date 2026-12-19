# Circuit

![Circuit 皮肤预览](./demo.png)

一款融合 **3D 阶梯 Apple ` A20` 发光芯片、硅晶圆马赛克主板、炽亮彗星头脉冲与级联过孔矩阵**动态视觉、基于元书输入法（Hamster3）内置 `backdropStyle.theme: circuit` 打造的 Schema v2 键盘皮肤，深度适配 iOS 26+ 系统顶部连续圆角与 Liquid Glass 容壳，完整支持 iPhone / iPad 竖屏、横屏、分体与浮动键盘，提供浅色与深色双外观及工具栏一键三档配色循环切换。

## 设计亮点

- **3D 阶梯 Apple ` A20` 芯片与彗星流光主板（零离屏渲染、全部精灵仅 `~230 KB`）**：
  - **离线烘焙 `240×240` 8-bit sRGB 3D 阶梯 ` A20` 封装精灵**：外层方形载板基座 + 内凹引脚沟槽与四边 **44 颗明亮发光圆形引脚触点** + 3D 倒角斜切凸起深暗曜石硅晶顶盖 + 单行大号高对比三层激光蚀刻 **` A20`** 丝印（主题色辉光 + 360° 深黑描边 + 零模糊纯白字芯，精准落位于第 2/3 排按键水平间隙，支持通过 `chipText` 替换为任意芯片型号如 `" M5"`、`"A20 PRO"`，或设置 `showsChip: false` 切换纯 PCB 双腔体走线），搭配 `4.8s` 顶光微幅呼吸与零位图径向中心聚光。
  - **硅晶圆几何马赛克底板 + 物理等比 `0° / 45° / 90°` 平行放射总线**：底层矢量绘制多尺度微凹几何方格晶圆纹理与副主板微缩暗线；主铜箔走线按严格等比网格（`stepX == stepY`）从芯片四边成簇平行扇出并保持精确 `45°` 折角与正圆焊盘。
  - **弧长严格同步的炽亮彗星头脉冲 + 周界双色霓虹信标 + 级联过孔列阵**：每条流光脉冲均配备 `24×24` 8bpc 炽亮彗星光头与双层发光拖尾；芯片四角与外周常驻 6 颗柔和呼吸的双色霓虹信标光球（暖红/橙主色自动配对霓虹品红 `#FF2E9C` 信标与穿插脉冲，亦可经 `accentColor` 手动指定）；左右两翼与上下走廊挂载 7 组 `CAReplicatorLayer`（`4~6` 孔）空心圆环过孔列阵顺序级联点亮。
  - **iOS 26+ 17 点 $C^2$ 无缝顶部大气渐隐底幕**：底幕按画布高度自适应约 `134 pt` 的 17 点恒定 RGB 五次 `smootherstep`（`6u⁵ - 15u⁴ + 10u³`）纯 Alpha 大气渐隐，`0..25 pt` 顶冠保持 `< 2.5%` 液态玻璃通透感，消除圆角割裂与横纹。
- **工具栏一键三档配色瞬时循环（赛博青 ↔ 熔岩赤金 ↔ 银白硅晶）**：
  - 点击工具栏右侧配色切换胶囊键（默认 `bolt.horizontal.circle`，熔岩档切换 `flame.circle.fill`，银白档切换 `bolt.horizontal.circle.fill`），无需换肤即可通过 `backdropStyle.states` 与共用子层 `states` 在三套风格间 `0 ms` 原地循环切换：
    1. **赛博青晶（Cyber Cyan A20）**：电光青黑 PCB + 青碧总线 + 级联青色过孔；
    2. **熔岩赤金（Magma Core A20）**：深褐赤金晶圆底板 + 炽橙金彗星流光 + 霓虹品红周界光球与 3D 珊瑚红 ` A20` 芯片；
    3. **银白硅晶（Silicon Mono A20）**：纯净黑白银灰极简硅晶与铂金流光脉冲。
- **全透明顶栏、磨砂护字玻璃键帽与全角标点光学居中**：
  - 预编辑区、工具栏与横向候选栏统一使用 `transparentBg` 全透底，候选筛选面板同步透底；
  - 句逗键显示矢量空心句号圆环与全角逗号 `，`（点击 `,`、上滑 `.`），长按弹出 7 格中文标点网格（`，、；。：“”`，默认高亮正中句号 `。` 并经 CoreText 精确光学居中）；回车支持空框自动禁用（`returnKeyEnabled: false`）。

## 自定义背景显示内容

内置 `backdropStyle.circuit` 支持按需定制芯片丝印文字、芯片开关、主色/副色、走线密度、脉冲长度、速度与随机拓扑种子：

```yaml
backdropStyle:
  theme: circuit
  preferredFPS: 30
  pauseInLowPowerMode: true
  circuit:
    preset: cyberCyan          # 可选：cyberCyan / blackGold / classicGreen / crimsonCore / minimalSilver
    color: '#1CE8FF'           # 可选：脉冲、过孔与芯片辉光主色（覆盖 preset）
    traceColor: '#166E8288'    # 可选：静态铜箔走线色（省略时取主色 28% 透明度）
    backgroundColor: '#11161A' # 可选：底幕色（自动应用 17 点 C² 顶部大气渐隐）
    density: standard          # 可选：minimal / standard / dense
    pulseLength: 0.16          # 脉冲长度系数（0.08 ~ 0.35）
    speed: 1.0                 # 脉冲与级联波速度倍率（0.0 ~ 3.0，0 为静态冻结）
    seed: 2026                 # 拓扑随机种子（换数字即生成全新无交叉主板布线）
    # 可选扩展字段：
    # accentColor: '#FF2E9C'   # 可选：穿插彗星头与周界信标副色（省略时按主色自动推导）
    # showsChip: true          # 默认 true 显示中央 3D 发光芯片；设为 false 切换纯全幅双腔体 PCB
    # chipText: ' A20'        # 自定义中央芯片丝印（上限 16 字符，省略默认显示  A20）
```

## 安装与使用

将 `Circuit.cskin` 传到 iPhone 或 iPad，选择用**元书输入法**打开即可导入并启用。
