// iPhone 26 键拼音键盘。
//
// 整个键盘由下面几张表描述，加键、改上划符号、调宽度都只动表，不动代码。
local Button = import '../Components/Button.libsonnet';
local FunctionKeys = import '../Components/FunctionKeys.libsonnet';
local Layout = import '../Components/Layout.libsonnet';
local Preedit = import '../Components/Preedit.libsonnet';
local Split = import '../Components/Split.libsonnet';
local Style = import '../Components/Style.libsonnet';
local Theme = import '../Components/Theme.libsonnet';
local Toolbar = import '../Components/Toolbar.libsonnet';
local Metrics = import '../Constants/Metrics.libsonnet';

local sw = Split.iPhoneWidths;

// ===== 表一：字母键与它们的上划符号 =====
// [字母, 上划符号]。上划符号同时是键面右上角的角标与气泡里的上划提示。
local letterRows = [
  [
    ['q', '1'],
    ['w', '2'],
    ['e', '3'],
    ['r', '4'],
    ['t', '5'],
    ['y', '6'],
    ['u', '7'],
    ['i', '8'],
    ['o', '9'],
    ['p', '0'],
  ],

  [
    ['a', '`'],
    ['s', '/'],
    ['d', ':'],
    ['f', ';'],
    ['g', '('],
    ['h', ')'],
    ['j', '~'],
    ['k', '“'],
    ['l', '”'],
  ],

  [
    ['z', '@'],
    ['x', "'"],
    ['c', '#'],
    ['v', '、'],
    ['b', '?'],
    ['n', '!'],
    ['m', '…'],
  ],
];

// ===== 表二：宽度 =====
// 统一按 1125 的虚拟设计宽度分配，一行内所有分子加起来正好是 1125 就铺满；
// 不写 size 的键（空格）自动吃掉剩余宽度。
//   第一行 10 × 112.5                                   = 1125
//   第二行 168.75 + 7 × 112.5 + 168.75                   = 1125
//   第三行 168.75 + 7 × 112.5 + 168.75                   = 1125
//   第四行 225 + 112.5 + 空格 450 + 112.5 + 225          = 1125
local widths = {
  // 第三行的 Shift 与退格：触摸区一直延伸到屏幕边缘，显示区略窄，边缘键更好按
  shift: { size: { width: '168.75/1125' }, bounds: { width: '151/168.75', alignment: 'left' } },
  backspace: { size: { width: '168.75/1125' }, bounds: { width: '151/168.75', alignment: 'right' } },
  // 第四行
  numeric: { size: { width: '225/1125' } },
  comma: { size: { width: '112.5/1125' } },
  asciiMode: { size: { width: '112.5/1125' } },
  enter: { size: { width: '225/1125' } },
  // 第二行不带分号键时只有 9 个键，同样把首尾两键的触摸区延伸到边缘
  homeRowLeftEdge: { size: { width: '168.75/1125' }, bounds: { width: '111/168.75', alignment: 'right' } },
  homeRowRightEdge: { size: { width: '168.75/1125' }, bounds: { width: '111/168.75', alignment: 'left' } },
};

local letterAnchors(addSemicolon) =
  local rowLeftOffset = [0, if addSemicolon then 0 else 0.05, 0.15];
  {
    [letterRows[r][c][0]]: rowLeftOffset[r] + (c + 0.5) / 10
    for r in std.range(0, 2)
    for c in std.range(0, std.length(letterRows[r]) - 1)
  };

local keyName(character) = character + 'Button';

// 全角顿号角标在 PingFang SC 9pt 下偏向左下，用固定 size + insets 视觉归中。
local badgeDesc(swipe, isPortrait) =
  if swipe == '、' then {
    text: swipe,
    size: { width: 28, height: 28 },
    insets: { left: 4.67, bottom: if isPortrait then 38.4 else 30.0 },
  }
  else { text: swipe };

// 一个字母键：主标签 + 角标 + 短按气泡（大写字母，右上角是上划符号）
local letterKey(character, swipe, anchor, extra={}, name=null, isPortrait=true) =
  local upper = std.asciiUpper(character);
  Button.new(if name == null then keyName(character) else name, {
    role: 'letter',
    label: { text: character },
    uppercasedLabel: { text: upper },
    badge: badgeDesc(swipe, isPortrait),
    hint: { label: { text: upper }, swipeUp: { text: swipe } },
    action: { character: character },
    uppercased: { action: { character: upper } },
    swipeUpAction: { character: swipe },
  } + Button.letterLongPress(character, swipe, anchor) + extra);

// 一个标点键：没有大小写，也不弹气泡
local punctuationKey(name, character, swipe, extra={}) =
  Button.new(name, {
    role: 'letter',
    label: { text: character },
    badge: { text: swipe },
    action: { character: character },
    swipeUpAction: { character: swipe },
  } + extra);

// 逗号键长按采用「月虹」7 格标准，默认选中正中「。」（col: 3）。
local commaSymbols = ['，', '、', '；', '。', '：', '“', '”'];

