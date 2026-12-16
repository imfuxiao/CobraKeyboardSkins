// iPad 拼音键盘：五行全键盘布局，键面是「上标 + 下标」双行。
//
// 与 iPhone 版的区别只在这个文件里：更多的行、双标签、以及 Tab / 地球键等 iPad 专属键。
// 配色、按键构造、候选栏全部复用 Components/ 下的同一套。
//
// 这一页任何方向都支持分体（Split）：Tab 键上划进分体，分体态下再上划一次合回来
// （同一个手势，见 Components/Split.libsonnet 开头的说明）。iPad 屏宽足够，两个方向
// 都值得分体，不像 iPhone 只有横屏。
local Button = import '../Components/Button.libsonnet';
local FunctionKeys = import '../Components/FunctionKeys.libsonnet';
local Layout = import '../Components/Layout.libsonnet';
local Preedit = import '../Components/Preedit.libsonnet';
local Split = import '../Components/Split.libsonnet';
local Style = import '../Components/Style.libsonnet';
local Theme = import '../Components/Theme.libsonnet';
local Toolbar = import '../Components/Toolbar.libsonnet';
local Fonts = import '../Constants/Fonts.libsonnet';
local Metrics = import '../Constants/Metrics.libsonnet';

local sw = Split.iPadWidths;

// ===== 表一：双标签键 =====
// [样式名前缀, 下排字符（直接点）, 上排字符（Shift 或上划）]
local numberRow = [
  ['grave', '`', '~'],
  ['one', '1', '!'],
  ['two', '2', '@'],
  ['three', '3', '#'],
  ['four', '4', '$'],
  ['five', '5', '%'],
  ['six', '6', '^'],
  ['seven', '7', '&'],
  ['eight', '8', '*'],
  ['nine', '9', '('],
  ['zero', '0', ')'],
  ['hyphen', '-', '_'],
  ['equal', '=', '+'],
];

local topPunctuation = [
  ['bracketLeft', '【', '「'],
  ['bracketRight', '】', '」'],
  ['ideographicComma', '、', '|'],
];

local homePunctuation = [
  ['semicolon', '；', '：'],
  ['quote', '‘', '“'],
];

local bottomPunctuation = [
  ['comma', '，', '《'],
  ['period', '。', '》'],
  ['slash', '/', '？'],
];

// ===== 表二：字母 =====
local letterRows = [
  'qwertyuiop',
  'asdfghjkl',
  'zxcvbnm',
];

// ===== 表三：宽度（分母 16，每行加起来正好 16）=====
local widths = {
  normal: { size: { width: '1.1/16' } },
  backspace: { size: { width: '1.7/16' } },
  tab: { size: { width: '1.7/16' } },
  asciiMode: { size: { width: '3.9/32' } },
  enter: { size: { width: '3.9/32' } },
  shift: { size: { width: '2.5/16' } },
  bottom: { size: { width: '1.65/16' } },
};

// 第一行比其余行矮，单独给一个只用来取高度的样式
local firstRowStyleName = 'firstRow';
local firstRowHeight = { portrait: 55, landscape: 70 };

// 双标签的上下位置：0 是键面顶边，1 是底边
local upperLabel = { fontSize: Fonts.iPadDoubleLabel, center: { y: 0.32 } };
local lowerLabel = { fontSize: Fonts.iPadDoubleLabel, center: { y: 0.68 } };

// 中文全角标点双标签键（15pt regular，36×36 框）：
// 用固定 size + insets 补偿 CoreText 全角排版偏移，保证上下同轴且整组垂直居中（与键高无关）。
local cjkDualSize = { fontSize: Fonts.iPadDoubleLabel, size: { width: 36, height: 36 } };
local cjkDualOptical = {
  portrait: {
    bracketLeft: { upper: { bottom: 19.0, right: 8.33 }, lower: { top: 17.67, right: 8.0 } },
    bracketRight: { upper: { left: 9.67, bottom: 28.33 }, lower: { top: 17.67, left: 9.67 } },
    ideographicComma: { upper: { left: 0.33, bottom: 16.0 }, lower: { top: 12.0, left: 8.0 } },
    semicolon: { upper: { left: 8.33, bottom: 19.33 }, lower: { top: 14.0, left: 8.0 } },
    quote: { upper: { bottom: 7.67, right: 0.33 }, lower: { top: 19.67 } },
    comma: { upper: { bottom: 14.33, right: 6.33 }, lower: { top: 11.0, left: 10.0 } },
    period: { upper: { left: 8.0, bottom: 13.67 }, lower: { top: 12.33, left: 8.33 } },
    slash: { upper: { left: 8.0, bottom: 23.33 }, lower: { top: 17.33, left: 0.33 } },
  },
  landscape: {
    bracketLeft: { upper: { bottom: 22.0, right: 8.33 }, lower: { top: 20.67, right: 8.0 } },
    bracketRight: { upper: { left: 9.67, bottom: 31.33 }, lower: { top: 20.67, left: 9.67 } },
    ideographicComma: { upper: { left: 0.33, bottom: 19.0 }, lower: { top: 15.0, left: 8.0 } },
    semicolon: { upper: { left: 8.33, bottom: 22.33 }, lower: { top: 17.0, left: 8.0 } },
    quote: { upper: { bottom: 10.67, right: 0.33 }, lower: { top: 22.67 } },
    comma: { upper: { bottom: 17.33, right: 6.33 }, lower: { top: 14.0, left: 10.0 } },
    period: { upper: { left: 8.0, bottom: 16.67 }, lower: { top: 15.33, left: 8.33 } },
    slash: { upper: { left: 8.0, bottom: 26.33 }, lower: { top: 20.33, left: 0.33 } },
  },
};

