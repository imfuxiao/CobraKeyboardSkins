"""Schema v2 回归测试：确保全部皮肤源码、产物与打包文件均已升级至 Schema v2 且无 v1 遗留属性。"""
import os
import re
import sys
import unittest
import zipfile
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
SKINS_ROOT = TESTS_DIR.parent
REPO_ROOT = SKINS_ROOT.parent

sys.path.insert(0, str(TESTS_DIR))
import validate_skin  # noqa: E402

ALL_SKINS = [
    "default",
    "numeric",
    "sbxlm46",
    "hamster",
    "T9",
    "cangjie",
    "zhuyin",
    "胭云",
    "莫吉托",
    "彩虹",
    "Gboard",
    "Noctua",
    "石墨玻璃",
    "暮紫玻璃",
]

BUILT_SKINS = [
    "default",
    "numeric",
    "sbxlm46",
    "hamster",
    "T9",
    "cangjie",
    "zhuyin",
    "胭云",
    "莫吉托",
    "彩虹",
    "Gboard",
    "Noctua",
]

BUNDLED_SKINS = [
    "default",
    "numeric",
    "hamster",
    "T9",
    "Gboard",
    "Noctua",
    "彩虹",
    "胭云",
    "莫吉托",
]

# 在任何 YAML / Jsonnet 源码中都不应再出现的 v1 键名
V1_KEY_PATTERN = re.compile(
    r"\b("
    r"notification|notificationType|rimeNotificationType|rimeOptionName|"
    r"rimeSchemaID|notificationKeyboardAction|lockedNotificationMatchState|"
    r"conditionKey|conditionValue|"
    r"uppercasedStateForegroundStyle|capsLockedStateForegroundStyle|"
    r"uppercasedStateAction|preeditStateAction|preeditStateForegroundStyle|"
    r"holdSymbolsStyle|selectedStyle|randomPosition"
    r")\b"
)


def parse_yaml_bytes(raw: bytes):
    text = raw.decode("utf-8")
    try:
        import json
        return json.loads(text)
    except ValueError:
        pass
    try:
        import yaml
    except ImportError:
        raise RuntimeError("测试依赖 PyYAML")
    return yaml.safe_load(text)


def find_v1_keys_in_yaml_obj(obj, path=""):
    """递归检查解析后的 YAML 对象是否包含任何 v1 遗留键（排除 when.rimeOptionValue）。"""
    hits = []
    if isinstance(obj, dict):
        in_when = path.endswith("/when")
        for k, v in obj.items():
            sub = f"{path}/{k}"
            if k in validate_skin.V1_DEPRECATED_NODE_KEYS:
                if not (in_when and k == "rimeOptionValue"):
                    hits.append(sub)
            if k in ("conditionKey", "conditionValue"):
                hits.append(sub)
            hits.extend(find_v1_keys_in_yaml_obj(v, sub))
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            hits.extend(find_v1_keys_in_yaml_obj(item, f"{path}[{i}]"))
    return hits