// 逗号键：动作保持英文 ',' / '.' 不变，键面显示上空心句号 + 下中文全角逗号，
// 用固定 size + insets 补偿 CoreText 排版偏移，保证上下同轴且整组垂直居中。
local commaKey(name, isPortrait, extra={}) =
  local ringName = name + 'PeriodRing';
  local labelName = name + 'Label';
  local ring =
    if isPortrait then {
      size: { width: 5.8, height: 5.8 },
      borderSize: 1.5,
      insets: { bottom: 11.6 },
    }
    else {
      size: { width: 5.0, height: 5.0 },
      borderSize: 1.35,
      insets: { bottom: 9.8 },
    };
  local label =
    if isPortrait then {
      text: '，',
      fontSize: 22.5,
      size: { width: 36, height: 44 },
      insets: { left: 13.67, bottom: 10.61 },
    }
    else {
      text: '，',
      fontSize: 20,
      size: { width: 36, height: 40 },
      insets: { left: 12.0, bottom: 11.2 },
    };
  Button.new(name, {
    role: 'letter',
    label: label,
    foregroundStyle: [ringName, labelName],
    action: { character: ',' },
    swipeUpAction: { character: '.' },
    longPress: commaSymbols,
    longPressMoveStep: { horizontal: 22, vertical: 45 },
  } + extra) + {
    [ringName]: Style.geometry(ring + {
      aspectRatio: 1.0,
      cornerRadius: 'half',
      cornerCurve: 'circular',
      normalBorderColor: Theme.ink('letter'),
      highlightBorderColor: Theme.inkPressed('letter'),
    }),
  };

local semicolonName = 'semicolonButton';
local commaName = 'commaButton';
local shiftName = 'shiftButton';
local backspaceName = 'backspaceButton';
local numericName = 'numericButton';
local spaceName = 'spaceButton';
local asciiModeName = 'asciiModeButton';
local enterName = 'enterButton';

// 不带分号键时，第二行首尾两键加宽
local homeRowExtras(addSemicolon) =
  if addSemicolon then {}
  else { a: widths.homeRowLeftEdge, l: widths.homeRowRightEdge };

local letterKeys(addSemicolon, isSplitCapable, isPortrait) =
  local extras = homeRowExtras(addSemicolon);
  local splitOnly(extra) = if isSplitCapable then extra else {};
  Style.merge([
    letterKey(
      entry[0],
      entry[1],
      letterAnchors(addSemicolon)[entry[0]],
      (if std.objectHas(extras, entry[0]) then extras[entry[0]] else {})
      + (
        if r == 1 && entry[0] == 'a' then splitOnly(Split.widthAnchored(sw.side, sw.sideVisibleFraction, 'right'))
        else if r == 1 && entry[0] == 'l' then splitOnly(Split.widthAnchored(sw.side, sw.sideVisibleFraction, 'left'))
        else splitOnly(Split.width(sw.unit))
      ),
      null,
      isPortrait
    )
    for r in std.range(0, std.length(letterRows) - 1)
    for entry in letterRows[r]
  ]);

local keyboardLayout(addSemicolon) = [
  Layout.row([keyName(entry[0]) for entry in letterRows[0]]),
  Layout.row(
    [keyName(entry[0]) for entry in letterRows[1]]
    + (if addSemicolon then [semicolonName] else [])
  ),
  Layout.row([shiftName] + [keyName(entry[0]) for entry in letterRows[2]] + [backspaceName]),
  Layout.row([numericName, commaName, spaceName, asciiModeName, enterName]),
];

// ===== 横屏分体版面 =====
// 三行字母按「偶数个左右对半分、奇数个复制中间那颗字母」分左右两半（与 default /
// hamster / Noctua 的 iPhonePinyin 同一套手法），每行两端各加一颗留白键、中间加一颗
// 中缝键，平时 0 宽，Split 态才撑开。第四行（numeric/逗号/空格/中英切换/enter）另起
// 一份，宽度表见 Components/Split.libsonnet 的 iPhoneWidths 注释。
local padTopLeftName = 'splitPadTopLeftButton';
local padTopRightName = 'splitPadTopRightButton';
local gapTopName = 'splitGapTopButton';
local padHomeLeftName = 'splitPadHomeLeftButton';
local padHomeRightName = 'splitPadHomeRightButton';
local gapHomeName = 'splitGapHomeButton';
local padBottomLeftName = 'splitPadBottomLeftButton';
local padBottomRightName = 'splitPadBottomRightButton';
local gapBottomName = 'splitGapBottomButton';
local padSpaceLeftName = 'splitPadSpaceLeftButton';
local padSpaceRightName = 'splitPadSpaceRightButton';
local gapSpaceName = 'splitGapSpaceButton';
local repeatedName(c) = c + 'SplitButton';
local spaceRightName = 'spaceRightButton';