local keyName(prefix) = prefix + 'Button';

// 双标签键：点出下排字符，Shift 或上划出上排字符
// extra 合进 Button.new 的 opts（而不是加在返回的整份样式片段外面），
// 这样 Split 覆盖块才会落在按键节点本层，不会在根节点凭空多出一个 `split` 键。
local dualKey(entry, extra={}, opticalMap=null) =
  local prefix = entry[0];
  local name = keyName(prefix);
  local lower = entry[1];
  local upper = entry[2];
  local hasOptical = opticalMap != null && std.objectHas(opticalMap, prefix);
  local loStyle =
    if hasOptical then cjkDualSize + { insets: opticalMap[prefix].lower }
    else lowerLabel;
  local hiStyle =
    if hasOptical then cjkDualSize + { insets: opticalMap[prefix].upper }
    else upperLabel;
  Button.new(name, {
    role: 'letter',
    label: { text: lower } + loStyle,
    secondaryLabel: { text: upper } + hiStyle,
    action: { character: lower },
    uppercased: { action: { character: upper } },
    swipeUpAction: { character: upper },
  } + widths.normal + extra);

// 字母键：单标签居中，短按弹大写气泡
local letterKey(character, extra={}) =
  local upper = std.asciiUpper(character);
  Button.new(keyName(character), {
    role: 'letter',
    label: { text: character },
    uppercasedLabel: { text: upper },
    hint: { label: { text: upper } },
    action: { character: character },
    uppercased: { action: { character: upper } },
  } + widths.normal + extra);

local tabName = 'tabButton';
local backspaceName = 'backspaceButton';
local asciiModeName = 'asciiModeButton';
local enterName = 'enterButton';
local leftShiftName = 'leftShiftButton';
local rightShiftName = 'rightShiftButton';
local globeName = 'globeButton';
local numericLeftName = 'numericButton';
local numericRightName = 'numericRightButton';
local spaceName = 'spaceButton';
local dismissName = 'dismissButton';

local names(table) = [keyName(entry[0]) for entry in table];
local letterNames(row) = [keyName(c) for c in std.stringChars(row)];

// ===== 分体版面要用到的新键 =====
// 数字行分体态整行压成 0 高，与它一起消失的 backspace 靠第四行补一颗 backspaceRight；
// 第三行原本的 enter 分体态隐藏，靠第五行补一颗 enterRight——两处都是「原键隐藏、
// 别处补一颗」的同一手法，具体数值见 Components/Split.libsonnet 的 iPadWidths 注释。
local gapTopName = 'splitGapTopButton';
local padTopName = 'splitPadTopButton';
local padHomeLeftName = 'splitPadHomeLeftButton';
local gapHomeName = 'splitGapHomeButton';
local padHomeRightName = 'splitPadHomeRightButton';
local padBottomLeftName = 'splitPadBottomLeftButton';
local gapBottomName = 'splitGapBottomButton';
local padBottomRightName = 'splitPadBottomRightButton';
local gapSpaceName = 'splitGapSpaceButton';
local backspaceRightName = 'backspaceRightButton';
local spaceRightName = 'spaceRightButton';
local enterRightName = 'enterRightButton';
local repeatedName(c) = c + 'SplitButton';

local keyboardLayout = [
  // 第一行（数字行）在分体态下高度为 0，整行连同键一起消失，不必写中缝
  Layout.row(names(numberRow) + [backspaceName], firstRowStyleName),
  Layout.row(
    [tabName] + letterNames('qwert') + [gapTopName] + letterNames('yuiop')
    + names(topPunctuation) + [padTopName]
  ),
  Layout.row(
    [asciiModeName, padHomeLeftName] + letterNames('asdfg') + [gapHomeName, repeatedName('g')]
    + letterNames('hjkl') + names(homePunctuation) + [enterName, padHomeRightName]
  ),
  Layout.row(
    [padBottomLeftName, leftShiftName] + letterNames('zxcv') + [gapBottomName, repeatedName('v')]
    + letterNames('bnm') + names(bottomPunctuation) + [backspaceRightName, rightShiftName, padBottomRightName]
  ),
  Layout.row([globeName, numericLeftName, spaceName, gapSpaceName, spaceRightName, enterRightName, numericRightName, dismissName]),
];