class SchemaV2Tests(unittest.TestCase):
    def test_all_14_skins_pass_schema_v2_validator(self):
        for skin in ALL_SKINS:
            with self.subTest(skin=skin):
                skin_dir = SKINS_ROOT / skin
                self.assertTrue(skin_dir.is_dir(), f"缺少皮肤目录: {skin_dir}")
                config = validate_skin.load_yaml(str(skin_dir / "config.yaml"))
                self.assertEqual(
                    config.get("schemaVersion"),
                    2,
                    f"{skin}/config.yaml 必须声明 schemaVersion: 2",
                )
                report = validate_skin.Report()
                validate_skin.SkinValidator(str(skin_dir), report).validate()
                self.assertEqual(
                    report.errors,
                    [],
                    f"{skin} 校验发现错误:\n" + "\n".join(report.errors),
                )

    def test_no_v1_keys_in_skin_sources_and_yaml(self):
        for skin in ALL_SKINS:
            skin_dir = SKINS_ROOT / skin
            for root, dirs, files in os.walk(skin_dir):
                dirs[:] = [d for d in dirs if d not in ("build", "Tests")]
                for fn in files:
                    if not fn.endswith((".yaml", ".jsonnet", ".libsonnet")):
                        continue
                    fp = Path(root) / fn
                    rel = fp.relative_to(SKINS_ROOT)
                    text = fp.read_text(encoding="utf-8")
                    # 去除 // 和 # 注释后再检查源码（避免正常说明注释误报）
                    code_lines = []
                    for line in text.splitlines():
                        stripped = line.lstrip()
                        if stripped.startswith(("//", "#")):
                            continue
                        code_lines.append(line)
                    code = "\n".join(code_lines)
                    matches = V1_KEY_PATTERN.findall(code)
                    self.assertEqual(
                        matches,
                        [],
                        f"{rel} 仍残留 v1 属性: {sorted(set(matches))}",
                    )

    def test_built_cskin_archives_are_schema_v2(self):
        archive_groups = [
            ("build", [SKINS_ROOT / "build" / f"{s}.cskin" for s in BUILT_SKINS]),
            ("build-solid", [SKINS_ROOT / "build-solid" / f"{s}.cskin" for s in BUILT_SKINS]),
        ]
        shared_support = REPO_ROOT / "Resources" / "SharedSupport"
        if shared_support.is_dir():
            archive_groups.append(
                (
                    "Resources/SharedSupport",
                    [shared_support / f"{s}.cskin" for s in BUNDLED_SKINS],
                )
            )
        for root_glass in ("石墨玻璃.cskin", "暮紫玻璃.cskin"):
            p = REPO_ROOT / root_glass
            if p.is_file():
                archive_groups.append(("repo-root", [p]))

        for group, paths in archive_groups:
            for zpath in paths:
                with self.subTest(group=group, archive=zpath.name):
                    self.assertTrue(zpath.is_file(), f"缺少打包产物: {zpath}")
                    with zipfile.ZipFile(zpath) as zf:
                        yaml_files = [n for n in zf.namelist() if n.endswith(".yaml")]
                        cfgs = [n for n in yaml_files if n.endswith("/config.yaml") or n == "config.yaml"]
                        self.assertEqual(len(cfgs), 1, f"{zpath} 缺少唯一 config.yaml")
                        cfg = parse_yaml_bytes(zf.read(cfgs[0]))
                        self.assertEqual(cfg.get("schemaVersion"), 2, f"{zpath} 未升级为 schemaVersion: 2")
                        for k, v in cfg.items():
                            if k not in validate_skin.CONFIG_META_KEYS and isinstance(v, dict):
                                self.assertNotIn("iPhone", v, f"{zpath} config.yaml 含旧键 iPhone")
                                self.assertNotIn("iPad", v, f"{zpath} config.yaml 含旧键 iPad")
                        for name in yaml_files:
                            if name == cfgs[0]:
                                continue
                            doc = parse_yaml_bytes(zf.read(name))
                            hits = find_v1_keys_in_yaml_obj(doc)
                            self.assertEqual(
                                hits,
                                [],
                                f"{zpath} -> {name} 仍含 v1 属性: {hits[:8]}",
                            )
                            self._assert_enter_disabled_state(doc, f"{zpath.name} -> {name}")

    def _assert_enter_disabled_state(self, doc, label):
        if not isinstance(doc, dict):
            return
        enter_buttons = [
            (k, v)
            for k, v in doc.items()
            if isinstance(v, dict) and v.get("action") == "enter"
        ]
        for btn_name, btn in enter_buttons:
            states = btn.get("states")
            self.assertIsInstance(
                states, list, f"{label}/{btn_name} 必须配置 states 以支持回车键禁用"
            )
            return_key_type_indices = [
                i
                for i, entry in enumerate(states)
                if isinstance(entry, dict)
                and isinstance(entry.get("when"), dict)
                and "returnKeyType" in entry["when"]
            ]
            disabled_entries = [
                (i, entry)
                for i, entry in enumerate(states)
                if isinstance(entry, dict)
                and entry.get("when") == {"returnKeyEnabled": False}
            ]
            self.assertEqual(
                len(disabled_entries),
                1,
                f"{label}/{btn_name} 必须有且仅有一条 when: {{returnKeyEnabled: false}} 规则",
            )
            disabled_idx, disabled_entry = disabled_entries[0]
            if return_key_type_indices:
                self.assertGreater(
                    disabled_idx,
                    max(return_key_type_indices),
                    f"{label}/{btn_name} 的 returnKeyEnabled: false 必须排在 returnKeyType 规则之后",
                )
            self.assertIs(
                disabled_entry.get("disabled"),
                True,
                f"{label}/{btn_name} 的禁用规则必须显式设置 disabled: true",
            )
            bg_ref = disabled_entry.get("backgroundStyle")
            fg_ref = disabled_entry.get("foregroundStyle")
            self.assertIsInstance(bg_ref, str, f"{label}/{btn_name} 禁用规则缺少 backgroundStyle")
            self.assertIn(bg_ref, doc, f"{label}/{btn_name} 引用了不存在的禁用背景 {bg_ref}")
            fg_names = [fg_ref] if isinstance(fg_ref, str) else list(fg_ref or [])
            self.assertTrue(fg_names, f"{label}/{btn_name} 禁用规则缺少 foregroundStyle")
            for fg_name in fg_names:
                self.assertIn(fg_name, doc, f"{label}/{btn_name} 引用了不存在的禁用前景 {fg_name}")
            # 确认禁用态前景颜色与常态可用态颜色不同，避免视觉无区分
            base_fg = btn.get("foregroundStyle")
            base_fg_name = base_fg[0] if isinstance(base_fg, list) and base_fg else base_fg
            if isinstance(base_fg_name, str) and base_fg_name in doc:
                base_color = doc[base_fg_name].get("normalColor")
                disabled_color = doc[fg_names[0]].get("normalColor")
                self.assertNotEqual(
                    disabled_color,
                    base_color,
                    f"{label}/{btn_name} 禁用前景 normalColor 不能与常态完全相同",
                )

    def test_all_14_skins_enter_buttons_have_disabled_state(self):
        checked_buttons = 0
        for skin in ALL_SKINS:
            skin_dir = SKINS_ROOT / skin
            for side in ("light", "dark"):
                for fp in sorted((skin_dir / side).glob("*.yaml")):
                    doc = validate_skin.load_yaml(str(fp))
                    enter_count = sum(
                        1
                        for v in doc.values()
                        if isinstance(v, dict) and v.get("action") == "enter"
                    )
                    checked_buttons += enter_count
                    with self.subTest(skin=skin, file=f"{side}/{fp.name}"):
                        self._assert_enter_disabled_state(doc, f"{skin}/{side}/{fp.name}")
        self.assertGreater(checked_buttons, 0)


if __name__ == "__main__":
    unittest.main()