local landscapeKeyboardLayout = [
  Layout.row(
    [padTopLeftName] + [keyName(entry[0]) for entry in letterRows[0][0:5]]
    + [gapTopName] + [keyName(entry[0]) for entry in letterRows[0][5:10]] + [padTopRightName]
  ),
  Layout.row(
    [padHomeLeftName] + [keyName(entry[0]) for entry in letterRows[1][0:5]]
    + [gapHomeName, repeatedName(letterRows[1][4][0])]
    + [keyName(entry[0]) for entry in letterRows[1][5:9]] + [padHomeRightName]
  ),
  Layout.row(
    [padBottomLeftName, shiftName] + [keyName(entry[0]) for entry in letterRows[2][0:4]]
    + [gapBottomName, repeatedName(letterRows[2][3][0])]
    + [keyName(entry[0]) for entry in letterRows[2][4:7]] + [backspaceName, padBottomRightName]
  ),
  Layout.row([
    padSpaceLeftName, numericName, commaName, spaceName, gapSpaceName, spaceRightName,
    asciiModeName, enterName, padSpaceRightName,
  ]),
];

{
  // isPortrait     竖屏 / 横屏，只影响键盘高度与按键间距
  // addSemicolon   第二行末尾是否加一个分号键（加了以后 a / l 不再加宽）
  //
  // 横屏支持分体（Split）：Shift 键上划进分体，分体态下再上划一次合回来——iPhone
  // 没有 Tab，借给 Shift，因为 Shift 分体后还要用，不能被顶掉（见
  // Components/Split.libsonnet）。竖屏不适配：屏幕太窄，分成两半没有使用价值，
  // 产物与引入分体前逐字节相同。
  new(isPortrait=true, addSemicolon=false)::
    local orientation = if isPortrait then 'portrait' else 'landscape';
    local insets = Metrics.keyInsets.iPhone[orientation];
    // 分体版面（landscapeKeyboardLayout）没有给分号键留位置，addSemicolon=true 时
    // 干脆不进分体态，退回普通横屏版面——总比分体后分号键静默消失要安全。
    // 默认 addSemicolon=false，这条限制在默认配置下不生效。
    local isSplitCapable = !isPortrait && !addSemicolon;
    local splitOnly(extra) = if isSplitCapable then extra else {};

    Style.merge([
      Preedit.new(),
      Toolbar.new(supportsSplit=isSplitCapable),
      Theme.shared(insets, Metrics.keyboardHeight.iPhone[orientation]),
      splitOnly(Split.shared),
      {
        keyboardHeight: Metrics.keyboardHeight.iPhone[orientation],
        keyboardStyle: { backgroundStyle: Theme.keyboardBackgroundName },
        keyboardLayout: if isSplitCapable then landscapeKeyboardLayout else keyboardLayout(addSemicolon),
      },
      letterKeys(addSemicolon, isSplitCapable, isPortrait),
      if addSemicolon then punctuationKey(semicolonName, ';', ':', {
        longPress: [';', ':'], longPressAnchor: 0.95,
      }) else {},
      commaKey(commaName, isPortrait, widths.comma + splitOnly(Split.width(sw.smallKey))),
      FunctionKeys.shift(
        shiftName,
        widths.shift
        + splitOnly(Split.widthAnchored(sw.side, sw.sideVisibleFraction, 'left') + Split.enterSplitGesture)
      ),
      FunctionKeys.backspace(
        backspaceName,
        widths.backspace + splitOnly(Split.widthAnchored(sw.side, sw.sideVisibleFraction, 'right'))
      ),
      FunctionKeys.numeric(numericName, widths.numeric + splitOnly(Split.width(sw.keyboardType))),
      FunctionKeys.space(spaceName, splitOnly(Split.width(sw.space))),
      FunctionKeys.asciiMode(asciiModeName, widths.asciiMode + splitOnly(Split.width(sw.smallKey))),
      FunctionKeys.enter(enterName, widths.enter + splitOnly(Split.width(sw.keyboardType))),
    ] + (
      if !isSplitCapable then [] else [
        // ===== 只在横屏出现的新键：两端留白、中缝、右半空格、重复字母 =====
        Split.spacer(padTopLeftName, sw.margin),
        Split.spacer(padTopRightName, sw.margin),
        Split.spacer(gapTopName, sw.gap),
        Split.spacer(padHomeLeftName, sw.margin),
        Split.spacer(padHomeRightName, sw.margin),
        Split.spacer(gapHomeName, sw.bottomGap),
        Split.spacer(padBottomLeftName, sw.margin),
        Split.spacer(padBottomRightName, sw.margin),
        Split.spacer(gapBottomName, sw.bottomGap),
        Split.spacer(padSpaceLeftName, sw.margin),
        Split.spacer(padSpaceRightName, sw.margin),
        Split.spacer(gapSpaceName, sw.gap),
        letterKey(
          letterRows[1][4][0], letterRows[1][4][1], letterAnchors(addSemicolon)[letterRows[1][4][0]],
          { size: { width: 0 } } + Split.width(sw.unit), repeatedName(letterRows[1][4][0]), false
        ),
        letterKey(
          letterRows[2][3][0], letterRows[2][3][1], letterAnchors(addSemicolon)[letterRows[2][3][0]],
          { size: { width: 0 } } + Split.width(sw.unit), repeatedName(letterRows[2][3][0]), false
        ),
        FunctionKeys.space(spaceRightName, { size: { width: 0 } } + Split.width(sw.space)),
      ]
    )),
}
