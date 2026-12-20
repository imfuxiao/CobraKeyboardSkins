#!/usr/bin/env python3
"""元书输入法皮肤校验器（支持 Schema v2 与按键禁用/文本状态谓词校验）。

用法:
    python3 validate_skin.py <皮肤目录>

退出码: 0 = 无错误（可能有警告），1 = 有错误，2 = 用法/环境问题。

YAML 解析：优先使用 PyYAML；未安装时自动回退到系统 ruby（macOS 自带）
仅做 YAML→JSON 转换，全部校验逻辑均在本文件中。
"""

import json
import os
import re
import subprocess
import sys

# ---------------------------------------------------------------- YAML 解析

try:
    import yaml as _pyyaml
except ImportError:
    _pyyaml = None

_RUBY = None


def _find_ruby():
    global _RUBY
    if _RUBY is not None:
        return _RUBY or None
    for cand in ("/usr/bin/ruby", "ruby"):
        try:
            subprocess.run(
                [cand, "-ryaml", "-e", ""],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True,
            )
            _RUBY = cand
            return cand
        except (OSError, subprocess.CalledProcessError):
            continue
    _RUBY = ""
    return None


class YamlError(Exception):
    pass


def load_yaml(path):
    """把 YAML 文件解析成 Python 对象（合并键 << 会被展开）。"""
    try:
        with open(path, "r", encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        raise YamlError(str(exc))

    # Jsonnet 生成的键盘配置是标准 JSON（YAML 1.2 子集），优先走 json.loads 加速
    if text.lstrip().startswith("{"):
        try:
            return json.loads(text)
        except ValueError:
            pass

    if _pyyaml is not None:
        try:
            return _pyyaml.safe_load(text)
        except _pyyaml.YAMLError as exc:
            raise YamlError(str(exc))

    ruby = _find_ruby()
    if ruby is None:
        sys.stderr.write(
            "错误：需要一个 YAML 解析器。\n"
            "  方案 A：pip install pyyaml（或在 venv 中安装）\n"
            "  方案 B：安装 ruby（macOS 自带 /usr/bin/ruby）\n"
        )
        sys.exit(2)

    script = (
        "require 'yaml'; require 'json'; "
        "begin; d = YAML.load_file(ARGV[0], aliases: true); "
        "rescue ArgumentError; d = YAML.load_file(ARGV[0]); end; "
        "print JSON.generate({'ok' => d})"
    )
    proc = subprocess.run(
        [ruby, "-e", script, path], stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )
    if proc.returncode != 0:
        raise YamlError(proc.stderr.decode("utf-8", "replace").strip().split("\n")[-1])
    return json.loads(proc.stdout.decode("utf-8"))["ok"]


# ---------------------------------------------------------------- 枚举与常量

BUTTON_STYLE_TYPES = ["geometry", "systemImage", "assetImage", "fileImage", "text"]

CELL_TYPES = [
    "button",
    "symbols",
    "classifiedSymbols",
    "subClassifiedSymbols",
    "horizontalSymbols",
    "horizontalCandidates",
    "verticalCandidates",
    "numericSymbols",
    "categorySymbols",
    "t9Symbols",
    "t9HorizontalSymbols",
]

ALIGNMENTS = [
    "leftTop",
    "left",
    "leftBottom",
    "centerTop",
    "center",
    "centerBottom",
    "rightTop",
    "right",
    "rightBottom",
]

CONTENT_MODES = ["scaleToFill", "scaleAspectFit", "scaleAspectFill", "center"]
GRADIENT_TYPES = ["axial", "conic", "radial"]
PLACEMENTS = ["button", "underlay", "overlay"]
CORNER_CURVES = ["continuous", "circular"]
SHADOW_PATH_MODES = ["underEdge", "bounds"]
HINT_BLUR_STYLES = [
    "ultraThin",
    "thin",
    "regular",
    "thick",
    "chrome",
    "ultraThinLight",
    "thinLight",
    "light",
    "thickLight",
    "ultraThinDark",
    "thinDark",
    "dark",
    "thickDark",
]
FONT_WEIGHTS = [
    "ultraLight",
    "thin",
    "light",
    "regular",
    "medium",
    "semibold",
    "bold",
    "heavy",
    "black",
]
NOTIFICATION_TYPES = ["rime", "keyboardAction", "returnKeyType", "preeditChanged"]
RIME_NOTIFICATION_TYPES = ["optionChanged", "schemaChanged"]
ANIMATION_TYPES = ["scale", "cartoon", "physics", "transform", "marquee", "breathe", "patrol"]
ANIMATION_TRIGGERS = ["press", "release", "both"]
TIMING_FUNCTIONS = ["linear", "easeIn", "easeOut", "easeInEaseOut", "default"]
POSITION_UNITS = ["point", "layer", "button"]
PATROL_ROLES = ["carry", "rest", "walk", "act"]
AMBIENT_PHASE_MODES = [
    "uniform",
    "horizontalWave",
    "verticalWave",
    "diagonalWave",
    "radialWave",
    "angularWave",
    "spiralWave",
    "random",
]
MARQUEE_DIRECTIONS = ["forward", "reverse", "alternate"]
BREATHE_TIMINGS = ["easeInEaseOut", "linear"]
AMBIENT_FPS_TIERS = [15, 20, 24, 30, 60]

BACKDROP_THEMES = [
    "none",
    "staticImage",
    "diffuseAurora",
    "bokeh",
    "bubbles",
    "caustics",
    "circuit",
    "macintosh",
    "matrixRain",
    "ribbons",
    "starfield",
    "synthwaveGrid",
    "rippleSonar",
    "topographic",
    "fireflies",
    "raindrops",
]
BACKDROP_SUPPORTED_FPS = [15, 20, 24, 30, 60]

# 根节点中的结构性 Key（其余值为映射的根 Key 都是样式名）
STRUCTURAL_KEYS = [
    "preeditHeight",
    "toolbarHeight",
    "keyboardHeight",
    "backdropStyle",
    "preeditStyle",
    "toolbarStyle",
    "toolbarLayout",
    "keyboardStyle",
    "keyboardLayout",
    "horizontalCandidatesStyle",
    "horizontalCandidatesLayout",
    "candidateFilterPanelStyle",
    "verticalCandidatesStyle",
    "verticalCandidatesLayout",
    "candidateContextMenu",
    "floatTargetScale",
    "floatKeyboardAlpha",
    "floatKeyboardLockedState",
]

LAYOUT_KEYS = [
    "toolbarLayout",
    "keyboardLayout",
    "horizontalCandidatesLayout",
    "verticalCandidatesLayout",
]

# 值为「样式名 / 样式名数组 / 条件样式数组」的 Key —— 需要检查引用是否存在
STYLE_REF_KEYS = [
    "backgroundStyle",
    "foregroundStyle",
    "uppercasedStateForegroundStyle",
    "capsLockedStateForegroundStyle",
    "swipeUpForegroundStyle",
    "swipeDownForegroundStyle",
    "hintStyle",
    "hintSymbolsStyle",
    "hintSymbolsGridStyle",
    "selectedBackgroundStyle",
    "cellStyle",
    "candidateStyle",
    "selectedStyle",
    "animation",
    "notification",
    "symbolStyles",
    "decorations",
]

STATE_OVERRIDE_KEYS = ("uppercased", "capsLocked", "preediting")
IGNORED_STATE_OVERRIDE_KEYS = {
    "size",
    "bounds",
    "type",
    "notification",
    "states",
    "when",
    "uppercased",
    "capsLocked",
    "preediting",
}

WHEN_RECOGNIZED_KEYS = {
    "rimeOption",
    "rimeOptionValue",
    "skinState",
    "skinStateValue",
    "value",
    "rimeSchema",
    "rimeSchemaName",
    "returnKeyType",
    "symbolicKeyboardLocked",
    "emojiKeyboardLocked",
    "lastAction",
    "hasText",
    "returnKeyEnabled",
}
WHEN_CONDITION_KEYS = WHEN_RECOGNIZED_KEYS - {
    "value",
    "rimeOptionValue",
    "skinStateValue",
}

# Schema v2 中彻底废弃的 v1 属性
V1_DEPRECATED_NODE_KEYS = {
    "notification",
    "notificationType",
    "rimeNotificationType",
    "rimeOptionName",
    "rimeOptionValue",
    "rimeSchemaID",
    "notificationKeyboardAction",
    "lockedNotificationMatchState",
    "uppercasedStateForegroundStyle",
    "capsLockedStateForegroundStyle",
    "uppercasedStateAction",
    "preeditStateAction",
    "preeditStateForegroundStyle",
    "holdSymbolsStyle",
    "selectedStyle",
    "randomPosition",
}

ACTION_KEYS = [
    "action",
    "uppercasedStateAction",
    "preeditStateAction",
    "repeatAction",
    "swipeUpAction",
    "swipeDownAction",
    "swipeLeftAction",
    "swipeRightAction",
    "notificationKeyboardAction",
]

SHORTCUTS = [
    "#简繁切换",
    "#中英切换",
    "#RimeSwitcher",
    "#次选上屏",
    "#三选上屏",
    "#方案切换",
    "#行首",
    "#行尾",
    "#换行",
    "#Enter",
    "#重输",
    "#左手模式",
    "#右手模式",
    "#cut",
    "#copy",
    "#paste",
    "#selectText",
    "#deleteText",
    "#deleteTextBeforeCursor",
    "#deleteTextAfterCursor",
    "#undo",
    "#redo",
    "#subCollectionPageUp",
    "#subCollectionPageDown",
    "#verticalCandidatesPageUp",
    "#verticalCandidatesPageDown",
    "#showPhraseView",
    "#showPhraseSearchView",
    "#showPasteboardView",
    "#showPasteboardSearchView",
    "#showAIChatView",
    "#showEmojiSearchView",
    "#toggleScriptView",
    "#toggleCommandView",
    "#toggleSymbolBar",
    "#candidatesBarStateToggle",
    "#candidateFilterPanelToggle",
    "#rimePreviousPage",
    "#rimeNextPage",
    "#toggleInlineMode",
    "#toggleEmbeddedInputMode",
    "#keyboardPerformance",
    "#keyboardMenu",
    "#clearSystemPasteboard",
    "#readSystemPasteboard",
    "#toggleSplitState",
    "#rimeDeploy",
    "#rimeSync",
]

ACTION_SCALARS = [
    "backspace",
    "deleteForward",
    "command",
    "control",
    "dictation",
    "dismissKeyboard",
    "escape",
    "function",
    "moveCursorBackward",
    "moveCursorForward",
    "nextKeyboard",
    "option",
    "settings",
    "space",
    "systemSettings",
    "tab",
    "shift",
    "enter",
    "returnPrimaryKeyboard",
    "returnLastKeyboard",
    "symbolicKeyboardLockStateToggle",
    "emojiKeyboardLockStateToggle",
    "none",
]

ACTION_OBJECT_KEYS = [
    "combine",
    "character",
    "symbol",
    "shortcutCommand",
    "shortcut",
    "floatKeyboardType",
    "sendKeys",
    "sendKeyEvent",
    "openURL",
    "runScript",
    "runScriptSilently",
    "openScript",
    "keyboardType",
    "switchRimeSchema",
    "setSkinState",
    "toggleSkinState",
    "adjacentKeyCorrection",
    "rimeOption",
    "ai",
    "phrase",
    "snippet",
    "userNotification",
    "delay",
    "switchInputMethod",
]

# 只在本层查找、不会穿透 YAML 合并键 `<<` 的 Key
NO_MERGE_KEYS = [
    "maxColumns",
    "maxRows",
    "contentRightToLeft",
    "colorLocation",
    "colorStartPoint",
    "colorEndPoint",
    "colorGradientType",
    "shadowOpacity",
    "type",
    "floatKeyboardAlpha",
    "floatKeyboardLockedState",
    "floatTargetScale",
]

CONFIG_META_KEYS = ["schemaVersion", "name", "author", "fontFace", "keySound"]

COLOR_RE = re.compile(r"\A#?(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{8})\Z")


# ---------------------------------------------------------------- 报告


class Report(object):
    def __init__(self):
        self.errors = []
        self.warnings = []

    def error(self, where, msg):
        self.errors.append("%s: %s" % (where, msg))

    def warn(self, where, msg):
        self.warnings.append("%s: %s" % (where, msg))

    def print_out(self):
        if self.warnings:
            print("\n警告 (%d)" % len(self.warnings))
            for w in self.warnings:
                print("  ! %s" % w)
        if self.errors:
            print("\n错误 (%d)" % len(self.errors))
            for e in self.errors:
                print("  x %s" % e)
        if not self.errors and not self.warnings:
            print("\n通过：未发现问题。")
        else:
            print(
                "\n合计：%d 个错误，%d 个警告。"
                % (len(self.errors), len(self.warnings))
            )


# ---------------------------------------------------------------- 工具


def as_list(v):
    if v is None:
        return []
    if isinstance(v, list):
        return v
    return [v]


def extract_style_names(value):
    """从「样式名 / 样式名数组 / 条件样式数组」中取出全部被引用的样式名。"""
    names = []
    if isinstance(value, str):
        names.append(value)
    elif isinstance(value, list):
        for item in value:
            if isinstance(item, str):
                names.append(item)
            elif isinstance(item, dict) and "styleName" in item:
                names.extend(
                    [s for s in as_list(item["styleName"]) if isinstance(s, str)]
                )
    return names


def has_condition_style(value):
    if not isinstance(value, list):
        return False
    return any(
        isinstance(item, dict)
        and ("conditionKey" in item or "conditionValue" in item)
        for item in value
    )


def is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def scan_merge_traps(path):
    """文本扫描：找出被 `<<` 合并、但内部含有「不穿透合并键」的锚点。

    YAML 解析器会在加载时展开 `<<`，因此这一检查只能在原始文本上做。
    返回 [(锚点名, [命中的 Key, ...]), ...]
    """
    try:
        with open(path, "r", encoding="utf-8") as fh:
            lines = fh.read().split("\n")
    except OSError:
        return []

    merged = set(re.findall(r"<<\s*:\s*\*([A-Za-z0-9_\-]+)", "\n".join(lines)))
    if not merged:
        return []

    hits = []
    for idx, line in enumerate(lines):
        m = re.search(r"&([A-Za-z0-9_\-]+)", line)
        if not m or m.group(1) not in merged:
            continue
        anchor = m.group(1)
        base_indent = len(line) - len(line.lstrip())
        block = [line]
        for nxt in lines[idx + 1 :]:
            if not nxt.strip():
                continue
            if len(nxt) - len(nxt.lstrip()) <= base_indent:
                break
            block.append(nxt)
        text = "\n".join(block)
        found = [
            k for k in NO_MERGE_KEYS if re.search(r"(?<![A-Za-z])%s\s*:" % k, text)
        ]
        if found:
            hits.append((anchor, found))
    return hits


# ---------------------------------------------------------------- 校验器


class _DiagnosticCapture(object):
    def __init__(self):
        self.records = []

    def error(self, where, msg):
        self.records.append((where, msg, True))

    def warn(self, where, msg):
        self.records.append((where, msg, False))


class SkinValidator(object):
    def __init__(self, root, report):
        self.root = root
        self.r = report
        self.schema_version = 1
        self._patrol_atlas_cache = {}

    def _capture_animation_validation(self, where, anim_node, referenced, root_node=None):
        capture = _DiagnosticCapture()
        prev_report = self.r
        self.r = capture
        try:
            self.validate_animation(where, anim_node, referenced, root_node=root_node)
        finally:
            self.r = prev_report
        return capture.records

    def validate(self):
        config_path = os.path.join(self.root, "config.yaml")
        if not os.path.isfile(config_path):
            self.r.error("config.yaml", "文件不存在，皮肤根目录必须包含 config.yaml")
            return

        try:
            config = load_yaml(config_path)
        except YamlError as exc:
            self.r.error("config.yaml", "YAML 语法错误：%s" % exc)
            return

        if not isinstance(config, dict):
            self.r.error("config.yaml", "内容不是一个映射（mapping）")
            return

        self.validate_config(config)
        for rel in self.keyboard_files(config):
            self.validate_keyboard_file(rel)
        self.check_demo_png()

    # -------------------------------------------------------- config.yaml

    def validate_config(self, config):
        sv = config.get("schemaVersion")
        if sv is None:
            self.schema_version = 1
            self.r.warn(
                "config.yaml",
                "未声明 schemaVersion: 2（旧版 v1 皮肤需经主应用自动迁移后才能在键盘中使用，新皮肤请声明 schemaVersion: 2）",
            )
        elif isinstance(sv, int) and not isinstance(sv, bool) and sv >= 1:
            self.schema_version = sv
            if sv < 2:
                self.r.warn(
                    "config.yaml/schemaVersion",
                    "当前为旧版 Schema v%d，新皮肤请声明 schemaVersion: 2" % sv,
                )
        else:
            self.r.error(
                "config.yaml/schemaVersion",
                "值 `%r` 无效，应为正整数（如 2）" % (sv,),
            )
            self.schema_version = 1

        kb_types = dict((k, v) for k, v in config.items() if k not in CONFIG_META_KEYS)

        if not kb_types:
            self.r.error("config.yaml", "没有声明任何键盘类型")
        elif "pinyin" not in kb_types:
            self.r.warn("config.yaml", "未声明 pinyin 键盘，中文输入将无法使用")

        for ktype, entry in kb_types.items():
            where = "config.yaml/%s" % ktype
            if not isinstance(entry, dict):
                self.r.error(where, "值必须是包含 phone / pad 的映射")
                continue
            if not any(d in entry for d in ("phone", "pad", "iPhone", "iPad")):
                self.r.error(where, "至少需要提供 phone 或 pad 之一")

            for device, orientations in entry.items():
                if device in ("iPhone", "iPad"):
                    new = "phone" if device == "iPhone" else "pad"
                    if self.schema_version >= 2:
                        self.r.error(
                            where,
                            "Schema v2 禁止使用旧设备键 `%s`，请改为 `%s`" % (device, new),
                        )
                    elif new in entry:
                        self.r.warn(where, "旧键 `%s` 被新键 `%s` 屏蔽，不会被读取" % (device, new))
                        continue
                    else:
                        self.r.warn(where, "旧键 `%s` 仍兼容，建议改为 `%s`" % (device, new))
                elif device not in ("phone", "pad"):
                    self.r.warn(where, "未知设备键 `%s`（应为 phone / pad）" % device)
                    continue
                dwhere = "%s/%s" % (where, device)
                if not isinstance(orientations, dict):
                    self.r.error(dwhere, "值必须是映射")
                    continue
                valid = ["portrait", "landscape", "floating"]
                for o in orientations:
                    if o not in valid:
                        self.r.warn(
                            dwhere,
                            "未知方向键 `%s`（应为 %s）" % (o, " / ".join(valid)),
                        )
                for o in ("portrait", "landscape"):
                    if not orientations.get(o):
                        self.r.warn(dwhere, "缺少 %s，该场景下键盘会显示空白" % o)

        if "fontFace" in config:
            self.validate_font_face(config["fontFace"])
        if "keySound" in config:
            self.validate_key_sound(config["keySound"])

    def validate_font_face(self, ff):
        if not isinstance(ff, list):
            self.r.error("config.yaml/fontFace", "必须是数组")
            return
        for i, face in enumerate(ff):
            where = "config.yaml/fontFace[%d]" % i
            if not isinstance(face, dict):
                self.r.error(where, "必须是映射")
                continue
            url = str(face.get("url") or "")
            name = str(face.get("name") or "")
            if not url and not name:
                self.r.error(where, "url 与 name 至少提供一个")
            if url and not os.path.isfile(os.path.join(self.root, "fonts", url)):
                self.r.error(where, "字体文件不存在：fonts/%s" % url)
            for j, rg in enumerate(as_list(face.get("ranges"))):
                if not isinstance(rg, dict):
                    continue
                if not isinstance(rg.get("location"), int) or not isinstance(
                    rg.get("length"), int
                ):
                    self.r.error(
                        "%s/ranges[%d]" % (where, j), "location 与 length 必须是整数"
                    )

    def validate_key_sound(self, ks):
        if not isinstance(ks, dict):
            self.r.error("config.yaml/keySound", "必须是映射")
            return
        for k in ("input", "delete", "system"):
            v = ks.get(k)
            if not v:
                continue
            if not os.path.isfile(os.path.join(self.root, "sound", str(v))):
                self.r.error("config.yaml/keySound", "音频文件不存在：sound/%s" % v)
        for i, a in enumerate(as_list(ks.get("actions"))):
            where = "config.yaml/keySound/actions[%d]" % i
            if not isinstance(a, dict) or not a.get("action") or not a.get("url"):
                self.r.error(where, "action 与 url 都是必填")
                continue
            if not os.path.isfile(os.path.join(self.root, "sound", str(a["url"]))):
                self.r.error(where, "音频文件不存在：sound/%s" % a["url"])

    def keyboard_files(self, config):
        names = set()
        for ktype, entry in config.items():
            if ktype in CONFIG_META_KEYS or not isinstance(entry, dict):
                continue
            for orientations in entry.values():
                if not isinstance(orientations, dict):
                    continue
                for n in orientations.values():
                    if n:
                        names.add(str(n))

        files = []
        for mode in ("light", "dark"):
            for n in sorted(names):
                rel = os.path.join(mode, "%s.yaml" % n)
                if os.path.isfile(os.path.join(self.root, rel)):
                    files.append(rel)
                else:
                    self.r.error("config.yaml", "引用的键盘文件不存在：%s" % rel)
        return files

    def check_demo_png(self):
        if not os.path.isfile(os.path.join(self.root, "demo.png")):
            self.r.warn("皮肤目录", "缺少 demo.png（应用中的皮肤预览图）")

    # ---------------------------------------------------- 键盘配置文件

    def validate_keyboard_file(self, rel):
        path = os.path.join(self.root, rel)
        try:
            node = load_yaml(path)
        except YamlError as exc:
            self.r.error(rel, "YAML 语法错误：%s" % exc)
            return

        if not isinstance(node, dict):
            self.r.error(rel, "内容不是一个映射（mapping）")
            return

        for k in ("preeditHeight", "toolbarHeight", "keyboardHeight"):
            if k not in node:
                self.r.error(rel, "缺少必填 Key `%s`" % k)
                continue
            v = node[k]
            ok = is_number(v)
            if not ok and isinstance(v, str):
                if v.endswith("vh"):
                    ok = True
                else:
                    try:
                        float(v)
                        ok = True
                    except ValueError:
                        ok = False
            if not ok:
                self.r.error(
                    "%s/%s" % (rel, k), "值 `%r` 无效，应为数值或 '<数值>vh'" % (v,)
                )

        if not node.get("keyboardStyle"):
            self.r.warn(rel, "未定义 keyboardStyle，按键区不会被创建")
        if not node.get("toolbarStyle"):
            self.r.warn(rel, "未定义 toolbarStyle，工具栏区不会被创建")

        # 先扫一遍，收集 dataSource 指向的根 Key（它们是数组，不是样式）
        self.data_sources = set()
        for value in node.values():
            if isinstance(value, dict) and isinstance(value.get("dataSource"), str):
                self.data_sources.add(value["dataSource"])

        # 只有值为映射的根 Key 才算「样式」；标量根 Key 是多余内容
        candidate_keys = [k for k in node if k not in STRUCTURAL_KEYS]
        style_names = set(k for k in candidate_keys if isinstance(node[k], dict))
        stray = [
            k
            for k in candidate_keys
            if not isinstance(node[k], dict) and k not in self.data_sources
        ]
        if stray:
            self.r.warn(
                rel,
                "根节点存在 %d 个多余的非映射 Key（不会被当作样式使用）：%s"
                % (len(stray), ", ".join(sorted(stray)[:6])),
            )

        referenced = set()

        # 预编辑前景样式只用于取字号 / 字重 / textColor，不渲染成文字图层，
        # 因此豁免「buttonStyleType 为 text 却没有 text」的检查。
        preedit_fg = set()
        if isinstance(node.get("preeditStyle"), dict):
            preedit_fg.update(
                extract_style_names(node["preeditStyle"].get("foregroundStyle"))
            )

        # 集合视图单元格（cellStyle）的文字由 dataSource 提供，同样豁免该检查。
        for value in node.values():
            if not isinstance(value, dict):
                continue
            for cell_name in extract_style_names(value.get("cellStyle")):
                cell = node.get(cell_name)
                if isinstance(cell, dict):
                    preedit_fg.update(extract_style_names(cell.get("foregroundStyle")))

        for lk in LAYOUT_KEYS:
            if lk in node:
                self.validate_layout("%s/%s" % (rel, lk), node[lk], referenced)

        for k in (
            "preeditStyle",
            "toolbarStyle",
            "keyboardStyle",
            "horizontalCandidatesStyle",
            "verticalCandidatesStyle",
        ):
            if node.get(k):
                self.collect_refs(node[k], referenced)
                if isinstance(node[k], dict) and node[k].get("decorations") is not None:
                    decos = node[k].get("decorations")
                    if k in ("toolbarStyle", "keyboardStyle"):
                        valid_single = isinstance(decos, str) and bool(decos)
                        valid_list = isinstance(decos, list) and all(
                            isinstance(item, str) and bool(item) for item in decos
                        )
                        if not valid_single and not valid_list:
                            self.r.error(
                                "%s/%s/decorations" % (rel, k),
                                "必须是样式名字符串或样式名字符串数组",
                            )
                    else:
                        self.r.warn(
                            "%s/%s/decorations" % (rel, k),
                            "decorations 仅作用于 keyboardStyle 与 toolbarStyle，写在该区域样式上不会生效",
                        )
                if isinstance(node[k], dict) and node[k].get("animation") is not None:
                    area_anims = node[k].get("animation")
                    if k in ("toolbarStyle", "keyboardStyle"):
                        if not isinstance(area_anims, list) or any(
                            not isinstance(item, str) or not item for item in area_anims
                        ):
                            self.r.error(
                                "%s/%s/animation" % (rel, k),
                                "必须是常驻动画样式名数组（animationType 为 marquee、breathe 或 patrol）",
                            )
                        else:
                            for anim_name in area_anims:
                                anim_def = node.get(anim_name)
                                if isinstance(anim_def, dict):
                                    atype = anim_def.get("animationType")
                                    if atype is not None and atype not in (
                                        "marquee",
                                        "breathe",
                                        "patrol",
                                    ):
                                        self.r.warn(
                                            "%s/%s/animation" % (rel, k),
                                            "区域样式 animation 仅支持 marquee / breathe / patrol，`%s`（%s）将被忽略"
                                            % (anim_name, atype),
                                        )
                    else:
                        self.r.warn(
                            "%s/%s/animation" % (rel, k),
                            "区域 animation 仅作用于 keyboardStyle 与 toolbarStyle 的 decorations，写在该区域样式上不会生效",
                        )
                if isinstance(node[k], dict) and node[k].get("states") is not None:
                    if k in ("toolbarStyle", "keyboardStyle"):
                        self.validate_states(
                            "%s/%s" % (rel, k),
                            node[k],
                            is_substyle=True,
                            cell_type="button",
                        )
                    else:
                        self.r.warn(
                            "%s/%s/states" % (rel, k),
                            "区域 states 仅作用于 keyboardStyle 与 toolbarStyle",
                        )

        for i, item in enumerate(as_list(node.get("candidateContextMenu"))):
            where = "%s/candidateContextMenu[%d]" % (rel, i)
            if not isinstance(item, dict):
                self.r.error(where, "必须是映射")
                continue
            if item.get("name") is None and item.get("text") is None:
                self.r.error(where, "name 与 text 至少提供一个")
            if not item.get("action"):
                self.r.error(where, "缺少 action")
            else:
                self.validate_action(where, item["action"])

        if "candidateFilterPanelStyle" in node and node["candidateFilterPanelStyle"] is not None:
            self.validate_candidate_filter_panel(
                "%s/candidateFilterPanelStyle" % rel, node["candidateFilterPanelStyle"]
            )

        backdrop_ref_styles = set()
        if "backdropStyle" in node and node["backdropStyle"] is not None:
            side = rel.replace("\\", "/").split("/", 1)[0]
            self.validate_backdrop_style(rel, node, backdrop_ref_styles, side)
            referenced.update(backdrop_ref_styles)

        horizontal_candidate_styles = set()
        for value in node.values():
            if isinstance(value, dict) and value.get("type") == "horizontalCandidates":
                cs = value.get("candidateStyle")
                if isinstance(cs, str):
                    horizontal_candidate_styles.add(cs)

        for name, value in node.items():
            if name in STRUCTURAL_KEYS or name in backdrop_ref_styles or not isinstance(value, dict):
                continue
            self.validate_style_node(
                rel, name, value, referenced, name in preedit_fg, root_node=node
            )

        for cs in sorted(horizontal_candidate_styles):
            style_node = node.get(cs)
            if not isinstance(style_node, dict):
                continue
            ins = style_node.get("insets")
            if isinstance(ins, dict):
                bad_lr = [
                    k for k in ("left", "right")
                    if is_number(ins.get(k)) and ins[k] > 4
                ]
                if bad_lr:
                    self.r.warn(
                        "%s/%s/insets" % (rel, cs),
                        "横向候选 cell 默认自带文字宽 + 16pt（左右各 8pt 留白），"
                        "insets 会向内收缩高亮背景而非给文字加内边距；%s 设得过大（> 4）"
                        "会导致高亮背景紧贴文字，建议省略 left / right 或设为 0"
                        % " / ".join(bad_lr),
                    )

        for missing in sorted(referenced - style_names):
            self.r.error(rel, "引用了不存在的样式 `%s`（该处会渲染为空白）" % missing)

        for name in sorted(self.data_sources):
            if name not in node:
                self.r.error(
                    rel, "dataSource `%s` 在根节点不存在（符号列表会是空的）" % name
                )
            elif not isinstance(node[name], list):
                self.r.error(rel, "dataSource `%s` 必须是数组" % name)

        unused = [n for n in (style_names - referenced) if not n.startswith("_")]
        if unused:
            shown = ", ".join(sorted(unused)[:8])
            more = " …" if len(unused) > 8 else ""
            self.r.warn(
                rel, "有 %d 个样式从未被引用：%s%s" % (len(unused), shown, more)
            )

        for anchor, keys in scan_merge_traps(path):
            self.r.warn(
                rel,
                "锚点 `%s` 被 `<<` 合并使用，但其中的 %s 不会穿透合并键，"
                "请直接写在使用它的节点内" % (anchor, " / ".join(keys)),
            )

    # ------------------------------------------------------------- 布局

    def validate_layout(self, path, layout, referenced):
        if layout is None or layout == {}:
            return  # 空布局合法，如 toolbarLayout: {}
        if not isinstance(layout, list):
            self.r.error(path, "布局必须是数组")
            return
        self.walk_layout(path, layout, "root", referenced)

    def walk_layout(self, path, nodes, container, referenced):
        def has(key):
            return [n for n in nodes if isinstance(n, dict) and key in n]

        hstacks, vstacks, cells = has("HStack"), has("VStack"), has("Cell")

        if hstacks and vstacks:
            self.r.error(path, "同级节点不能同时出现 HStack 与 VStack")
        if hstacks and cells:
            self.r.error(path, "同级节点不能同时出现 HStack 与 Cell")
        if vstacks and cells:
            self.r.error(path, "同级节点不能同时出现 VStack 与 Cell")
        if container == "root" and cells:
            self.r.error(
                path, "Cell 必须是 HStack 或 VStack 的子节点，不能直接放在布局根数组中"
            )

        for i, n in enumerate(nodes):
            where = "%s[%d]" % (path, i)
            if not isinstance(n, dict):
                self.r.error(where, "布局元素必须是映射（HStack / VStack / Cell）")
                continue
            unknown = [k for k in n if k not in ("HStack", "VStack", "Cell")]
            if unknown:
                self.r.warn(where, "未知布局 Key：%s" % ", ".join(unknown))

            for kind in ("HStack", "VStack"):
                if kind not in n:
                    continue
                stack = n[kind]
                kwhere = "%s/%s" % (where, kind)
                if not isinstance(stack, dict):
                    self.r.error(kwhere, "值必须是映射")
                    continue
                if isinstance(stack.get("style"), str):
                    referenced.add(stack["style"])
                subviews = stack.get("subviews")
                if subviews is None:
                    self.r.warn(kwhere, "没有 subviews，该容器不会渲染任何内容")
                elif not isinstance(subviews, list):
                    self.r.error("%s/subviews" % kwhere, "必须是数组")
                else:
                    self.walk_layout(
                        "%s/subviews" % kwhere,
                        subviews,
                        "hstack" if kind == "HStack" else "vstack",
                        referenced,
                    )

            if "Cell" in n:
                cell = n["Cell"]
                if isinstance(cell, str):
                    referenced.add(cell)
                else:
                    self.r.error(
                        "%s/Cell" % where,
                        "值必须是样式名字符串，当前为 %s" % type(cell).__name__,
                    )

    # --------------------------------------------------------- 样式节点

    def collect_refs(
        self, node, referenced, in_state_block=False, in_split=False, in_states_item=False
    ):
        if not isinstance(node, dict):
            return
        for k in STYLE_REF_KEYS:
            if (in_state_block or in_states_item) and k == "notification":
                continue
            if k in node:
                referenced.update(extract_style_names(node[k]))
        if not in_split and isinstance(node.get("split"), dict):
            self.collect_refs(
                node["split"],
                referenced,
                in_state_block=in_state_block,
                in_split=True,
                in_states_item=in_states_item,
            )
        if not in_state_block:
            for sk in STATE_OVERRIDE_KEYS:
                block = node.get(sk)
                if isinstance(block, dict):
                    self.collect_refs(
                        block,
                        referenced,
                        in_state_block=True,
                        in_split=in_split,
                        in_states_item=in_states_item,
                    )
        if not in_state_block and not in_states_item and isinstance(node.get("states"), list):
            for item in node["states"]:
                if isinstance(item, dict):
                    self.collect_refs(
                        item,
                        referenced,
                        in_state_block=False,
                        in_split=in_split,
                        in_states_item=True,
                    )

    def check_v2_disallowed(self, where, node):
        """当 schemaVersion >= 2 时，严禁残留任何 v1 已废弃属性与 ConditionStyle 数组。"""
        if self.schema_version < 2 or not isinstance(node, dict):
            return
        for bad_key in sorted(V1_DEPRECATED_NODE_KEYS):
            if bad_key in node:
                self.r.error(
                    "%s/%s" % (where, bad_key),
                    "Schema v2 已移除 v1 属性 `%s`" % bad_key,
                )
        for ref_key in STYLE_REF_KEYS:
            if ref_key in node and has_condition_style(node[ref_key]):
                self.r.error(
                    "%s/%s" % (where, ref_key),
                    "Schema v2 已移除条件样式数组（conditionKey / conditionValue），请改用内联 states / split",
                )

    def validate_disabled(
        self, where, node, is_substyle=False, cell_type="button", in_override=False
    ):
        if "disabled" not in node:
            return
        val = node["disabled"]
        if val is not None and not isinstance(val, bool):
            self.r.error(
                "%s/disabled" % where,
                "必须是布尔值 true / false（或用 ~ 清空继承值）",
            )
        if not in_override:
            if is_substyle:
                self.r.warn(
                    "%s/disabled" % where,
                    "disabled 仅作用于按键样式节点（type: button）及其状态覆盖块，写在 buttonStyleType 子样式节点上不会生效",
                )
            elif cell_type != "button":
                self.r.warn(
                    "%s/disabled" % where,
                    "disabled 仅作用于普通按键（type: button），对集合视图及单元格（CellButton）不生效",
                )

    def validate_style_node(
        self, rel, name, node, referenced, is_preedit_fg=False, root_node=None
    ):
        where = "%s/%s" % (rel, name)
        self.collect_refs(node, referenced)
        self.check_v2_disallowed(where, node)

        if "symbolRows" in node:
            rows = node["symbolRows"]
            if isinstance(rows, list):
                for row in rows:
                    for c in as_list(row):
                        if isinstance(c, str) and c:
                            referenced.add(c)
            else:
                self.r.error("%s/symbolRows" % where, "必须是二维数组")

        # dataSource 指向根节点下的一个「数组」，不是样式节点，单独记录后另行校验
        if isinstance(node.get("dataSource"), str):
            self.data_sources.add(node["dataSource"])

        self.validate_enum(where, node, "buttonStyleType", BUTTON_STYLE_TYPES)
        self.validate_enum(where, node, "type", CELL_TYPES)
        self.validate_enum(where, node, "contentMode", CONTENT_MODES)
        self.validate_enum(where, node, "colorGradientType", GRADIENT_TYPES)
        self.validate_enum(where, node, "placement", PLACEMENTS)
        self.validate_enum(where, node, "cornerCurve", CORNER_CURVES)
        self.validate_enum(where, node, "shadowPathMode", SHADOW_PATH_MODES)
        self.validate_enum(where, node, "blurStyle", HINT_BLUR_STYLES)
        self.validate_enum(where, node, "fontWeight", FONT_WEIGHTS)
        self.validate_enum(where, node, "notificationType", NOTIFICATION_TYPES)
        self.validate_enum(where, node, "rimeNotificationType", RIME_NOTIFICATION_TYPES)
        self.validate_enum(where, node, "animationType", ANIMATION_TYPES)
        if isinstance(node.get("bounds"), dict):
            self.validate_enum(
                "%s/bounds" % where, node["bounds"], "alignment", ALIGNMENTS
            )

        self.validate_button_style_type(where, node, is_preedit_fg)
        self.validate_appearance_primitives(
            where, node, is_animation=node.get("animationType") is not None
        )
        self.validate_colors(where, node)
        self.validate_notification(where, node)
        parent_anim_records = self._capture_animation_validation(
            where, node, referenced, root_node=root_node
        )
        parent_anim_diags = set()
        for loc, msg, is_error in parent_anim_records:
            if is_error:
                self.r.error(loc, msg)
            else:
                self.r.warn(loc, msg)
            if loc.startswith(where):
                parent_anim_diags.add((loc[len(where) :], msg, is_error))
        self.validate_hint_symbols(where, node)
        is_substyle = node.get("buttonStyleType") is not None
        cell_type = node.get("type") or "button"
        self.validate_disabled(
            where, node, is_substyle=is_substyle, cell_type=cell_type, in_override=False
        )
        self.validate_state_overrides(where, node, is_substyle=is_substyle)
        self.validate_states(where, node, is_substyle=is_substyle, cell_type=cell_type)
        if "split" in node and node["split"] is not None:
            swhere = "%s/split" % where
            if not isinstance(node["split"], dict):
                self.r.error(swhere, "必须是映射")
            else:
                split_node = node["split"]
                self.check_v2_disallowed(swhere, split_node)
                self.validate_colors(swhere, split_node)
                self.validate_z_position_fields(swhere, split_node)
                self.validate_disabled(
                    swhere,
                    split_node,
                    is_substyle=is_substyle,
                    cell_type=cell_type,
                    in_override=False,
                )
                for k in ACTION_KEYS:
                    if k in split_node and split_node[k] is not None:
                        self.validate_action("%s/%s" % (swhere, k), split_node[k])
                if (
                    "animation" in split_node
                    and split_node["animation"] is not None
                    and not isinstance(split_node["animation"], list)
                ):
                    self.r.error(
                        "%s/animation" % swhere,
                        "必须是数组，写成单个字符串不会生效（若需清空请写 ~）",
                    )
                self.validate_state_overrides(
                    swhere, split_node, is_substyle=is_substyle
                )
                self.validate_states(
                    swhere, split_node, is_substyle=is_substyle, cell_type=cell_type
                )
                if node.get("animationType") is not None or split_node.get("animationType") is not None:
                    merged_anim = dict(node)
                    merged_anim.pop("split", None)
                    merged_anim.update(split_node)
                    if split_node.get("animationType") is not None:
                        self.validate_enum(swhere, split_node, "animationType", ANIMATION_TYPES)
                    split_referenced = set()
                    split_records = self._capture_animation_validation(
                        swhere, merged_anim, split_referenced, root_node=root_node
                    )
                    referenced.update(split_referenced)
                    for s_loc, s_msg, is_error in split_records:
                        suffix = s_loc[len(swhere) :] if s_loc.startswith(swhere) else s_loc
                        top_key = (
                            suffix.lstrip("/").split("/")[0].split("[")[0]
                            if suffix
                            else ""
                        )
                        if (suffix, s_msg, is_error) in parent_anim_diags and (
                            not top_key or top_key not in split_node
                        ):
                            continue
                        if is_error:
                            self.r.error(s_loc, s_msg)
                        else:
                            self.r.warn(s_loc, s_msg)

        for k in ACTION_KEYS:
            if k in node:
                self.validate_action("%s/%s" % (where, k), node[k])

        if "animation" in node and not isinstance(node["animation"], list):
            self.r.error("%s/animation" % where, "必须是数组，写成单个字符串不会生效")

    def validate_states(self, where, node, is_substyle=False, cell_type="button"):
        if "states" not in node or node["states"] is None:
            return
        states = node["states"]
        swhere = "%s/states" % where
        if self.schema_version < 2:
            self.r.error(
                swhere,
                "使用了 Schema v2 的 states，请在 config.yaml 顶层声明 schemaVersion: 2",
            )
        if not isinstance(states, list):
            self.r.error(swhere, "必须是数组")
            return
        if not is_substyle and cell_type != "button":
            self.r.warn(
                swhere,
                "states 仅作用于普通按键（type: button）、子样式与区域样式，写在集合视图节点上不会生效",
            )
        for idx, item in enumerate(states):
            iwhere = "%s[%d]" % (swhere, idx)
            if not isinstance(item, dict):
                self.r.error(iwhere, "states 规则项必须是映射")
                continue
            when = item.get("when")
            if not isinstance(when, dict) or not when:
                self.r.error("%s/when" % iwhere, "缺少非空 when 条件映射")
            else:
                self.validate_when("%s/when" % iwhere, when)

            self.check_v2_disallowed(iwhere, item)
            for k in ("size", "bounds", "type", "notification", "states"):
                if k in item:
                    self.r.warn(
                        "%s/%s" % (iwhere, k),
                        "该 Key 在 states 覆盖规则中会被忽略",
                    )
            self.validate_colors(iwhere, item)
            self.validate_z_position_fields(iwhere, item)
            self.validate_disabled(iwhere, item, in_override=True)
            for k in ACTION_KEYS:
                if k in item and item[k] is not None:
                    self.validate_action("%s/%s" % (iwhere, k), item[k])
            if (
                "animation" in item
                and item["animation"] is not None
                and not isinstance(item["animation"], list)
            ):
                self.r.error(
                    "%s/animation" % iwhere,
                    "必须是数组，写成单个字符串不会生效（若需清空请写 ~）",
                )
            self.validate_state_overrides(iwhere, item, is_substyle=False)
            if "split" in item and item["split"] is not None:
                if not isinstance(item["split"], dict):
                    self.r.error("%s/split" % iwhere, "必须是映射")
                else:
                    self.validate_state_override_fields(
                        "%s/split" % iwhere, item["split"], allow_split=False
                    )
            effective = [
                k
                for k in item
                if k not in ("when", "size", "bounds", "type", "notification", "states")
            ]
            if not effective:
                self.r.warn(iwhere, "states 规则没有定义任何有效覆盖字段")

    def validate_when(self, where, when):
        condition_count = 0
        for k, v in when.items():
            if k not in WHEN_RECOGNIZED_KEYS:
                self.r.error(
                    "%s/%s" % (where, k),
                    "when 包含未识别的条件键 `%s`" % k,
                )
                continue
            if k in WHEN_CONDITION_KEYS:
                condition_count += 1
            if k == "returnKeyType":
                vals = v if isinstance(v, list) else [v]
                if not vals or any(
                    not isinstance(x, int) or isinstance(x, bool) for x in vals
                ):
                    self.r.error(
                        "%s/returnKeyType" % where,
                        "必须是整数或整数数组，如 [1, 4, 7, 9, 10]",
                    )
            elif k == "lastAction":
                acts = as_list(v)
                if not acts:
                    self.r.error("%s/lastAction" % where, "动作不能为空")
                else:
                    for idx, act in enumerate(acts):
                        self.validate_action("%s/lastAction[%d]" % (where, idx), act)
            elif k in (
                "symbolicKeyboardLocked",
                "emojiKeyboardLocked",
                "hasText",
                "returnKeyEnabled",
                "rimeOptionValue",
            ):
                if not isinstance(v, bool):
                    self.r.error("%s/%s" % (where, k), "必须是布尔值 true 或 false")
            elif k in ("rimeSchema", "rimeSchemaName"):
                vals = v if isinstance(v, list) else [v]
                if not vals or any(not isinstance(x, str) or not x for x in vals):
                    self.r.error(
                        "%s/%s" % (where, k), "必须是非空字符串或非空字符串数组"
                    )
            elif k == "rimeOption":
                if isinstance(v, dict):
                    opt_name = v.get("name") or v.get("option")
                    if not isinstance(opt_name, str) or not opt_name:
                        self.r.error(
                            "%s/rimeOption" % where,
                            "子字典必须包含非空字符串 name（或 option）",
                        )
                    if (
                        "value" in v
                        and v["value"] is not None
                        and not isinstance(v["value"], bool)
                    ):
                        self.r.error(
                            "%s/rimeOption/value" % where, "必须是布尔值 true 或 false"
                        )
                elif not isinstance(v, str) or not v:
                    self.r.error(
                        "%s/rimeOption" % where,
                        "必须是非空字符串，或形如 { name: ..., value: true/false } 的映射",
                    )
            elif k == "skinState":
                if isinstance(v, dict):
                    skey = v.get("key") or v.get("name")
                    if not isinstance(skey, str) or not skey:
                        self.r.error(
                            "%s/skinState" % where,
                            "子字典必须包含非空字符串 key（或 name）",
                        )
                elif not isinstance(v, str) or not v:
                    self.r.error(
                        "%s/skinState" % where,
                        "必须是非空字符串，或形如 { key: ..., value: ... } 的映射",
                    )
        if condition_count == 0:
            self.r.error(where, "when 中没有任何有效条件谓词")

    def validate_state_overrides(self, where, node, is_substyle=False):
        for sk in STATE_OVERRIDE_KEYS:
            if sk not in node:
                continue
            block = node[sk]
            if block is None:
                continue  # 允许通过 `~` 显式清空经 `<<` 继承的状态覆盖块
            bwhere = "%s/%s" % (where, sk)
            if not isinstance(block, dict):
                self.r.error(bwhere, "状态覆盖块必须是映射")
                continue
            if is_substyle:
                self.r.warn(
                    bwhere,
                    "状态覆盖块仅作用于按键样式节点，写在 buttonStyleType 子样式节点上不会生效",
                )
            self.check_v2_disallowed(bwhere, block)
            effective = self.validate_state_override_fields(
                bwhere, block, allow_split=True
            )
            if not effective:
                self.r.warn(
                    bwhere,
                    "状态覆盖块为空或仅包含会被忽略的 Key，不会产生任何效果",
                )

    def validate_state_override_fields(self, where, block, allow_split=True):
        self.check_v2_disallowed(where, block)
        ignored_keys = (
            IGNORED_STATE_OVERRIDE_KEYS
            if allow_split
            else (IGNORED_STATE_OVERRIDE_KEYS | {"split"})
        )
        for k in sorted(ignored_keys):
            if k in block:
                self.r.warn(
                    "%s/%s" % (where, k),
                    "该 Key 在状态覆盖块中会被忽略（状态切换只原地刷新图层，不重算布局）",
                )
        self.validate_colors(where, block)
        self.validate_z_position_fields(where, block)
        self.validate_disabled(where, block, in_override=True)
        for k in ACTION_KEYS:
            if k in block and block[k] is not None:
                self.validate_action("%s/%s" % (where, k), block[k])
        if (
            "animation" in block
            and block["animation"] is not None
            and not isinstance(block["animation"], list)
        ):
            self.r.error(
                "%s/animation" % where,
                "必须是数组，写成单个字符串不会生效（若需清空请写 ~）",
            )

        effective = [
            k for k in block if k not in (IGNORED_STATE_OVERRIDE_KEYS | {"split"})
        ]
        if allow_split and "split" in block and block["split"] is not None:
            swhere = "%s/split" % where
            if not isinstance(block["split"], dict):
                self.r.error(swhere, "必须是映射")
            else:
                effective.extend(
                    self.validate_state_override_fields(
                        swhere, block["split"], allow_split=False
                    )
                )
        return effective

    def validate_enum(self, where, node, key, allowed):
        if key not in node:
            return
        v = node[key]
        if v is None:
            return
        if str(v) not in allowed:
            self.r.error(
                "%s/%s" % (where, key),
                "值 `%s` 不是合法枚举，可选：%s" % (v, " / ".join(allowed)),
            )

    def validate_z_position_fields(self, where, node):
        for zk in ("zPosition", "pressedZPosition"):
            if zk in node and node[zk] is not None and not is_number(node[zk]):
                self.r.error("%s/%s" % (where, zk), "必须是数值（或 ~ 清空）")

    def validate_appearance_primitives(self, where, node, is_animation=False):
        if not is_animation:
            self.validate_z_position_fields(where, node)
        if "rotation" in node and node["rotation"] is not None:
            if not is_number(node["rotation"]):
                self.r.error("%s/rotation" % where, "必须是数值（角度，顺时针为正）")
        if "masksToBounds" in node and node["masksToBounds"] is not None:
            if not isinstance(node["masksToBounds"], bool):
                self.r.error("%s/masksToBounds" % where, "必须是布尔值 true 或 false")
        if "aspectRatio" in node and node["aspectRatio"] is not None:
            if not is_number(node["aspectRatio"]) or node["aspectRatio"] <= 0:
                self.r.error("%s/aspectRatio" % where, "必须是大于 0 的数值")
        if "lowerEdgeHeight" in node and node["lowerEdgeHeight"] is not None:
            if not is_number(node["lowerEdgeHeight"]) or node["lowerEdgeHeight"] < 0:
                self.r.error("%s/lowerEdgeHeight" % where, "必须是非负数值")
        if "anchorPoint" in node and node["anchorPoint"] is not None:
            ap = node["anchorPoint"]
            if not isinstance(ap, dict) or any(
                k in ap and ap[k] is not None and not is_number(ap[k]) for k in ("x", "y")
            ):
                self.r.error("%s/anchorPoint" % where, "必须形如 { x: Float, y: Float }")
        if "cornerRadius" in node and node["cornerRadius"] is not None:
            cr = node["cornerRadius"]
            if isinstance(cr, str):
                if cr not in ("half", "50%"):
                    try:
                        if float(cr) < 0:
                            raise ValueError()
                    except ValueError:
                        self.r.error(
                            "%s/cornerRadius" % where,
                            "值 `%s` 无效，应为非负数值或 'half' / '50%%'" % cr,
                        )
            elif not is_number(cr) or cr < 0:
                self.r.error(
                    "%s/cornerRadius" % where,
                    "值 `%r` 无效，应为非负数值或 'half' / '50%%'" % (cr,),
                )
        if "highlightShadowRadius" in node and node["highlightShadowRadius"] is not None:
            if not is_number(node["highlightShadowRadius"]) or node["highlightShadowRadius"] < 0:
                self.r.error("%s/highlightShadowRadius" % where, "必须是非负数值")
        if "highlightShadowOpacity" in node and node["highlightShadowOpacity"] is not None:
            op = node["highlightShadowOpacity"]
            if not is_number(op) or op < 0 or op > 1:
                self.r.error("%s/highlightShadowOpacity" % where, "必须是 0.0~1.0 的数值")
        if "highlightShadowOffset" in node and node["highlightShadowOffset"] is not None:
            off = node["highlightShadowOffset"]
            if not isinstance(off, dict) or any(
                k in off and off[k] is not None and not is_number(off[k]) for k in ("x", "y")
            ):
                self.r.error("%s/highlightShadowOffset" % where, "必须形如 { x: Float, y: Float }")

    def validate_button_style_type(self, where, node, is_preedit_fg=False):
        t = node.get("buttonStyleType")
        if t is None:
            return

        if t == "systemImage":
            if not node.get("systemImageName"):
                self.r.error(
                    where, "buttonStyleType 为 systemImage，但缺少 systemImageName"
                )
        elif t == "assetImage":
            if not node.get("assetImageName"):
                self.r.error(
                    where, "buttonStyleType 为 assetImage，但缺少 assetImageName"
                )
        elif t == "fileImage":
            if node.get("normalImage") is None and node.get("highlightImage") is None:
                self.r.error(
                    where,
                    "buttonStyleType 为 fileImage，但既没有 normalImage 也没有 highlightImage",
                )
            for k in ("normalImage", "highlightImage"):
                img = node.get(k)
                if img is None:
                    continue
                if (
                    not isinstance(img, dict)
                    or not img.get("file")
                    or not img.get("image")
                ):
                    self.r.error(
                        "%s/%s" % (where, k),
                        "fileImage 需要同时提供 file 与 image 两个子 Key",
                    )
        elif t == "text":
            if "text" not in node and not is_preedit_fg:
                self.r.warn(
                    where,
                    "buttonStyleType 为 text，但没有 text，按键上不会显示任何文字",
                )

    def validate_candidate_filter_panel(self, where, panel):
        if not isinstance(panel, dict):
            self.r.error(where, "必须是映射")
            return
        part_keys = ("candidate", "stroke", "tool", "heading")
        state_keys = ("normal", "selected", "pressed")
        common_keys = ("backgroundColor", "textColor", "fontSize") + state_keys
        allowed_top = set(common_keys) | set(part_keys)

        def check_color_field(path, val):
            if val is None:
                return
            if not isinstance(val, str) or not COLOR_RE.match(val):
                self.r.error(
                    path, "颜色 `%r` 格式非法，应为 #RRGGBB 或 #RRGGBBAA" % (val,)
                )

        def check_part(path, obj, is_top=False):
            if not isinstance(obj, dict):
                self.r.error(path, "必须是映射")
                return
            allowed = allowed_top if is_top else set(common_keys)
            for k in obj:
                if k not in allowed:
                    self.r.warn("%s/%s" % (path, k), "未知的筛选面板样式 Key")
            for ck in ("backgroundColor", "textColor"):
                if ck in obj:
                    check_color_field("%s/%s" % (path, ck), obj[ck])
            if "fontSize" in obj and obj["fontSize"] is not None:
                fs = obj["fontSize"]
                if not is_number(fs) or fs <= 0:
                    self.r.error(
                        "%s/fontSize" % path,
                        "值 `%r` 无效，应为大于 0 的数字（不要带 pt 单位）" % (fs,),
                    )
            for sk in state_keys:
                if sk not in obj or obj[sk] is None:
                    continue
                st = obj[sk]
                swhere = "%s/%s" % (path, sk)
                if not isinstance(st, dict):
                    self.r.error(swhere, "必须是映射")
                    continue
                for k, v in st.items():
                    if k not in ("textColor", "backgroundColor"):
                        self.r.warn("%s/%s" % (swhere, k), "未知的状态颜色 Key")
                    else:
                        check_color_field("%s/%s" % (swhere, k), v)

        check_part(where, panel, is_top=True)
        for pk in part_keys:
            if pk in panel and panel[pk] is not None:
                check_part("%s/%s" % (where, pk), panel[pk], is_top=False)

    def validate_backdrop_style(self, rel, root_node, backdrop_ref_styles, side):
        raw = root_node.get("backdropStyle")
        where = "%s/backdropStyle" % rel
        if raw is None:
            return
        if isinstance(raw, str):
            ref_name = raw.strip()
            if not ref_name:
                self.r.error(where, "引用的背景样式名不能为空")
                return
            if ref_name == "backdropStyle":
                self.r.error(where, "禁止自引用 `backdropStyle`")
                return
            if ref_name not in root_node:
                self.r.error(where, "引用的背景样式 `%s` 不存在" % ref_name)
                return
            target = root_node[ref_name]
            if target is None:
                self.r.error(where, "引用的背景样式 `%s` 为空值" % ref_name)
                return
            if isinstance(target, str):
                self.r.error(
                    where,
                    "引用的背景样式 `%s` 为标量字符串，仅支持 1 层引用（禁止 2 层链式引用）"
                    % ref_name,
                )
                return
            if not isinstance(target, dict):
                self.r.error(where, "引用的背景样式 `%s` 必须是映射" % ref_name)
                return
            backdrop_ref_styles.add(ref_name)
            self._validate_backdrop_block(
                "%s/%s" % (rel, ref_name), target, side, allow_partial=False
            )
        elif isinstance(raw, dict):
            self._validate_backdrop_block(where, raw, side, allow_partial=False)
        else:
            self.r.error(where, "必须是映射或顶层背景样式名字符串")

    def _validate_backdrop_block(
        self, where, block, side, allow_partial=False, is_split=False, is_state_rule=False
    ):
        theme_param_keys = set(BACKDROP_THEMES) - {"none"}
        control_keys = {"theme", "overlayColor", "preferredFPS", "pauseInLowPowerMode"}
        allowed_keys = control_keys | theme_param_keys
        if not is_split:
            allowed_keys = allowed_keys | {"split"}
        if not allow_partial and not is_split and not is_state_rule:
            allowed_keys = allowed_keys | {"states"}
        if is_state_rule:
            allowed_keys = allowed_keys | {"when"}

        for k in block:
            if k == "split" and is_split:
                self.r.error("%s/split" % where, "split 块内禁止再嵌套 split")
            elif k == "states" and (is_split or is_state_rule):
                self.r.error("%s/states" % where, "split 或 states 规则内禁止再嵌套 states")
            elif k not in allowed_keys:
                self.r.warn("%s/%s" % (where, k), "未知的背景配置 Key")

        theme = block.get("theme")
        if theme is None:
            if not allow_partial:
                self.r.error("%s/theme" % where, "缺少必填字段 theme")
        elif not isinstance(theme, str) or theme not in BACKDROP_THEMES:
            self.r.error(
                "%s/theme" % where,
                "值 `%r` 不是合法背景主题，可选：%s" % (theme, " / ".join(BACKDROP_THEMES)),
            )

        if "overlayColor" in block and block["overlayColor"] is not None:
            ov = block["overlayColor"]
            if not isinstance(ov, str) or not COLOR_RE.match(ov):
                self.r.error(
                    "%s/overlayColor" % where,
                    "颜色 `%r` 格式非法，应为 #RRGGBB 或 #RRGGBBAA" % (ov,),
                )

        if "preferredFPS" in block and block["preferredFPS"] is not None:
            fps = block["preferredFPS"]
            if (
                isinstance(fps, bool)
                or not isinstance(fps, int)
                or fps not in BACKDROP_SUPPORTED_FPS
            ):
                self.r.error(
                    "%s/preferredFPS" % where,
                    "值 `%r` 无效，仅支持：%s"
                    % (fps, " / ".join(str(x) for x in BACKDROP_SUPPORTED_FPS)),
                )

        if "pauseInLowPowerMode" in block and block["pauseInLowPowerMode"] is not None:
            if not isinstance(block["pauseInLowPowerMode"], bool):
                self.r.error(
                    "%s/pauseInLowPowerMode" % where, "必须是布尔值 true 或 false"
                )

        for tk in sorted(theme_param_keys):
            if tk not in block or block[tk] is None:
                continue
            sub = block[tk]
            swhere = "%s/%s" % (where, tk)
            if not isinstance(sub, dict):
                self.r.error(swhere, "主题参数子字典必须是映射")
                continue
            self._validate_backdrop_theme_params(swhere, tk, sub, side)

        if not is_split and "split" in block and block["split"] is not None:
            sp = block["split"]
            swhere = "%s/split" % where
            if not isinstance(sp, dict):
                self.r.error(swhere, "split 覆盖块必须是映射")
            else:
                self._validate_backdrop_block(
                    swhere,
                    sp,
                    side,
                    allow_partial=True,
                    is_split=True,
                    is_state_rule=is_state_rule,
                )

        if (
            not allow_partial
            and not is_split
            and not is_state_rule
            and "states" in block
            and block["states"] is not None
        ):
            st = block["states"]
            stwhere = "%s/states" % where
            if not isinstance(st, list):
                self.r.error(stwhere, "states 必须是规则数组")
            else:
                for idx, item in enumerate(st):
                    iwhere = "%s[%d]" % (stwhere, idx)
                    if not isinstance(item, dict):
                        self.r.error(iwhere, "每条状态规则必须是映射")
                        continue
                    when = item.get("when")
                    if not isinstance(when, dict) or not when:
                        self.r.error("%s/when" % iwhere, "缺少非空 when 条件映射")
                    else:
                        self.validate_when("%s/when" % iwhere, when)
                    self._validate_backdrop_block(
                        iwhere,
                        item,
                        side,
                        allow_partial=True,
                        is_split=False,
                        is_state_rule=True,
                    )

    def _validate_backdrop_theme_params(self, where, theme_name, params, side):
        for ck in ("color", "accentColor", "traceColor", "backgroundColor"):
            if ck in params and params[ck] is not None:
                val = params[ck]
                if not isinstance(val, str) or not COLOR_RE.match(val):
                    self.r.error(
                        "%s/%s" % (where, ck),
                        "颜色 `%r` 格式非法，应为 #RRGGBB 或 #RRGGBBAA" % (val,),
                    )

        if "colors" in params and params["colors"] is not None:
            cols = params["colors"]
            if not isinstance(cols, list) or not cols:
                self.r.error("%s/colors" % where, "必须是非空颜色字符串数组")
            else:
                for idx, c in enumerate(cols):
                    if not isinstance(c, str) or not COLOR_RE.match(c):
                        self.r.error(
                            "%s/colors[%d]" % (where, idx),
                            "颜色 `%r` 格式非法，应为 #RRGGBB 或 #RRGGBBAA" % (c,),
                        )

        if theme_name == "diffuseAurora":
            shape = params.get("shape")
            if shape is not None and (
                not isinstance(shape, str) or shape not in ("orbs", "curtain")
            ):
                self.r.error(
                    "%s/shape" % where,
                    "值 `%r` 无效，可选：orbs / curtain" % (shape,),
                )
        elif theme_name == "staticImage":
            mode = params.get("contentMode")
            if mode is not None and (
                not isinstance(mode, str)
                or mode not in ("aspectFill", "aspectFit", "scaleToFill", "tile")
            ):
                self.r.error(
                    "%s/contentMode" % where,
                    "值 `%r` 无效，可选：aspectFill / aspectFit / scaleToFill / tile" % (mode,),
                )
            if "file" in params and params["file"] is not None:
                fname = params["file"]
                if not isinstance(fname, str):
                    self.r.error("%s/file" % where, "必须是图片文件名字符串")
                elif fname.strip() and side in ("light", "dark"):
                    res_path = os.path.join(self.root, side, "resources", fname.strip())
                    if not os.path.isfile(res_path):
                        self.r.error(
                            "%s/file" % where,
                            "背景图片不存在：%s/resources/%s" % (side, fname.strip()),
                        )
        elif theme_name == "macintosh":
            motion = params.get("motion")
            if motion is not None and (
                not isinstance(motion, str)
                or motion not in ("parallax", "glide", "static")
            ):
                self.r.error(
                    "%s/motion" % where,
                    "值 `%r` 无效，可选：parallax / glide / static" % (motion,),
                )
            density = params.get("density")
            if density is not None and (
                not isinstance(density, str)
                or density not in ("sparse", "balanced", "rich")
            ):
                self.r.error(
                    "%s/density" % where,
                    "值 `%r` 无效，可选：sparse / balanced / rich" % (density,),
                )
            icon_scale = params.get("iconScale")
            if icon_scale is not None:
                if (
                    isinstance(icon_scale, bool)
                    or not isinstance(icon_scale, (int, float))
                    or icon_scale < 0.4
                    or icon_scale > 1.5
                ):
                    self.r.error(
                        "%s/iconScale" % where,
                        "值 `%r` 无效，范围应为 0.4~1.5" % (icon_scale,),
                    )
            speed = params.get("speed")
            if speed is not None:
                if (
                    isinstance(speed, bool)
                    or not isinstance(speed, (int, float))
                    or speed < 0.0
                    or speed > 2.0
                ):
                    self.r.error(
                        "%s/speed" % where,
                        "值 `%r` 无效，范围应为 0.0~2.0" % (speed,),
                    )
            scanlines = params.get("showsScanlines")
            if scanlines is not None and not isinstance(scanlines, bool):
                self.r.error("%s/showsScanlines" % where, "必须是布尔值")
            shuffles_scenes = params.get("shufflesScenes")
            if shuffles_scenes is not None and not isinstance(shuffles_scenes, bool):
                self.r.error("%s/shufflesScenes" % where, "必须是布尔值")
            scenes = params.get("scenes")
            if scenes is not None:
                allowed_scenes = (
                    "boot",
                    "welcome",
                    "calculator",
                    "controlPanel",
                    "icons",
                    "custom",
                )
                if not isinstance(scenes, list) or not scenes:
                    self.r.error("%s/scenes" % where, "必须是非空场景名字符串数组")
                else:
                    for idx, sc in enumerate(scenes):
                        if not isinstance(sc, str) or sc not in allowed_scenes:
                            self.r.error(
                                "%s/scenes[%d]" % (where, idx),
                                "场景 `%r` 无效，可选：%s"
                                % (sc, " / ".join(allowed_scenes)),
                            )
            text_val = params.get("text")
            if text_val is not None and not isinstance(text_val, str):
                self.r.error("%s/text" % where, "必须是字符串")
            files_val = params.get("files")
            if files_val is not None:
                if not isinstance(files_val, list):
                    self.r.error("%s/files" % where, "必须是图片文件名字符串数组")
                else:
                    for idx, fname in enumerate(files_val):
                        if not isinstance(fname, str) or not fname.strip():
                            self.r.error(
                                "%s/files[%d]" % (where, idx),
                                "必须是非空图片文件名字符串",
                            )
                            continue
                        clean_name = fname.strip()
                        if "/" in clean_name or "\\" in clean_name or ".." in clean_name:
                            self.r.error(
                                "%s/files[%d]" % (where, idx),
                                "文件名 `%s` 不允许包含路径分隔符或上级目录" % clean_name,
                            )
                            continue
                        if side in ("light", "dark"):
                            res_path = os.path.join(
                                self.root, side, "resources", clean_name
                            )
                            if not os.path.isfile(res_path):
                                self.r.error(
                                    "%s/files[%d]" % (where, idx),
                                    "自定义背景图片不存在：%s/resources/%s"
                                    % (side, clean_name),
                                )
            patterns_val = params.get("patterns")
            if patterns_val is not None:
                if not isinstance(patterns_val, list) or not patterns_val:
                    self.r.error("%s/patterns" % where, "必须是非空二维 ASCII 点阵数组")
                else:
                    for idx, matrix in enumerate(patterns_val):
                        if (
                            not isinstance(matrix, list)
                            or not matrix
                            or any(not isinstance(row, str) for row in matrix)
                        ):
                            self.r.error(
                                "%s/patterns[%d]" % (where, idx),
                                "每组点阵必须是非空字符串数组",
                            )
        elif theme_name == "matrixRain":
            allowed_matrix_keys = {
                "preset",
                "charset",
                "color",
                "colors",
                "backgroundColor",
                "columnCount",
                "speed",
                "glyphScale",
                "trailLength",
                "shufflesColumns",
                "text",
            }
            for k in params:
                if k not in allowed_matrix_keys:
                    self.r.warn("%s/%s" % (where, k), "未知的 matrixRain 背景参数 Key")
            preset = params.get("preset")
            if preset is not None and (
                not isinstance(preset, str)
                or preset
                not in (
                    "matrixGreen",
                    "amberCyan",
                    "cyberBlue",
                    "crimsonAlert",
                    "goldMatrix",
                    "violetTerminal",
                )
            ):
                self.r.error(
                    "%s/preset" % where,
                    "值 `%r` 无效，可选：matrixGreen / amberCyan / cyberBlue / crimsonAlert / goldMatrix / violetTerminal"
                    % (preset,),
                )
            charset = params.get("charset")
            if charset is not None and (
                not isinstance(charset, str)
                or charset not in ("hexAscii", "binary", "bagua")
            ):
                self.r.error(
                    "%s/charset" % where,
                    "值 `%r` 无效，可选：hexAscii / binary / bagua" % (charset,),
                )
            col_count = params.get("columnCount")
            if col_count is not None:
                if (
                    isinstance(col_count, bool)
                    or not isinstance(col_count, int)
                    or col_count < 10
                    or col_count > 24
                ):
                    self.r.error(
                        "%s/columnCount" % where,
                        "值 `%r` 无效，应为 10~24 整数" % (col_count,),
                    )
            speed = params.get("speed")
            if speed is not None:
                if (
                    isinstance(speed, bool)
                    or not isinstance(speed, (int, float))
                    or speed < 0.0
                    or speed > 3.0
                ):
                    self.r.error(
                        "%s/speed" % where,
                        "值 `%r` 无效，范围应为 0.0~3.0" % (speed,),
                    )
            glyph_scale = params.get("glyphScale")
            if glyph_scale is not None:
                if (
                    isinstance(glyph_scale, bool)
                    or not isinstance(glyph_scale, (int, float))
                    or glyph_scale < 0.7
                    or glyph_scale > 1.4
                ):
                    self.r.error(
                        "%s/glyphScale" % where,
                        "值 `%r` 无效，范围应为 0.7~1.4" % (glyph_scale,),
                    )
            trail_length = params.get("trailLength")
            if trail_length is not None:
                if (
                    isinstance(trail_length, bool)
                    or not isinstance(trail_length, (int, float))
                    or trail_length < 0.4
                    or trail_length > 1.5
                ):
                    self.r.error(
                        "%s/trailLength" % where,
                        "值 `%r` 无效，范围应为 0.4~1.5" % (trail_length,),
                    )
            shuffles_cols = params.get("shufflesColumns")
            if shuffles_cols is not None and not isinstance(shuffles_cols, bool):
                self.r.error("%s/shufflesColumns" % where, "必须是布尔值")
            text_val = params.get("text")
            if text_val is not None and not isinstance(text_val, str):
                self.r.error("%s/text" % where, "必须是字符串")
            cols_val = params.get("colors")
            if isinstance(cols_val, list) and len(cols_val) > 4:
                self.r.error(
                    "%s/colors" % where,
                    "最多支持 4 种颜色（当前 %d 种）" % len(cols_val),
                )
        elif theme_name == "circuit":
            allowed_circuit_keys = {
                "preset",
                "color",
                "accentColor",
                "traceColor",
                "backgroundColor",
                "density",
                "speed",
                "pulseLength",
                "seed",
                "showsChip",
                "chipText",
                "text",
            }
            for k in params:
                if k not in allowed_circuit_keys:
                    self.r.warn("%s/%s" % (where, k), "未知的 circuit 背景参数 Key")
            preset = params.get("preset")
            if preset is not None and (
                not isinstance(preset, str)
                or preset
                not in (
                    "cyberCyan",
                    "blackGold",
                    "classicGreen",
                    "crimsonCore",
                    "minimalSilver",
                )
            ):
                self.r.error(
                    "%s/preset" % where,
                    "值 `%r` 无效，可选：cyberCyan / blackGold / classicGreen / crimsonCore / minimalSilver"
                    % (preset,),
                )
            density = params.get("density")
            if density is not None and (
                not isinstance(density, str)
                or density not in ("minimal", "standard", "dense")
            ):
                self.r.error(
                    "%s/density" % where,
                    "值 `%r` 无效，可选：minimal / standard / dense" % (density,),
                )
            speed = params.get("speed")
            if speed is not None:
                if (
                    isinstance(speed, bool)
                    or not isinstance(speed, (int, float))
                    or speed < 0.0
                    or speed > 3.0
                ):
                    self.r.error(
                        "%s/speed" % where,
                        "值 `%r` 无效，范围应为 0.0~3.0" % (speed,),
                    )
            pulse_len = params.get("pulseLength")
            if pulse_len is not None:
                if (
                    isinstance(pulse_len, bool)
                    or not isinstance(pulse_len, (int, float))
                    or pulse_len < 0.08
                    or pulse_len > 0.35
                ):
                    self.r.error(
                        "%s/pulseLength" % where,
                        "值 `%r` 无效，范围应为 0.08~0.35" % (pulse_len,),
                    )
            seed_val = params.get("seed")
            if seed_val is not None:
                if isinstance(seed_val, bool) or not isinstance(seed_val, int) or seed_val < 0:
                    self.r.error("%s/seed" % where, "值 `%r` 无效，应为非负整数" % (seed_val,))
            shows_chip = params.get("showsChip")
            if shows_chip is not None and not isinstance(shows_chip, bool):
                self.r.error("%s/showsChip" % where, "必须是布尔值")
            for tk in ("chipText", "text"):
                tv = params.get(tk)
                if tv is not None and not isinstance(tv, str):
                    self.r.error("%s/%s" % (where, tk), "必须是字符串")

    def validate_colors(self, where, node):
        for k, v in node.items():
            if not isinstance(k, str):
                continue
            if not (
                k.lower().endswith("color")
                or k.lower().endswith("colors")
                or k in ("normalColor", "highlightColor")
            ):
                continue
            for c in as_list(v):
                if not isinstance(c, str):
                    continue
                if not COLOR_RE.match(c):
                    self.r.error(
                        "%s/%s" % (where, k),
                        "颜色 `%s` 格式非法，应为 #RRGGBB 或 #RRGGBBAA" % c,
                    )

    def validate_notification(self, where, node):
        t = node.get("notificationType")
        if t is None:
            return

        if t == "rime":
            rt = node.get("rimeNotificationType")
            if rt is None:
                self.r.error(
                    where, "notificationType 为 rime，但缺少 rimeNotificationType"
                )
            elif rt == "optionChanged":
                if not node.get("rimeOptionName"):
                    self.r.error(
                        where,
                        "rimeNotificationType 为 optionChanged，但缺少 rimeOptionName",
                    )
                if "rimeOptionValue" not in node:
                    self.r.error(
                        where,
                        "rimeNotificationType 为 optionChanged，但缺少 rimeOptionValue",
                    )
            elif rt == "schemaChanged":
                if (
                    node.get("rimeSchemaID") is None
                    and node.get("rimeSchemaName") is None
                ):
                    self.r.error(
                        where,
                        "rimeNotificationType 为 schemaChanged，但 rimeSchemaID 与 rimeSchemaName 都没有提供",
                    )
        elif t == "keyboardAction":
            if not node.get("notificationKeyboardAction"):
                self.r.error(
                    where,
                    "notificationType 为 keyboardAction，但缺少 notificationKeyboardAction",
                )
        elif t == "returnKeyType":
            rk = node.get("returnKeyType")
            if rk is None:
                self.r.error(
                    where, "notificationType 为 returnKeyType，但缺少 returnKeyType"
                )
            elif not isinstance(rk, list) or any(
                not isinstance(x, int) or isinstance(x, bool) for x in rk
            ):
                self.r.error("%s/returnKeyType" % where, "必须是整数数组，如 [1, 4, 7]")
        elif t == "preeditChanged":
            self.r.warn(
                where,
                "`notificationType: preeditChanged` 已废弃（加载后按需自动归并为按键的 `preediting` 覆盖块），"
                "新皮肤请改用按键上的 `preediting` 覆盖块",
            )

        if (
            t != "preeditChanged"
            and node.get("backgroundStyle") is None
            and node.get("foregroundStyle") is None
        ):
            self.r.warn(where, "通知节点没有定义任何样式，命中后按键会显示为空白")

    def validate_animation(self, where, node, referenced, root_node=None):
        t = node.get("animationType")
        if t is None:
            return
        if t in ("cartoon", "physics"):
            imgs = node.get("images")
            if not isinstance(imgs, list) or not imgs:
                self.r.error(
                    where, "animationType 为 %s，但 images 为空，动画不会播放" % t
                )
        if "zPosition" in node and node["zPosition"] is not None:
            zp = node["zPosition"]
            if not is_number(zp) and str(zp) not in ("above", "below"):
                self.r.error(
                    "%s/zPosition" % where,
                    "值 `%s` 无效，应为数值、above 或 below" % zp,
                )
        if t == "transform":
            self.validate_enum(where, node, "trigger", ANIMATION_TRIGGERS)
            self.validate_enum(where, node, "positionUnit", POSITION_UNITS)
            for tkey in ("timing", "releaseTiming"):
                timing = node.get(tkey)
                if isinstance(timing, list):
                    if len(timing) != 4 or not all(is_number(v) for v in timing):
                        self.r.error(
                            "%s/%s" % (where, tkey),
                            "写成数组时必须是 4 个数的三次贝塞尔控制点，如 [0.34, 1.56, 0.64, 1]",
                        )
                elif timing is not None:
                    self.validate_enum(where, node, tkey, TIMING_FUNCTIONS)
            if "completePressOnTap" in node and node["completePressOnTap"] is not None:
                if not isinstance(node["completePressOnTap"], bool):
                    self.r.error("%s/completePressOnTap" % where, "必须是布尔值 true 或 false")
                elif node["completePressOnTap"] and not node.get("holdUntilRelease"):
                    self.r.warn(
                        "%s/completePressOnTap" % where,
                        "completePressOnTap 仅在 holdUntilRelease: true 时生效",
                    )
            target = node.get("target")
            if target is not None:
                if isinstance(target, str):
                    if target:
                        referenced.add(target)
                    else:
                        self.r.error("%s/target" % where, "样式名不能为空")
                elif isinstance(target, list):
                    if not target or any(not isinstance(item, str) or not item for item in target):
                        self.r.error("%s/target" % where, "写成数组时必须是非空字符串列表")
                    else:
                        referenced.update(target)
                else:
                    self.r.error("%s/target" % where, "必须是样式名字符串或字符串数组")
            moved = any(
                node.get(k) is not None
                for k in ("startPosition", "endPosition", "startScale", "endScale")
            )
            if not moved and not node.get("useOpacity") and not node.get("useRotation"):
                self.r.warn(
                    where,
                    "transform 动画没有设置任何位移 / 缩放 / 旋转 / 透明度，不会有可见效果",
                )
            if node.get("detached") and not node.get("target"):
                self.r.warn(
                    where,
                    "transform 用了 detached 但没有 target，会把整个按键复制一份浮起来",
                )
            if node.get("holdUntilRelease"):
                for key in ("trigger", "detached"):
                    if node.get(key) is not None:
                        self.r.warn(
                            "%s/%s" % (where, key),
                            "holdUntilRelease 开启时该项不生效（按下与抬起都要处理）",
                        )
            for key in ("startScale", "endScale"):
                v = node.get(key)
                if v is None:
                    continue
                if isinstance(v, dict):  # { x: , y: } 分轴缩放
                    bad = [
                        k
                        for k in ("x", "y")
                        if k in v and (not isinstance(v[k], (int, float)) or v[k] <= 0)
                    ]
                    if bad:
                        self.r.error(
                            "%s/%s" % (where, key), "x / y 必须是大于 0 的数值"
                        )
                elif not isinstance(v, (int, float)) or v <= 0:
                    self.r.error(
                        "%s/%s" % (where, key), "必须是大于 0 的数值，或 { x:, y: }"
                    )
        elif t in ("marquee", "breathe", "patrol"):
            target = node.get("target")
            target_names = []
            if target is None:
                self.r.error(
                    "%s/target" % where,
                    "animationType 为 %s 时必须显式指定 target 子层样式名" % t,
                )
            elif isinstance(target, str):
                if target:
                    target_names = [target]
                    referenced.add(target)
                else:
                    self.r.error("%s/target" % where, "样式名不能为空")
            elif isinstance(target, list):
                if not target or any(not isinstance(item, str) or not item for item in target):
                    self.r.error("%s/target" % where, "写成数组时必须是非空字符串列表")
                else:
                    target_names = list(target)
                    referenced.update(target)
            else:
                self.r.error("%s/target" % where, "必须是样式名字符串或字符串数组")

            self.validate_enum(where, node, "phaseMode", AMBIENT_PHASE_MODES)
            max_dur = 180000 if t == "patrol" else 30000
            if "duration" in node and node["duration"] is not None:
                d = node["duration"]
                if not is_number(d):
                    self.r.error("%s/duration" % where, "必须是数值（毫秒）")
                elif d < 300 or d > max_dur:
                    self.r.warn(
                        "%s/duration" % where,
                        "建议设置在 300~%dms，超出范围将自动钳位" % max_dur,
                    )
            if "preferredFPS" in node and node["preferredFPS"] is not None:
                fps = node["preferredFPS"]
                if not isinstance(fps, int) or isinstance(fps, bool) or fps not in AMBIENT_FPS_TIERS:
                    self.r.warn(
                        "%s/preferredFPS" % where,
                        "仅支持 %s 档位，其余值将回落默认 20fps"
                        % " / ".join(str(x) for x in AMBIENT_FPS_TIERS),
                    )
            if "phaseSpread" in node and node["phaseSpread"] is not None:
                ps = node["phaseSpread"]
                if not is_number(ps):
                    self.r.error("%s/phaseSpread" % where, "必须是数值（-3.0~3.0）")
                elif ps < -3.0 or ps > 3.0:
                    self.r.warn("%s/phaseSpread" % where, "超出 -3.0~3.0，将自动钳位")
            if "phaseOrigin" in node and node["phaseOrigin"] is not None:
                po = node["phaseOrigin"]
                if not isinstance(po, dict) or not is_number(po.get("x")) or not is_number(po.get("y")):
                    self.r.error("%s/phaseOrigin" % where, "必须形如 { x: Float, y: Float }")
            if "phaseOffset" in node and node["phaseOffset"] is not None:
                if not is_number(node["phaseOffset"]):
                    self.r.error("%s/phaseOffset" % where, "必须是数值（毫秒）")
            for bk in ("pauseWhileHighlighted", "pauseInLowPowerMode"):
                if bk in node and node[bk] is not None and not isinstance(node[bk], bool):
                    self.r.error("%s/%s" % (where, bk), "必须是布尔值 true 或 false")

            if t == "marquee":
                self.validate_enum(where, node, "direction", MARQUEE_DIRECTIONS)
                wl = node.get("wavelength", 1.0)
                if "wavelength" in node and node["wavelength"] is not None:
                    if not is_number(wl):
                        self.r.error("%s/wavelength" % where, "必须是数值（0.25~3.0）")
                        wl = 1.0
                    elif wl < 0.25 or wl > 3.0:
                        self.r.warn("%s/wavelength" % where, "超出 0.25~3.0，将自动钳位")
                colors = node.get("colors")
                color_count = None
                if colors is not None:
                    if not isinstance(colors, list) or len(colors) < 2:
                        self.r.error("%s/colors" % where, "marquee 显式指定 colors 时至少需要 2 个颜色")
                    else:
                        color_count = len(colors)
                if "visibleStops" in node and node["visibleStops"] is not None:
                    vs = node["visibleStops"]
                    if not isinstance(vs, int) or isinstance(vs, bool):
                        self.r.error("%s/visibleStops" % where, "必须是整数（5~25）")
                    elif vs < 5 or vs > 25:
                        self.r.warn("%s/visibleStops" % where, "超出 5~25，将自动钳位")
                if isinstance(root_node, dict):
                    for tname in target_names:
                        tdef = root_node.get(tname)
                        if not isinstance(tdef, dict):
                            continue
                        if tdef.get("buttonStyleType") != "geometry":
                            self.r.warn(
                                "%s/target" % where,
                                "marquee 目标 `%s` 不是 geometry 子层，将被静默跳过" % tname,
                            )
                            continue
                        eff_wl = wl
                        if tdef.get("colorGradientType") == "conic":
                            if is_number(wl) and (wl < 1.0 or abs(wl - round(wl)) > 1e-6):
                                self.r.warn(
                                    "%s/wavelength" % where,
                                    "目标 `%s` 为 conic 锥形渐变，非整数 wavelength（%r）将自动取整为正整数以保证 0°/360° 无缝闭合"
                                    % (tname, wl),
                                )
                            eff_wl = max(1.0, round(wl)) if is_number(wl) else 1.0
                        eff_colors = color_count
                        if eff_colors is None:
                            nc = tdef.get("normalColor")
                            eff_colors = len(nc) if isinstance(nc, list) else 0
                        if eff_colors < 2:
                            self.r.warn(
                                "%s/colors" % where,
                                "marquee 未配置 colors 且目标 `%s` 的 normalColor 不足 2 色，动画将被跳过"
                                % tname,
                            )
                        elif (
                            "visibleStops" in node
                            and isinstance(node["visibleStops"], int)
                            and not isinstance(node["visibleStops"], bool)
                        ):
                            import math

                            min_stops = min(
                                max(int(math.ceil(2.0 * eff_colors * eff_wl)) + 1, 5), 25
                            )
                            if node["visibleStops"] < min_stops:
                                self.r.warn(
                                    "%s/visibleStops" % where,
                                    "visibleStops（%d）低于推荐抗混叠下限 %d（%d 色 × wavelength %.2f），平移时可能出现混叠闪烁"
                                    % (node["visibleStops"], min_stops, eff_colors, eff_wl),
                                )
            elif t == "patrol":
                self.validate_enum(where, node, "role", PATROL_ROLES)
                self.validate_enum(where, node, "positionUnit", POSITION_UNITS)
                if "restRatio" in node and node["restRatio"] is not None:
                    rr = node["restRatio"]
                    if not is_number(rr):
                        self.r.error("%s/restRatio" % where, "必须是数值（0.0~0.92）")
                    elif rr < 0.0 or rr > 0.92:
                        self.r.warn("%s/restRatio" % where, "超出 0.0~0.92，将自动钳位")
                if "distance" in node and node["distance"] is not None:
                    if not is_number(node["distance"]):
                        self.r.error("%s/distance" % where, "必须是数值")
                waypoints = node.get("waypoints")
                if "waypoints" in node and waypoints is not None:
                    if not isinstance(waypoints, list) or len(waypoints) < 2:
                        self.r.error(
                            "%s/waypoints" % where, "必须是至少包含 2 个数值的数组（最多 16 个驻点）"
                        )
                    else:
                        if len(waypoints) > 16:
                            self.r.warn(
                                "%s/waypoints" % where, "超过 16 个驻点，超出部分将被忽略"
                            )
                        for idx, wp in enumerate(waypoints):
                            if not is_number(wp):
                                self.r.error(
                                    "%s/waypoints[%d]" % (where, idx), "驻点偏移必须是数值"
                                )
                            elif abs(wp) > 2000.0:
                                self.r.warn(
                                    "%s/waypoints[%d]" % (where, idx),
                                    "超出 -2000~2000，将自动钳位",
                                )
                if "strideCount" in node and node["strideCount"] is not None:
                    sc = node["strideCount"]
                    if not isinstance(sc, int) or isinstance(sc, bool):
                        self.r.error("%s/strideCount" % where, "必须是整数（1~12）")
                    elif sc < 1 or sc > 12:
                        self.r.warn("%s/strideCount" % where, "超出 1~12，将自动钳位")
                if "stepBounce" in node and node["stepBounce"] is not None:
                    sb = node["stepBounce"]
                    if not is_number(sb):
                        self.r.error("%s/stepBounce" % where, "必须是数值（>= 0）")
                    elif sb < 0:
                        self.r.warn("%s/stepBounce" % where, "为负数，将自动钳位为 0")
                for bk in ("flipOnReturn", "pauseWhilePreediting"):
                    if bk in node and node[bk] is not None and not isinstance(node[bk], bool):
                        self.r.error("%s/%s" % (where, bk), "必须是布尔值 true 或 false")
                side = where.split("/")[0] if "/" in where else ""
                atlas_cache = self._patrol_atlas_cache

                def _validate_patrol_frame(item_where, item):
                    if isinstance(item, str):
                        if not item.strip():
                            self.r.error(item_where, "图片文件名不能为空")
                        elif side in ("light", "dark"):
                            res_path = os.path.join(
                                self.root, side, "resources", item.strip()
                            )
                            if not os.path.isfile(res_path):
                                self.r.error(
                                    item_where,
                                    "行走帧图片不存在：%s/resources/%s"
                                    % (side, item.strip()),
                                )
                    elif isinstance(item, dict):
                        f = item.get("file")
                        im = item.get("image")
                        if (
                            not isinstance(f, str)
                            or not f.strip()
                            or not isinstance(im, str)
                            or not im.strip()
                        ):
                            self.r.error(
                                item_where,
                                "图集切片项需要同时提供非空 file 与 image",
                            )
                        elif side in ("light", "dark"):
                            atlas_key = (side, f.strip())
                            if atlas_key not in atlas_cache:
                                atlas_yaml = os.path.join(
                                    self.root,
                                    side,
                                    "resources",
                                    "%s.yaml" % f.strip(),
                                )
                                if not os.path.isfile(atlas_yaml):
                                    atlas_cache[atlas_key] = None
                                else:
                                    try:
                                        atlas_cache[atlas_key] = load_yaml(atlas_yaml)
                                    except YamlError:
                                        atlas_cache[atlas_key] = {}
                            atlas_doc = atlas_cache[atlas_key]
                            if atlas_doc is None:
                                self.r.error(
                                    item_where,
                                    "图集描述文件不存在：%s/resources/%s.yaml"
                                    % (side, f.strip()),
                                )
                            elif isinstance(atlas_doc, dict):
                                imgs_map = (
                                    atlas_doc.get("images")
                                    if isinstance(atlas_doc.get("images"), dict)
                                    else atlas_doc
                                )
                                if im.strip() not in imgs_map:
                                    self.r.error(
                                        item_where,
                                        "图集 %s.yaml 中不存在切片 `%s`"
                                        % (f.strip(), im.strip()),
                                    )
                    else:
                        self.r.error(
                            item_where,
                            "必须为图片文件名字符串或 { file, image } 图集切片映射",
                        )

                role = node.get("role") or "carry"
                walk_images = node.get("walkImages")
                if role == "walk" or walk_images is not None:
                    if not isinstance(walk_images, list) or not walk_images:
                        if role == "walk":
                            self.r.warn(
                                "%s/walkImages" % where,
                                "patrol role 为 walk 时建议提供非空 walkImages 帧序列",
                            )
                        else:
                            self.r.error("%s/walkImages" % where, "必须是非空数组")
                    else:
                        for idx, item in enumerate(walk_images):
                            _validate_patrol_frame("%s/walkImages[%d]" % (where, idx), item)
                if "turnImage" in node and node["turnImage"] is not None:
                    _validate_patrol_frame("%s/turnImage" % where, node["turnImage"])

                act_images = node.get("actImages")
                if role == "act" or act_images is not None:
                    if not isinstance(act_images, list) or not act_images:
                        if role == "act":
                            self.r.warn(
                                "%s/actImages" % where,
                                "patrol role 为 act 时建议提供非空 actImages 帧序列",
                            )
                        else:
                            self.r.error("%s/actImages" % where, "必须是非空数组")
                    else:
                        if len(act_images) > 32:
                            self.r.warn(
                                "%s/actImages" % where,
                                "超过 32 帧，超出部分将被忽略",
                            )
                        for idx, item in enumerate(act_images):
                            _validate_patrol_frame("%s/actImages[%d]" % (where, idx), item)

                act_segments = node.get("actSegments")
                if "actSegments" in node and act_segments is not None:
                    if not isinstance(act_segments, list):
                        self.r.error("%s/actSegments" % where, "必须是驻点索引整数数组")
                    else:
                        for idx, seg in enumerate(act_segments):
                            if not isinstance(seg, int) or isinstance(seg, bool):
                                self.r.error(
                                    "%s/actSegments[%d]" % (where, idx),
                                    "驻点索引必须是整数（0~15）",
                                )
                            elif seg < 0 or seg > 15:
                                self.r.warn(
                                    "%s/actSegments[%d]" % (where, idx),
                                    "超出 0~15，将自动钳位",
                                )

                act_range = node.get("actRange")
                if "actRange" in node and act_range is not None:
                    if not isinstance(act_range, dict):
                        self.r.error("%s/actRange" % where, "必须是包含 start / end 的映射")
                    else:
                        ar_start = act_range.get("start")
                        ar_end = act_range.get("end")
                        for rk, rv in (("start", ar_start), ("end", ar_end)):
                            if rv is not None:
                                if not is_number(rv):
                                    self.r.error(
                                        "%s/actRange/%s" % (where, rk),
                                        "必须是 0.0~1.0 的数值",
                                    )
                                elif rv < 0.0 or rv > 1.0:
                                    self.r.warn(
                                        "%s/actRange/%s" % (where, rk),
                                        "超出 0.0~1.0，将自动钳位",
                                    )
                        if (
                            is_number(ar_start)
                            and is_number(ar_end)
                            and ar_end <= ar_start
                        ):
                            self.r.warn(
                                "%s/actRange" % where,
                                "end 不大于 start，停驻动作窗口为空",
                            )

                if "actCycles" in node and node["actCycles"] is not None:
                    ac = node["actCycles"]
                    if not isinstance(ac, int) or isinstance(ac, bool):
                        self.r.error("%s/actCycles" % where, "必须是整数（1~16）")
                    elif ac < 1 or ac > 16:
                        self.r.warn("%s/actCycles" % where, "超出 1~16，将自动钳位")

                def _patrol_segment_count(wps):
                    if isinstance(wps, list):
                        nums = [v for v in wps[:16] if is_number(v)]
                        if len(nums) >= 2:
                            return len(nums)
                    return 2

                def _patrol_horizontal_motion(wps, dist):
                    if isinstance(wps, list):
                        nums = [v for v in wps[:16] if is_number(v)]
                        if len(nums) >= 2:
                            return any(
                                abs(nums[(i + 1) % len(nums)] - nums[i]) > 1e-4
                                for i in range(len(nums))
                            )
                    return is_number(dist) and abs(dist) > 1e-4

                def _patrol_has_active_act_segment(r, wps, rr_v, segs, ar):
                    eff_rr = rr_v if is_number(rr_v) else 0.70
                    if eff_rr <= 1e-4:
                        return False
                    if isinstance(ar, dict):
                        s_v = ar.get("start", 0.20)
                        e_v = ar.get("end", 0.85)
                        if is_number(s_v) and is_number(e_v) and e_v - s_v <= 1e-4:
                            return False
                    seg_count = _patrol_segment_count(wps)
                    if r == "rest":
                        if not isinstance(segs, list) or not segs:
                            return False
                        clamped = {
                            min(max(s, 0), 15)
                            for s in segs
                            if isinstance(s, int) and not isinstance(s, bool)
                        }
                        return any(i in clamped for i in range(seg_count))
                    if r == "act":
                        if segs is None:
                            return True
                        if not isinstance(segs, list) or not segs:
                            return False
                        clamped = {
                            min(max(s, 0), 15)
                            for s in segs
                            if isinstance(s, int) and not isinstance(s, bool)
                        }
                        return any(i in clamped for i in range(seg_count))
                    return False

                def _patrol_has_effective_motion(
                    r, wps, dist, rr_v, sb_v, wimgs, timg, segs, ar, aimgs
                ):
                    if _patrol_horizontal_motion(wps, dist):
                        return True
                    if r == "rest":
                        return _patrol_has_active_act_segment(r, wps, rr_v, segs, ar)
                    if r == "walk":
                        eff_rr = rr_v if is_number(rr_v) else 0.70
                        return (1.0 - eff_rr > 1e-4) and (
                            (is_number(sb_v) and sb_v > 1e-4)
                            or (isinstance(wimgs, list) and len(wimgs) >= 1)
                            or (timg is not None)
                        )
                    if r == "act":
                        return _patrol_has_active_act_segment(r, wps, rr_v, segs, ar) and (
                            (is_number(sb_v) and sb_v > 1e-4)
                            or (isinstance(aimgs, list) and len(aimgs) >= 1)
                        )
                    return False

                dist_val = node.get("distance")
                sb_val = node.get("stepBounce")
                rr_val = node.get("restRatio")
                turn_img = node.get("turnImage")
                has_motion = _patrol_has_effective_motion(
                    role,
                    waypoints,
                    dist_val,
                    rr_val,
                    sb_val,
                    walk_images,
                    turn_img,
                    act_segments,
                    act_range,
                    act_images,
                )
                if not has_motion and isinstance(node.get("split"), dict):
                    snode = node["split"]
                    has_motion = _patrol_has_effective_motion(
                        snode.get("role") or role,
                        snode.get("waypoints", waypoints),
                        snode.get("distance", dist_val),
                        snode.get("restRatio", rr_val),
                        snode.get("stepBounce", sb_val),
                        snode.get("walkImages", walk_images),
                        snode.get("turnImage", turn_img),
                        snode.get("actSegments", act_segments),
                        snode.get("actRange", act_range),
                        snode.get("actImages", act_images),
                    )
                if not has_motion:
                    self.r.warn(
                        where,
                        "patrol 动画未配置有效位移（distance / waypoints）、步态帧（walkImages）或驻足动作帧（actImages），不会产生效果",
                    )
            else:
                self.validate_enum(where, node, "timing", BREATHE_TIMINGS)
                if "dutyCycle" in node and node["dutyCycle"] is not None:
                    dc = node["dutyCycle"]
                    if not is_number(dc):
                        self.r.error("%s/dutyCycle" % where, "必须是数值（0.05~1.0）")
                    elif dc < 0.05 or dc > 1.0:
                        self.r.warn("%s/dutyCycle" % where, "超出 0.05~1.0，将自动钳位")
                for opk in ("minOpacity", "maxOpacity", "minShadowOpacity", "maxShadowOpacity"):
                    if opk in node and node[opk] is not None:
                        v = node[opk]
                        if not is_number(v):
                            self.r.error("%s/%s" % (where, opk), "必须是 0.0~1.0 的数值")
                        elif v < 0.0 or v > 1.0:
                            self.r.warn("%s/%s" % (where, opk), "超出 0.0~1.0，将自动钳位")
                for sk in ("minScale", "maxScale"):
                    v = node.get(sk)
                    if v is None:
                        continue
                    if isinstance(v, dict):
                        bad = [
                            ax
                            for ax in ("x", "y")
                            if ax in v and not is_number(v[ax])
                        ]
                        if bad:
                            self.r.error("%s/%s" % (where, sk), "x / y 必须是数值（0.5~1.5）")
                    elif not is_number(v):
                        self.r.error("%s/%s" % (where, sk), "必须是数值（0.5~1.5），或 { x:, y: }")
                has_channel = any(
                    node.get(ck) is not None
                    for ck in (
                        "minOpacity",
                        "maxOpacity",
                        "minScale",
                        "maxScale",
                        "minShadowOpacity",
                        "maxShadowOpacity",
                    )
                ) or any(
                    isinstance(node.get(ck), list) and len(node[ck]) >= 2
                    for ck in ("colors", "borderColors")
                )
                if not has_channel:
                    self.r.warn(
                        where,
                        "breathe 动画未配置任何有效通道（opacity / scale / colors / borderColors / shadowOpacity），不会产生效果",
                    )

    def validate_hint_symbols(self, where, node):
        if "symbolStyles" in node:
            v = node["symbolStyles"]
            if not isinstance(v, list) or not v:
                self.r.error(
                    "%s/symbolStyles" % where,
                    "必须是非空数组，否则长按符号面板不会显示",
                )
        for k in ("anchor", "selected"):
            if k not in node:
                continue
            c = node[k]
            if (
                not isinstance(c, dict)
                or not isinstance(c.get("row"), int)
                or not isinstance(c.get("col"), int)
            ):
                self.r.error("%s/%s" % (where, k), "必须形如 { row: Int, col: Int }")

    # ------------------------------------------------------------- 动作

    def validate_action(self, where, action):
        if isinstance(action, str):
            if action not in ACTION_SCALARS:
                self.r.error(
                    where,
                    "动作 `%s` 不是合法的字符串动作；如果是快捷指令请写成 { shortcut: '%s' }"
                    % (action, action),
                )
        elif isinstance(action, dict):
            hit = [k for k in ACTION_OBJECT_KEYS if k in action]
            if not hit:
                self.r.error(
                    where,
                    "动作映射中没有任何可识别的 Key，可用：%s"
                    % " / ".join(ACTION_OBJECT_KEYS),
                )
                return
            if "combine" in action:
                c = action["combine"]
                if not isinstance(c, list) or not c:
                    self.r.error("%s/combine" % where, "必须是非空数组")
                else:
                    for i, sub in enumerate(c):
                        self.validate_action("%s/combine[%d]" % (where, i), sub)
            for k in ("shortcut", "shortcutCommand"):
                if k not in action:
                    continue
                v = str(action[k])
                if v not in SHORTCUTS:
                    self.r.error(
                        "%s/%s" % (where, k),
                        "快捷指令 `%s` 不存在，将被解析为「无动作」" % v,
                    )
            if "setSkinState" in action:
                ss = action["setSkinState"]
                if (
                    not isinstance(ss, dict)
                    or not isinstance(ss.get("key"), str)
                    or not ss["key"]
                ):
                    self.r.error(
                        "%s/setSkinState" % where,
                        "必须是包含非空字符串 key 的映射，如 { key: 'panel', value: 'edit' }",
                    )
            if "toggleSkinState" in action:
                ts = action["toggleSkinState"]
                if isinstance(ts, str):
                    if not ts:
                        self.r.error("%s/toggleSkinState" % where, "状态名不能为空")
                elif isinstance(ts, dict):
                    if not isinstance(ts.get("key"), str) or not ts["key"]:
                        self.r.error(
                            "%s/toggleSkinState" % where,
                            "映射必须包含非空字符串 key",
                        )
                    if "values" in ts and ts["values"] is not None:
                        vals = ts["values"]
                        if not isinstance(vals, list) or len(vals) < 2:
                            self.r.error(
                                "%s/toggleSkinState/values" % where,
                                "必须是长度至少为 2 的数组",
                            )
                else:
                    self.r.error(
                        "%s/toggleSkinState" % where,
                        "必须是非空字符串或形如 { key: ..., values: [...] } 的映射",
                    )
        elif action is None:
            self.r.error(where, "动作为空")
        else:
            self.r.error(where, "动作类型非法：%s" % type(action).__name__)


# ---------------------------------------------------------------- 入口


def main(argv):
    if len(argv) < 2 or not argv[1]:
        sys.stderr.write("用法: python3 validate_skin.py <皮肤目录>\n")
        return 2
    root = argv[1]
    if not os.path.isdir(root):
        sys.stderr.write("目录不存在: %s\n" % root)
        return 2

    print("校验皮肤: %s" % os.path.abspath(root))
    report = Report()
    SkinValidator(root, report).validate()
    report.print_out()
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
