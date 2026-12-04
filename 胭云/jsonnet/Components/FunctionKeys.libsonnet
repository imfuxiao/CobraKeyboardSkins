// 功能键 —— 每个功能键的「外观 + 动作 + 状态覆盖」都收在自己的一个函数里。
//
// 所有函数都接受 name 与 opts：
//   name  按键名（iPad 左右各有一个 Shift，所以名字由调用方给）
//   opts  额外写进按键节点的 Key，通常只有 size / bounds
local Fonts = import '../Constants/Fonts.libsonnet';
local Button = import 'Button.libsonnet';
local Theme = import 'Theme.libsonnet';

// 回车键随系统 returnKeyType 换色：普通场景用珊瑚，「前往 / 下一项 / 发送 / 完成」用深胭脂。
local accentReturnKeyTypes = [1, 4, 7, 9, 10];

local iconLabel(systemImageName) = { systemImageName: systemImageName };
local textLabel(text) = { text: text, fontSize: Fonts.keyText };
local mergeOpts(base, opts) =
  base + opts + (
    if std.objectHas(base, 'preediting') && std.objectHas(opts, 'preediting')
    then { preediting: base.preediting + opts.preediting }
    else {}
  );

{
  // 上档键：常态 shift，大写 shift.fill，大写锁定 capslock.fill；
  // 有预编辑文本时变成 Esc（重输），上下划发 Tab。
  shift(name, opts={}):: Button.new(name, mergeOpts({
    role: 'shift',
    label: iconLabel('shift'),
    uppercasedLabel: iconLabel('shift.fill'),
    capsLockedLabel: iconLabel('capslock.fill'),
    action: 'shift',
    swipeUpAction: { sendKeys: 'Tab' },
    swipeDownAction: { sendKeys: 'Tab' },
    preediting: {
      foregroundStyle: name + 'EscLabel',
      action: { shortcut: '#重输' },
    },
  }, opts)) + {
    [name + 'EscLabel']: Button.paint(textLabel('Esc'), Button.roleTint('shift'), Fonts.keyText),
  },

  backspace(name, opts={}):: Button.new(name, {
    role: 'backspace',
    label: { systemImageName: 'delete.left', highlightSystemImageName: 'delete.left.fill' },
    action: 'backspace',
    repeatAction: 'backspace',
  } + opts),

  // 回车键：底色与文案都跟着 returnKeyType 走。
  // 常态用珊瑚，命中 accentReturnKeyTypes 时切为深胭脂；空框自动禁用时退回暖雾灰粉。
  enter(name, opts={})::
    Button.new(name, {
      role: 'enter',
      label: textLabel('$returnKeyType'),
      action: 'enter',
      swipeUpAction: { symbol: '\r\n' },  // 上划换行
      states: [
        {
          when: { returnKeyType: accentReturnKeyTypes },
          backgroundStyle: Theme.backgroundName('enterAccent'),
          foregroundStyle: name + 'AccentLabel',
        },
        {
          when: { returnKeyEnabled: false },
          disabled: true,
          backgroundStyle: Theme.backgroundName('enterDisabled'),
          foregroundStyle: name + 'DisabledLabel',
        },
      ],
    } + opts) + {
      [name + 'AccentLabel']: Button.paint(textLabel('$returnKeyType'), Button.roleTint('enterAccent'), Fonts.keyText),
      [name + 'DisabledLabel']: Button.paint(textLabel('$returnKeyType'), Button.roleTint('enterDisabled'), Fonts.keyText),
    },

  // 空格：有预编辑文本时提示「选定」，上划次选上屏。
  space(name, opts={}):: Button.new(name, mergeOpts({
    role: 'space',
    label: iconLabel('space'),
    action: 'space',
    swipeUpAction: { shortcut: '#次选上屏' },
    preediting: {
      foregroundStyle: name + 'CommitLabel',
    },
  }, opts)) + {
    [name + 'CommitLabel']: Button.paint(textLabel('选定'), Button.roleTint('space'), Fonts.keyText),
  },

  // 中英切换：常态为中文图标，RIME ascii_mode 为 true 时通过 states 换英文图标；
  // 有预编辑文本时变成「次」（次选上屏）。
  asciiMode(name, opts={}):: Button.new(name, mergeOpts({
    role: 'functional',
    label: { assetImageName: 'chineseState2' },
    action: { shortcut: '#中英切换' },
    states: [
      {
        when: { rimeOption: 'ascii_mode' },
        foregroundStyle: name + 'EnglishLabel',
      },
    ],
    preediting: {
      foregroundStyle: name + 'SecondCandidateLabel',
      action: { shortcut: '#次选上屏' },
    },
  }, opts)) + {
    [name + 'EnglishLabel']: Button.paint({ assetImageName: 'englishState2' }, Button.roleTint('functional'), Fonts.keyText),
    [name + 'SecondCandidateLabel']: Button.paint(textLabel('次'), Button.roleTint('functional'), Fonts.keyText),
  },

  // 切到数字键盘
  numeric(name, opts={}):: Button.new(name, {
    role: 'symbol',
    label: textLabel('123'),
    action: { keyboardType: 'numeric' },
  } + opts),

  // 切到符号键盘
  symbolic(name, opts={}):: Button.new(name, {
    role: 'symbol',
    label: textLabel('#+='),
    action: { keyboardType: 'symbolic' },
  } + opts),

  // 数字键盘上的「返回」：回到进入数字键盘之前的那个键盘
  returnLastKeyboard(name, opts={}):: Button.new(name, {
    role: 'symbol',
    label: textLabel('返回'),
    action: 'returnLastKeyboard',
  } + opts),

  tab(name, opts={}):: Button.new(name, {
    role: 'symbol',
    label: iconLabel('arrow.right.to.line'),
    action: 'tab',
  } + opts),

  // 收起键盘
  dismiss(name, opts={}):: Button.new(name, {
    role: 'functional',
    label: iconLabel('keyboard.chevron.compact.down'),
    action: 'dismissKeyboard',
  } + opts),

  // 切换到下一个输入法
  nextKeyboard(name, opts={}):: Button.new(name, {
    role: 'functional',
    label: iconLabel('globe'),
    action: 'nextKeyboard',
  } + opts),
}
