// 功能键 —— 每个功能键的「外观 + 动作 + 状态覆盖」都收在自己的一个函数里。
//
// 所有函数都接受 name、role 与 opts：
//   name  按键名（iPad 左右各有一个 Shift，所以名字由调用方给）
//   role  按键角色（见 Constants/Colors.libsonnet）
//   opts  额外写进按键节点的 Key，通常只有 size / bounds
//
// role 是参数而不是写死的常量：本皮肤的色相跟着按键的**水平位置**走，
// 同一个功能键放在键盘左边和右边就该是两个颜色，只有键盘文件知道它在哪。
local Fonts = import '../Constants/Fonts.libsonnet';
local Button = import 'Button.libsonnet';
local Theme = import 'Theme.libsonnet';

// 回车键随系统 returnKeyType 换色：普通场景用它所在位置的色相，
// 「前往 / 下一项 / 发送 / 完成」换成主题色玫红。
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
  shift(name, role, opts={}):: Button.new(name, mergeOpts({
    role: role,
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
    [name + 'EscLabel']: Button.paint(textLabel('Esc'), Button.roleTint(role), Fonts.keyText),
  },

  backspace(name, role, opts={}):: Button.new(name, {
    role: role,
    label: { systemImageName: 'delete.left', highlightSystemImageName: 'delete.left.fill' },
    action: 'backspace',
    repeatAction: 'backspace',
  } + opts),

  // 回车键：底色与文案都跟着 returnKeyType 走。
  // 常态用所在位置的色相，命中 accentReturnKeyTypes 时切为主题色；空框自动禁用时褪去色相归于中性灰。
  //   role        普通场景的角色（跟着位置走）
  //   accentRole  「前往 / 发送」等场景的角色（点名主题色）
  enter(name, role, accentRole, opts={})::
    Button.new(name, {
      role: role,
      label: textLabel('$returnKeyType'),
      action: 'enter',
      swipeUpAction: { symbol: '\r\n' },  // 上划换行
      states: [
        {
          when: { returnKeyType: accentReturnKeyTypes },
          backgroundStyle: Theme.backgroundName(accentRole),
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
      [name + 'AccentLabel']: Button.paint(textLabel('$returnKeyType'), Button.roleTint(accentRole), Fonts.keyText),
      [name + 'DisabledLabel']: Button.paint(textLabel('$returnKeyType'), Button.roleTint('enterDisabled'), Fonts.keyText),
    },

  // 空格：有预编辑文本时提示「选定」，上划次选上屏。
  space(name, role, opts={}):: Button.new(name, mergeOpts({
    role: role,
    label: iconLabel('space'),
    action: 'space',
    swipeUpAction: { shortcut: '#次选上屏' },
    preediting: {
      foregroundStyle: name + 'CommitLabel',
    },
  }, opts)) + {
    [name + 'CommitLabel']: Button.paint(textLabel('选定'), Button.roleTint(role), Fonts.keyText),
  },

  // 中英切换：常态为中文图标，RIME ascii_mode 为 true 时通过 states 换英文图标；
  // 有预编辑文本时变成「次」（次选上屏）。
  asciiMode(name, role, opts={}):: Button.new(name, mergeOpts({
    role: role,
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
    [name + 'EnglishLabel']: Button.paint({ assetImageName: 'englishState2' }, Button.roleTint(role), Fonts.keyText),
    [name + 'SecondCandidateLabel']: Button.paint(textLabel('次'), Button.roleTint(role), Fonts.keyText),
  },

  // 切到数字键盘
  numeric(name, role, opts={}):: Button.new(name, {
    role: role,
    label: textLabel('123'),
    action: { keyboardType: 'numeric' },
  } + opts),

  // 切到符号键盘
  symbolic(name, role, opts={}):: Button.new(name, {
    role: role,
    label: textLabel('#+='),
    action: { keyboardType: 'symbolic' },
  } + opts),

  // 数字键盘上的「返回」：回到进入数字键盘之前的那个键盘
  returnLastKeyboard(name, role, opts={}):: Button.new(name, {
    role: role,
    label: textLabel('返回'),
    action: 'returnLastKeyboard',
  } + opts),

  tab(name, role, opts={}):: Button.new(name, {
    role: role,
    label: iconLabel('arrow.right.to.line'),
    action: 'tab',
  } + opts),

  // 收起键盘
  dismiss(name, role, opts={}):: Button.new(name, {
    role: role,
    label: iconLabel('keyboard.chevron.compact.down'),
    action: 'dismissKeyboard',
  } + opts),

  // 切换到下一个输入法
  nextKeyboard(name, role, opts={}):: Button.new(name, {
    role: role,
    label: iconLabel('globe'),
    action: 'nextKeyboard',
  } + opts),
}