local dualKeysOf(table, extra={}, opticalMap=null) = Style.merge([dualKey(entry, extra, opticalMap) for entry in table]);
local letterKeysOf(row) = Style.merge([letterKey(c, Split.width(sw.unit)) for c in std.stringChars(row)]);
local repeatedLetterKey(character) =
  Button.new(repeatedName(character), {
    role: 'letter',
    label: { text: character },
    uppercasedLabel: { text: std.asciiUpper(character) },
    hint: { label: { text: std.asciiUpper(character) } },
    action: { character: character },
    uppercased: { action: { character: std.asciiUpper(character) } },
    size: { width: 0 },
  } + Split.width(sw.unit));

{
  new(isPortrait=false)::
    local orientation = if isPortrait then 'portrait' else 'landscape';
    local insets = Metrics.keyInsets.iPad[orientation];

    Style.merge([
      // iPad 屏宽富余，预编辑区与候选栏两侧留白，视线不用扫过整个屏幕
      Preedit.new(Metrics.iPadSideInsets),
      Toolbar.new(Metrics.iPadSideInsets, supportsSplit=true),
      Theme.shared(insets, Metrics.keyboardHeight.iPad[orientation]),
      Split.shared,
      {
        keyboardHeight: Metrics.keyboardHeight.iPad[orientation],
        keyboardStyle: { backgroundStyle: Theme.keyboardBackgroundName },
        keyboardLayout: keyboardLayout,
        // 分体态下这一行压成 0 高，整行的键不建图层，下面四行分掉整块高度
        [firstRowStyleName]: {
          size: { height: firstRowHeight[orientation] },
          split: { size: { height: 0 } },
        },
      },
      // ===== 第一行：数字与符号。分体态整行消失，不必写 split =====
      dualKeysOf(numberRow),
      // ===== 标点：分体态下让位给中缝 =====
      dualKeysOf(topPunctuation, Split.hidden, cjkDualOptical[orientation]),
      dualKeysOf(homePunctuation, Split.hidden, cjkDualOptical[orientation]),
      dualKeysOf(bottomPunctuation, Split.hidden, cjkDualOptical[orientation]),
      // ===== 字母 =====
      letterKeysOf(letterRows[0]),
      letterKeysOf(letterRows[1]),
      letterKeysOf(letterRows[2]),
      repeatedLetterKey('g'),
      repeatedLetterKey('v'),
      // ===== 行首行尾的功能键 =====
      FunctionKeys.tab(tabName, widths.tab + Split.width(sw.tab) + Split.enterSplitGesture),
      // 原本挂在第一行的 backspace 随第一行一起消失，第四行补一颗 backspaceRight
      FunctionKeys.backspace(backspaceName, widths.backspace + Split.hidden),
      FunctionKeys.backspace(backspaceRightName, { size: { width: 0 } } + Split.width(sw.backspace)),
      FunctionKeys.asciiMode(asciiModeName, widths.asciiMode + Split.hidden),
      // 原本挂在第三行的 enter 分体态隐藏，第五行补一颗 enterRight
      FunctionKeys.enter(enterName, widths.enter + Split.hidden),
      FunctionKeys.enter(enterRightName, { size: { width: 0 } } + Split.width(sw.enter)),
      FunctionKeys.shift(leftShiftName, widths.shift + Split.width(sw.shift)),
      FunctionKeys.shift(rightShiftName, widths.shift + Split.hidden),
      FunctionKeys.nextKeyboard(globeName, widths.bottom + Split.width(sw.globe)),
      FunctionKeys.numeric(numericLeftName, widths.bottom + Split.width(sw.keyboardType)),
      FunctionKeys.numeric(numericRightName, widths.bottom + Split.hidden),
      FunctionKeys.space(spaceName, Split.width(sw.space)),
      FunctionKeys.space(spaceRightName, { size: { width: 0 } } + Split.width(sw.space)),
      FunctionKeys.dismiss(dismissName, widths.bottom + Split.width(sw.dismiss)),
      // ===== 中缝与两侧留白 =====
      Split.spacer(gapTopName, sw.gapTop),
      Split.spacer(padTopName, sw.pad),
      Split.spacer(padHomeLeftName, sw.padHome),
      Split.spacer(gapHomeName, sw.gapHome),
      Split.spacer(padHomeRightName, sw.padHome),
      Split.spacer(padBottomLeftName, sw.pad),
      Split.spacer(gapBottomName, sw.gapBottom),
      Split.spacer(padBottomRightName, sw.pad),
      Split.spacer(gapSpaceName, sw.gapSpace),
    ]),
}
