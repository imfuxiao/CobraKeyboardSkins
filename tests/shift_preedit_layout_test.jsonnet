local skins = [
  {
    name: '彩虹',
    phone: import '../彩虹/jsonnet/Keyboards/iPhonePinyin.libsonnet',
    pad: import '../彩虹/jsonnet/Keyboards/iPadPinyin.libsonnet',
  },
  {
    name: '莫吉托',
    phone: import '../莫吉托/jsonnet/Keyboards/iPhonePinyin.libsonnet',
    pad: import '../莫吉托/jsonnet/Keyboards/iPadPinyin.libsonnet',
  },
  {
    name: '胭云',
    phone: import '../胭云/jsonnet/Keyboards/iPhonePinyin.libsonnet',
    pad: import '../胭云/jsonnet/Keyboards/iPadPinyin.libsonnet',
  },
  {
    name: 'Gboard',
    phone: { new(isPortrait):: (import '../Gboard/jsonnet/Keyboards/Pinyin.libsonnet').new(device='iPhone', isPortrait=isPortrait) },
    pad: { new(isPortrait):: (import '../Gboard/jsonnet/Keyboards/Pinyin.libsonnet').new(device='iPad', isPortrait=isPortrait) },
  },
  {
    name: 'Noctua',
    phone: import '../Noctua/jsonnet/Keyboards/iPhonePinyin.libsonnet',
    pad: import '../Noctua/jsonnet/Keyboards/iPadPinyin.libsonnet',
  },
] + [
  {
    name: 'hamster-' + (if dark then 'dark' else 'light'),
    phone: { new(isPortrait):: (import '../hamster/jsonnet/Keyboards/iPhonePinyin.libsonnet').new(isDark=dark, isPortrait=isPortrait, addSemicolon=false) },
    pad: { new(isPortrait):: (import '../hamster/jsonnet/Keyboards/iPadPinyin.libsonnet').new(isDark=dark, isPortrait=isPortrait) },
  }
  for dark in [false, true]
];

local effective(node, split) = node + (if split && std.objectHas(node, 'split') then node.split else {});
local cases = [
  { skin: skin.name, device: device, portrait: portrait, keyboard: skin[device].new(isPortrait=portrait) }
  for skin in skins
  for device in ['phone', 'pad']
  for portrait in [true, false]
];
local checks = [
  local keyboard = case.keyboard;
  local button = effective(keyboard[name], split);
  local preedit = effective(button.preediting, split);
  local notifications = if std.objectHas(button, 'notification') then button.notification else [];
  {
    skin: case.skin,
    device: case.device,
    portrait: case.portrait,
    split: split,
    button: name,
    noLegacyPreeditNotif: std.length([
      n
      for n in notifications
      if std.objectHas(keyboard, n) && keyboard[n].notificationType == 'preeditChanged'
    ]) == 0,
    noIgnoredBounds: !std.objectHas(preedit, 'bounds') && !std.objectHas(preedit, 'size'),
    actionMatches: std.objectHas(preedit, 'action') && preedit.action == { shortcut: '#重输' },
    text: keyboard[preedit.foregroundStyle].text,
  }
  for case in cases
  for name in std.objectFields(case.keyboard)
  if std.isObject(case.keyboard[name])
     && std.objectHas(case.keyboard[name], 'action')
     && case.keyboard[name].action == 'shift'
     && std.objectHas(case.keyboard[name], 'preediting')
  for split in [false, true]
];
local failures = [
  c
  for c in checks
  if !c.noLegacyPreeditNotif || !c.noIgnoredBounds || !c.actionMatches || c.text != 'Esc'
];
assert std.length(checks) > 0;
assert std.length(failures) == 0 : std.manifestJson(failures);
{ checked: std.length(checks), result: 'PASS' }
