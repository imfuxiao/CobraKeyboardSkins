"""backdropStyle 校验器与暮紫玻璃弥散背景回归测试。"""
import sys
import tempfile
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
SKINS_ROOT = TESTS_DIR.parent

sys.path.insert(0, str(TESTS_DIR))
import validate_skin  # noqa: E402


MINIMAL_CONFIG = """\
schemaVersion: 2
pinyin:
  phone:
    portrait: pinyinPortrait
    landscape: pinyinPortrait
"""

MINIMAL_LAYOUT_BODY = """\
preeditHeight: 26
toolbarHeight: 44
keyboardHeight: 216
transparentBg:
  buttonStyleType: geometry
  normalColor: "#17182501"
  highlightColor: "#17182501"
preeditStyle:
  backgroundStyle: transparentBg
toolbarStyle:
  backgroundStyle: transparentBg
toolbarLayout: []
keyboardStyle:
  backgroundStyle: transparentBg
keyboardLayout: []
"""


def run_validator_on_yaml(light_extra: str, dark_extra: str = ""):
    with tempfile.TemporaryDirectory(prefix="backdrop-test-") as tmp:
        root = Path(tmp)
        (root / "config.yaml").write_text(MINIMAL_CONFIG, encoding="utf-8")
        (root / "demo.png").write_bytes(b"png")
        for side, extra in (("light", light_extra), ("dark", dark_extra or light_extra)):
            sdir = root / side
            sdir.mkdir(parents=True, exist_ok=True)
            (sdir / "pinyinPortrait.yaml").write_text(
                MINIMAL_LAYOUT_BODY + extra, encoding="utf-8"
            )
        report = validate_skin.Report()
        validate_skin.SkinValidator(str(root), report).validate()
        return report


class BackdropStyleValidatorTest(unittest.TestCase):
    def _assert_glass_aurora_skin(
        self,
        skin_name: str,
        expected_shape: str,
        expected_speed: float,
        expected_spread: float,
        dark_intensity: float,
        dark_colors,
        light_intensity: float,
        light_colors,
        expected_phase_mode: str,
        expect_dusk_bokeh: bool,
    ):
        skin_dir = SKINS_ROOT / skin_name
        report = validate_skin.Report()
        validate_skin.SkinValidator(str(skin_dir), report).validate()
        self.assertEqual(report.errors, [], "\n".join(report.errors))
        self.assertEqual(report.warnings, [], "\n".join(report.warnings))

        removed_keys = (
            "stagePrismBar",
            "stagePrismGlow",
            "stagePrismMarquee",
            "stageGlowBreathe",
            "glacierWingTrackL",
            "glacierWingTrackR",
            "glacierWingCoreL",
            "glacierWingCoreR",
            "duskDewHaloL",
            "duskDewHaloR",
            "duskDewGemL",
            "duskDewGemR",
        )
        checked = 0
        for side, expected_intensity, expected_colors in (
            ("dark", dark_intensity, dark_colors),
            ("light", light_intensity, light_colors),
        ):
            files = sorted((skin_dir / side).glob("*.yaml"))
            self.assertEqual(len(files), 8, f"{skin_name}/{side} 应包含 8 份布局文件")
            for fp in files:
                doc = validate_skin.load_yaml(str(fp))
                bs = doc.get("backdropStyle")
                self.assertIsInstance(bs, dict, f"{skin_name}/{side}/{fp.name} 缺少 backdropStyle")
                self.assertEqual(bs.get("theme"), "diffuseAurora")
                self.assertEqual(bs.get("preferredFPS"), 30)
                self.assertIs(bs.get("pauseInLowPowerMode"), True)
                self.assertNotIn("overlayColor", bs)
                da = bs.get("diffuseAurora")
                self.assertIsInstance(da, dict)
                self.assertEqual(da.get("shape"), expected_shape)
                self.assertEqual(da.get("speed"), expected_speed)
                self.assertEqual(da.get("intensity"), expected_intensity)
                self.assertEqual(da.get("spread"), expected_spread)
                self.assertEqual(da.get("colors"), expected_colors)
                self.assertNotIn("backgroundColor", da)

                # 校验已彻底移除顶部滚动灯带与 A/L 两侧灯带，并按主题保留舞台散景
                kb_style = doc.get("keyboardStyle", {})
                kb_decos = kb_style.get("decorations", [])
                for removed in removed_keys:
                    self.assertNotIn(removed, doc, f"{skin_name}/{side}/{fp.name} 不应残留 {removed}")
                    self.assertNotIn(removed, kb_decos)
                if expect_dusk_bokeh:
                    self.assertIn("duskBokeh1", kb_decos)
                    self.assertIn("duskBokehShimmer", kb_style.get("animation", []))
                else:
                    self.assertNotIn("decorations", kb_style)
                    self.assertNotIn("animation", kb_style)

                self.assertEqual(
                    doc["ambientLetterPrism"].get("phaseMode"), expected_phase_mode
                )
                # 工具栏保持极简 3 单元格（菜单 + 留白 + 收起）
                tb_cells = [c["Cell"] for c in doc["toolbarLayout"][0]["HStack"]["subviews"]]
                self.assertEqual(
                    tb_cells, ["toolbarMenuButton", "toolbarSpacer", "toolbarDismissButton"]
                )
                # 回车键最后一条规则为空框禁用并关闭动画
                enter_states = doc["enterButton"]["states"]
                self.assertEqual(enter_states[-1]["when"], {"returnKeyEnabled": False})
                self.assertIs(enter_states[-1]["disabled"], True)
                self.assertIsNone(enter_states[-1].get("animation"))

                # 校验参考拾光的句逗键样式与 7 项长按标点列表配置
                if "pinyin" in fp.name.lower():
                    comma_btn = doc["commaButton"]
                    self.assertEqual(comma_btn.get("hintSymbolsGridStyle"), "commaGrid")
                    if not fp.name.startswith("iPad"):
                        self.assertIn("commaGlyph", comma_btn.get("foregroundStyle", []))
                        self.assertEqual(doc["commaGlyph"].get("buttonStyleType"), "fileImage")
                        self.assertNotIn("commaLabel", doc)
                        self.assertNotIn("commaBadge", doc)
                        self.assertEqual(comma_btn.get("action"), {"character": ","})
                        self.assertEqual(comma_btn.get("swipeUpAction"), {"character": "."})
                    cgrid = doc["commaGrid"]
                    self.assertEqual(cgrid.get("selected"), {"row": 0, "col": 3})
                    self.assertEqual(cgrid.get("offset"), {"x": 0, "y": -4})
                    self.assertNotIn("anchor", cgrid)
                    self.assertIsInstance(cgrid.get("moveStep"), dict)
                    row_cells = cgrid["symbolRows"][0]
                    chars = [doc[cn]["action"]["character"] for cn in row_cells]
                    self.assertEqual(chars, ["，", "、", "；", "。", "：", "“", "”"])
                checked += 1
        self.assertEqual(checked, 16)

    def test_glass_dusk_passes_with_zero_errors_and_warnings(self):
        self._assert_glass_aurora_skin(
            "暮紫玻璃",
            "orbs",
            0.95,
            1.02,
            0.60,
            ["#983950", "#7A468F", "#3C59A0", "#75356B"],
            0.72,
            ["#F084A6", "#B88EFA", "#80AEFA", "#E090DC"],
            "diagonalWave",
            True,
        )

    def test_glass_slate_passes_with_zero_errors_and_warnings(self):
        self._assert_glass_aurora_skin(
            "石墨玻璃",
            "curtain",
            1.1,
            1.04,
            0.58,
            ["#4C6494", "#705180", "#396A7A", "#555985"],
            0.70,
            ["#76B5F5", "#B896EB", "#6AC8D6", "#8FA8EE"],
            "radialWave",
            False,
        )

    def test_single_level_string_reference_succeeds_without_warnings(self):
        extra = """\
backdropStyle: sharedAuroraStyle
sharedAuroraStyle:
  theme: diffuseAurora
  preferredFPS: 15
  pauseInLowPowerMode: true
  diffuseAurora:
    shape: orbs
    colors: ["#6E2438", "#572E6B", "#293F78", "#54234E"]
"""
        report = run_validator_on_yaml(extra)
        self.assertEqual(report.errors, [], "\n".join(report.errors))
        self.assertEqual(report.warnings, [], "\n".join(report.warnings))

    def test_two_hop_reference_and_self_cycle_report_errors(self):
        two_hop = """\
backdropStyle: aliasOne
aliasOne: aliasTwo
aliasTwo:
  theme: diffuseAurora
"""
        r1 = run_validator_on_yaml(two_hop)
        self.assertTrue(
            any("1 层引用" in msg for msg in r1.errors),
            f"期望 2 层链式引用报错，实际：{r1.errors}",
        )

        self_cycle = "backdropStyle: backdropStyle\n"
        r2 = run_validator_on_yaml(self_cycle)
        self.assertTrue(
            any("自引用" in msg for msg in r2.errors),
            f"期望自环引用报错，实际：{r2.errors}",
        )

    def test_invalid_theme_fps_and_colors_report_errors(self):
        invalid = """\
backdropStyle:
  theme: unknownTheme
  overlayColor: "not-a-color"
  preferredFPS: 45
  pauseInLowPowerMode: "yes"
  diffuseAurora:
    shape: wave
    colors: ["#GGGGGG"]
  split:
    split:
      theme: none
"""
        report = run_validator_on_yaml(invalid)
        joined = "\n".join(report.errors)
        self.assertIn("不是合法背景主题", joined)
        self.assertIn("overlayColor", joined)
        self.assertIn("preferredFPS", joined)
        self.assertIn("pauseInLowPowerMode", joined)
        self.assertIn("diffuseAurora/shape", joined)
        self.assertIn("colors[0]", joined)
        self.assertIn("禁止再嵌套 split", joined)

    def test_macintosh_skin_passes_with_zero_errors_and_warnings(self):
        skin_dir = SKINS_ROOT / "Macintosh"
        report = validate_skin.Report()
        validate_skin.SkinValidator(str(skin_dir), report).validate()
        self.assertEqual(report.errors, [], "\n".join(report.errors))
        self.assertEqual(report.warnings, [], "\n".join(report.warnings))

        checked = 0
        for side in ("light", "dark"):
            files = sorted((skin_dir / side).glob("*.yaml"))
            self.assertEqual(len(files), 8, f"Macintosh/{side} 应包含 8 份布局文件")
            for fp in files:
                doc = validate_skin.load_yaml(str(fp))
                bs = doc.get("backdropStyle")
                self.assertIsInstance(bs, dict, f"Macintosh/{side}/{fp.name} 缺少 backdropStyle")
                self.assertEqual(bs.get("theme"), "macintosh")
                self.assertEqual(bs.get("preferredFPS"), 30)
                self.assertIs(bs.get("pauseInLowPowerMode"), True)
                self.assertNotIn("overlayColor", bs)
                mac = bs.get("macintosh")
                self.assertIsInstance(mac, dict)
                self.assertEqual(mac.get("preset"), "spectrum1984")
                self.assertEqual(mac.get("motion"), "glide")
                self.assertEqual(mac.get("density"), "balanced")
                self.assertAlmostEqual(mac.get("iconScale"), 0.92, places=2)
                if side == "dark":
                    self.assertEqual(len(mac.get("colors", [])), 8)
                else:
                    self.assertNotIn("colors", mac)

                # iOS 26+ 顶部圆角与 preediting 候选栏透底约束
                self.assertEqual(doc["preeditStyle"].get("backgroundStyle"), "transparentBg")
                self.assertEqual(doc["toolbarStyle"].get("backgroundStyle"), "transparentBg")
                self.assertEqual(
                    doc["horizontalCandidatesStyle"].get("backgroundStyle"), "transparentBg"
                )
                self.assertNotIn("preeditVeilBg", doc)
                self.assertNotIn("candidateBarBg", doc)
                self.assertNotIn("backgroundColor", doc["candidateFilterPanelStyle"])

                # 回车键最后一条规则为空框禁用并关闭动画
                enter_states = doc["enterButton"]["states"]
                self.assertEqual(enter_states[-1]["when"], {"returnKeyEnabled": False})
                self.assertIs(enter_states[-1]["disabled"], True)
                self.assertIsNone(enter_states[-1].get("animation"))

                if "pinyin" in fp.name.lower() and not fp.name.startswith("iPad"):
                    comma_btn = doc["commaButton"]
                    self.assertEqual(comma_btn.get("hintSymbolsGridStyle"), "commaGrid")
                    self.assertEqual(comma_btn.get("action"), {"character": ","})
                    self.assertEqual(comma_btn.get("swipeUpAction"), {"character": "."})
                    cgrid = doc["commaGrid"]
                    self.assertEqual(cgrid.get("selected"), {"row": 0, "col": 3})
                    self.assertEqual(cgrid.get("offset"), {"x": 0, "y": -4})
                    self.assertNotIn("anchor", cgrid)
                    self.assertIsInstance(cgrid.get("moveStep"), dict)
                    row_cells = cgrid["symbolRows"][0]
                    chars = [doc[cn]["action"]["character"] for cn in row_cells]
                    self.assertEqual(chars, ["，", "、", "；", "。", "：", "“", "”"])
                checked += 1
        self.assertEqual(checked, 16)

    def test_macintosh_custom_params_validation(self):
        valid_yaml = """
backdropStyle:
  theme: macintosh
  preferredFPS: 24
  pauseInLowPowerMode: true
  macintosh:
    preset: spectrum1984
    motion: glide
    density: balanced
    iconScale: 0.5
    speed: 1.0
    showsScanlines: false
    shufflesScenes: false
    scenes: [welcome, calculator, custom]
    text: "Hello, Hamster3!"
    patterns:
      - - ".##."
        - "####"
        - ".##."
"""
        report = run_validator_on_yaml(valid_yaml)
        self.assertEqual(report.errors, [], "\n".join(report.errors))
        self.assertEqual(report.warnings, [], "\n".join(report.warnings))

        invalid_yaml = """
backdropStyle:
  theme: macintosh
  macintosh:
    iconScale: 0.2
    shufflesScenes: "yes"
    scenes: [welcome, unknownScene]
    files:
      - "../secret.png"
      - "missing_icon.png"
    patterns:
      - []
"""
        bad = run_validator_on_yaml(invalid_yaml)
        joined = "\n".join(bad.errors)
        self.assertIn("macintosh/iconScale", joined)
        self.assertIn("macintosh/shufflesScenes", joined)
        self.assertIn("macintosh/scenes[1]", joined)
        self.assertIn("macintosh/files[0]", joined)
        self.assertIn("macintosh/files[1]", joined)
        self.assertIn("macintosh/patterns[0]", joined)

    def test_matrix_skin_passes_with_zero_errors_and_warnings(self):
        skin_dir = SKINS_ROOT / "Matrix"
        report = validate_skin.Report()
        validate_skin.SkinValidator(str(skin_dir), report).validate()
        self.assertEqual(report.errors, [], "\n".join(report.errors))
        self.assertEqual(report.warnings, [], "\n".join(report.warnings))

        checked = 0
        for side in ("light", "dark"):
            files = sorted((skin_dir / side).glob("*.yaml"))
            self.assertEqual(len(files), 8, f"Matrix/{side} 应包含 8 份布局文件")
            for fp in files:
                doc = validate_skin.load_yaml(str(fp))
                bs = doc.get("backdropStyle")
                self.assertIsInstance(bs, dict, f"Matrix/{side}/{fp.name} 缺少 backdropStyle")
                self.assertEqual(bs.get("theme"), "matrixRain")
                self.assertEqual(bs.get("preferredFPS"), 60)
                self.assertIs(bs.get("pauseInLowPowerMode"), True)
                self.assertNotIn("overlayColor", bs)
                mr = bs.get("matrixRain")
                self.assertIsInstance(mr, dict)
                self.assertEqual(mr.get("charset"), "binary")
                self.assertAlmostEqual(mr.get("glyphScale"), 1.0, places=2)
                self.assertAlmostEqual(mr.get("trailLength"), 1.08, places=2)
                self.assertAlmostEqual(mr.get("speed"), 1.0, places=2)
                if fp.stem.startswith("iPad") and fp.stem.endswith("Landscape"):
                    self.assertEqual(mr.get("columnCount"), 22)
                elif fp.stem.startswith("iPad") or fp.stem.endswith("Landscape"):
                    self.assertEqual(mr.get("columnCount"), 21)
                else:
                    self.assertEqual(mr.get("columnCount"), 18)
                if side == "dark":
                    self.assertEqual(mr.get("preset"), "amberCyan")
                    self.assertEqual(mr.get("backgroundColor"), "#000000")
                else:
                    self.assertEqual(mr.get("colors"), ["#00A858", "#008EC8"])
                    self.assertEqual(mr.get("backgroundColor"), "#CAE8EA9E")

                # 移除逐键 24fps 边环常驻动画，保持 60fps/30fps 整数倍帧率协调与零触控 IPC 抖动
                self.assertNotIn("keyEdgeRim", doc)
                self.assertNotIn("ambientKeyRim", doc)
                self.assertEqual(doc["spaceBarBreathe"].get("preferredFPS"), 30)
                self.assertEqual(doc["enterAccentBreathe"].get("preferredFPS"), 30)

                # iOS 26+ 顶部圆角与 preediting 候选栏透底约束
                self.assertEqual(doc["preeditStyle"].get("backgroundStyle"), "transparentBg")
                self.assertEqual(doc["toolbarStyle"].get("backgroundStyle"), "transparentBg")
                self.assertEqual(
                    doc["horizontalCandidatesStyle"].get("backgroundStyle"), "transparentBg"
                )
                self.assertNotIn("preeditVeilBg", doc)
                self.assertNotIn("candidateBarBg", doc)
                self.assertNotIn("backgroundColor", doc["candidateFilterPanelStyle"])

                # 回车键最后一条规则为空框禁用并关闭动画
                enter_states = doc["enterButton"]["states"]
                self.assertEqual(enter_states[-1]["when"], {"returnKeyEnabled": False})
                self.assertIs(enter_states[-1]["disabled"], True)
                self.assertIsNone(enter_states[-1].get("animation"))

                if "pinyin" in fp.name.lower() and not fp.name.startswith("iPad"):
                    comma_btn = doc["commaButton"]
                    self.assertEqual(comma_btn.get("hintSymbolsGridStyle"), "commaGrid")
                    self.assertEqual(comma_btn.get("action"), {"character": ","})
                    self.assertEqual(comma_btn.get("swipeUpAction"), {"character": "."})
                    cgrid = doc["commaGrid"]
                    self.assertEqual(cgrid.get("selected"), {"row": 0, "col": 3})
                    self.assertEqual(cgrid.get("offset"), {"x": 0, "y": -4})
                    self.assertNotIn("anchor", cgrid)
                    self.assertIsInstance(cgrid.get("moveStep"), dict)
                    row_cells = cgrid["symbolRows"][0]
                    chars = [doc[cn]["action"]["character"] for cn in row_cells]
                    self.assertEqual(chars, ["，", "、", "；", "。", "：", "“", "”"])
                checked += 1
        self.assertEqual(checked, 16)

    def test_matrix_rain_params_validation(self):
        valid_yaml = """
backdropStyle:
  theme: matrixRain
  preferredFPS: 30
  pauseInLowPowerMode: true
  matrixRain:
    charset: binary
    preset: amberCyan
    colors:
      - "#FFC83B"
      - "#1EE3FF"
    backgroundColor: "#000000"
    columnCount: 20
    glyphScale: 1.0
    trailLength: 1.08
    speed: 1.0
    text: "01"
    shufflesColumns: false
"""
        report = run_validator_on_yaml(valid_yaml)
        self.assertEqual(report.errors, [], "\n".join(report.errors))
        self.assertEqual(report.warnings, [], "\n".join(report.warnings))

        invalid_yaml = """
backdropStyle:
  theme: matrixRain
  matrixRain:
    preset: unknownMatrix
    colors:
      - "#ZZZZZZ"
    charset: katakana
    columnCount: 40
    glyphScale: 2.0
    trailLength: 0.1
    speed: 5.0
    shufflesColumns: "yes"
    text: 12345
"""
        bad = run_validator_on_yaml(invalid_yaml)
        joined = "\n".join(bad.errors)
        self.assertIn("matrixRain/preset", joined)
        self.assertIn("matrixRain/colors[0]", joined)
        self.assertIn("matrixRain/charset", joined)
        self.assertIn("matrixRain/columnCount", joined)
        self.assertIn("matrixRain/glyphScale", joined)
        self.assertIn("matrixRain/trailLength", joined)
        self.assertIn("matrixRain/speed", joined)
        self.assertIn("matrixRain/shufflesColumns", joined)
        self.assertIn("matrixRain/text", joined)

        too_many_colors_yaml = """
backdropStyle:
  theme: matrixRain
  matrixRain:
    colors:
      - "#FFC83B"
      - "#1EE3FF"
      - "#00FF41"
      - "#FF3B5C"
      - "#B87BFF"
"""
        too_many = run_validator_on_yaml(too_many_colors_yaml)
        self.assertTrue(
            any("matrixRain/colors" in msg and "4" in msg for msg in too_many.errors),
            f"期望超过 4 色报错，实际：{too_many.errors}",
        )

    def test_circuit_skin_passes_with_zero_errors_and_warnings(self):
        skin_dir = SKINS_ROOT / "Circuit"
        report = validate_skin.Report()
        validate_skin.SkinValidator(str(skin_dir), report).validate()
        self.assertEqual(report.errors, [], "\n".join(report.errors))
        self.assertEqual(report.warnings, [], "\n".join(report.warnings))

        checked = 0
        for side in ("light", "dark"):
            files = sorted((skin_dir / side).glob("*.yaml"))
            self.assertEqual(len(files), 8, f"Circuit/{side} 应包含 8 份布局文件")
            for fp in files:
                doc = validate_skin.load_yaml(str(fp))
                bs = doc.get("backdropStyle")
                self.assertIsInstance(bs, dict, f"Circuit/{side}/{fp.name} 缺少 backdropStyle")
                self.assertEqual(bs.get("theme"), "circuit")
                self.assertEqual(bs.get("preferredFPS"), 30)
                self.assertIs(bs.get("pauseInLowPowerMode"), True)
                self.assertNotIn("overlayColor", bs)
                cc = bs.get("circuit")
                self.assertIsInstance(cc, dict)
                self.assertEqual(cc.get("density"), "standard")
                self.assertAlmostEqual(cc.get("pulseLength"), 0.16, places=2)
                self.assertAlmostEqual(cc.get("speed"), 1.0, places=2)
                self.assertEqual(cc.get("seed"), 2026)

                # states 支持三档一键切换（赛博青 / 熔岩赤金 / 银白硅晶）
                states = bs.get("states")
                self.assertIsInstance(states, list)
                self.assertEqual(len(states), 2)
                self.assertEqual(
                    states[0].get("when"), {"skinState": "circuitMode", "value": "magma"}
                )
                self.assertEqual(
                    states[1].get("when"), {"skinState": "circuitMode", "value": "mono"}
                )

                if side == "dark":
                    self.assertEqual(cc.get("preset"), "cyberCyan")
                    self.assertEqual(cc.get("color"), "#1CE8FF")
                    self.assertEqual(cc.get("backgroundColor"), "#11161A")
                    self.assertEqual(states[0]["circuit"].get("color"), "#FF7A1A")
                    self.assertEqual(states[0]["circuit"].get("backgroundColor"), "#170A07")
                    self.assertEqual(states[1]["circuit"].get("color"), "#EEF4FA")
                    self.assertEqual(states[1]["circuit"].get("backgroundColor"), "#141619")
                else:
                    self.assertEqual(cc.get("color"), "#0096B4")
                    self.assertEqual(cc.get("backgroundColor"), "#DCEFF48C")
                    self.assertEqual(states[0]["circuit"].get("color"), "#D44812")
                    self.assertEqual(states[0]["circuit"].get("backgroundColor"), "#F7E6DC94")
                    self.assertEqual(states[1]["circuit"].get("color"), "#3E4856")
                    self.assertEqual(states[1]["circuit"].get("backgroundColor"), "#E6E9EE8C")

                # iOS 26+ 顶部圆角与 preediting 候选栏透底约束
                self.assertEqual(doc["preeditStyle"].get("backgroundStyle"), "transparentBg")
                self.assertEqual(doc["toolbarStyle"].get("backgroundStyle"), "transparentBg")
                self.assertEqual(
                    doc["horizontalCandidatesStyle"].get("backgroundStyle"), "transparentBg"
                )
                self.assertNotIn("preeditVeilBg", doc)
                self.assertNotIn("candidateBarBg", doc)
                self.assertNotIn("backgroundColor", doc["candidateFilterPanelStyle"])

                # 回车键最后一条规则为空框禁用并关闭动画
                enter_states = doc["enterButton"]["states"]
                self.assertEqual(enter_states[-1]["when"], {"returnKeyEnabled": False})
                self.assertIs(enter_states[-1]["disabled"], True)
                self.assertIsNone(enter_states[-1].get("animation"))

                if "pinyin" in fp.name.lower() and not fp.name.startswith("iPad"):
                    comma_btn = doc["commaButton"]
                    self.assertEqual(comma_btn.get("hintSymbolsGridStyle"), "commaGrid")
                    self.assertEqual(comma_btn.get("action"), {"character": ","})
                    self.assertEqual(comma_btn.get("swipeUpAction"), {"character": "."})
                    cgrid = doc["commaGrid"]
                    self.assertEqual(cgrid.get("selected"), {"row": 0, "col": 3})
                    self.assertEqual(cgrid.get("offset"), {"x": 0, "y": -4})
                    self.assertNotIn("anchor", cgrid)
                    self.assertIsInstance(cgrid.get("moveStep"), dict)
                    row_cells = cgrid["symbolRows"][0]
                    chars = [doc[cn]["action"]["character"] for cn in row_cells]
                    self.assertEqual(chars, ["，", "、", "；", "。", "：", "“", "”"])
                    if side == "light":
                        self.assertEqual(doc["commaGridLbl3"].get("highlightColor"), "#FFFFFF")
                        self.assertEqual(doc["qGridLbl0"].get("highlightColor"), "#FFFFFF")
                    self.assertEqual(doc["vBadge"].get("fontWeight"), "medium")
                    self.assertEqual(doc["commaGridLbl3"].get("fontWeight"), "medium")
                checked += 1
        self.assertEqual(checked, 16)

    def test_circuit_params_validation(self):
        valid_yaml = """
backdropStyle:
  theme: circuit
  preferredFPS: 30
  pauseInLowPowerMode: true
  circuit:
    preset: cyberCyan
    color: "#1CE8FF"
    accentColor: "#FF2E9C"
    traceColor: "#166E8288"
    backgroundColor: "#11161A"
    density: dense
    pulseLength: 0.16
    speed: 1.0
    seed: 2026
    showsChip: true
    chipText: "A20 PRO"
  states:
    - when: { skinState: circuitMode, value: magma }
      circuit:
        color: "#FF7A1A"
        backgroundColor: "#170A07"
    - when: { skinState: circuitMode, value: mono }
      circuit:
        color: "#EEF4FA"
        backgroundColor: "#141619"
"""
        report = run_validator_on_yaml(valid_yaml)
        self.assertEqual(report.errors, [], "\n".join(report.errors))
        self.assertEqual(report.warnings, [], "\n".join(report.warnings))

        invalid_yaml = """
backdropStyle:
  theme: circuit
  circuit:
    preset: unknownCircuit
    density: ultra
    accentColor: "not-a-color"
    speed: 6.0
    pulseLength: 0.01
    seed: -5
    showsChip: "yes"
    chipText: 12345
    pulseLen: 0.2
"""
        bad = run_validator_on_yaml(invalid_yaml)
        joined = "\n".join(bad.errors)
        joined_warns = "\n".join(bad.warnings)
        self.assertIn("circuit/preset", joined)
        self.assertIn("circuit/density", joined)
        self.assertIn("circuit/accentColor", joined)
        self.assertIn("circuit/speed", joined)
        self.assertIn("circuit/pulseLength", joined)
        self.assertIn("circuit/seed", joined)
        self.assertIn("circuit/showsChip", joined)
        self.assertIn("circuit/chipText", joined)
        self.assertIn("circuit/pulseLen", joined_warns)

    def test_patrol_and_split_animation_validation_dedup(self):
        valid_yaml = """
keyboardLayout:
  - HStack:
      subviews:
        - Cell: spaceBtn
spaceFg:
  buttonStyleType: geometry
  normalColor: "#FFFFFF"
spaceBtn:
  backgroundStyle: transparentBg
  foregroundStyle: [spaceFg]
  animation: [spacePatrol]
spacePatrol:
  animationType: patrol
  role: carry
  target: spaceFg
  duration: 16000
  preferredFPS: 60
  restRatio: 0.70
  positionUnit: button
  distance: 0.22
  phaseMode: horizontalWave
  phaseSpread: 0.5
  phaseOrigin: { x: 0.5, y: 0.5 }
  phaseOffset: 200
  pauseWhilePreediting: true
  pauseWhileHighlighted: true
  pauseInLowPowerMode: true
  split:
    distance: 0.14
"""
        ok_report = run_validator_on_yaml(valid_yaml)
        self.assertEqual(ok_report.errors, [], "\n".join(ok_report.errors))
        self.assertEqual(ok_report.warnings, [], "\n".join(ok_report.warnings))

        split_only_motion_yaml = """
keyboardLayout:
  - HStack:
      subviews:
        - Cell: spaceBtn
spaceFg:
  buttonStyleType: geometry
  normalColor: "#FFFFFF"
spaceBtn:
  backgroundStyle: transparentBg
  foregroundStyle: [spaceFg]
  animation: [splitOnlyPatrol]
splitOnlyPatrol:
  animationType: patrol
  role: carry
  target: spaceFg
  distance: 0
  split:
    distance: 0.14
"""
        split_ok = run_validator_on_yaml(split_only_motion_yaml)
        self.assertEqual(split_ok.errors, [], "\n".join(split_ok.errors))
        self.assertEqual(split_ok.warnings, [], "\n".join(split_ok.warnings))

        empty_motion_yaml = """
keyboardLayout:
  - HStack:
      subviews:
        - Cell: spaceBtn
spaceFg:
  buttonStyleType: geometry
  normalColor: "#FFFFFF"
spaceBtn:
  backgroundStyle: transparentBg
  foregroundStyle: [spaceFg]
  animation: [emptyPatrol]
emptyPatrol:
  animationType: patrol
  role: carry
  target: spaceFg
  distance: 0
  split:
    duration: 12000
"""
        empty_report = run_validator_on_yaml(empty_motion_yaml)
        self.assertEqual(empty_report.errors, [], "\n".join(empty_report.errors))
        light_empty_warns = [
            w for w in empty_report.warnings if w.startswith("light/pinyinPortrait.yaml/emptyPatrol")
        ]
        self.assertEqual(
            len(light_empty_warns),
            1,
            "父级空位移告警不应在 /split 下重复翻倍：%r" % light_empty_warns,
        )
        self.assertNotIn("/split", light_empty_warns[0])

        dedup_yaml = """
keyboardLayout:
  - HStack:
      subviews:
        - Cell: spaceBtn
spaceFg:
  buttonStyleType: geometry
  normalColor: "#FFFFFF"
spaceBtn:
  backgroundStyle: transparentBg
  foregroundStyle: [spaceFg]
  animation: [badPatrol]
badPatrol:
  animationType: patrol
  role: walk
  target: spaceFg
  duration: 999999
  distance: 0.22
  walkImages: [missing_walk.png]
  split:
    distance: 0.12
    restRatio: 1.5
"""
        dedup_report = run_validator_on_yaml(dedup_yaml)
        light_errors = [
            e for e in dedup_report.errors if e.startswith("light/pinyinPortrait.yaml/badPatrol")
        ]
        light_warns = [
            w for w in dedup_report.warnings if w.startswith("light/pinyinPortrait.yaml/badPatrol")
        ]
        self.assertEqual(
            len(light_errors),
            1,
            "父级缺失 walkImages 错误不应在 /split 下重复报错：%r" % light_errors,
        )
        self.assertIn("badPatrol/walkImages[0]", light_errors[0])
        self.assertNotIn("/split", light_errors[0])

        duration_warns = [w for w in light_warns if "duration" in w]
        self.assertEqual(
            len(duration_warns),
            1,
            "父级 duration 越界告警不应在 /split 下重复告警：%r" % duration_warns,
        )
        self.assertNotIn("/split", duration_warns[0])

        split_rest_warns = [w for w in light_warns if "badPatrol/split/restRatio" in w]
        self.assertEqual(
            len(split_rest_warns),
            1,
            "写在 split 块内的非法 restRatio 必须精确报在 /split/restRatio：%r" % light_warns,
        )

        waypoints_valid_yaml = """
keyboardLayout:
  - HStack:
      subviews:
        - Cell: spaceBtn
spaceFg:
  buttonStyleType: geometry
  normalColor: "#FFFFFF"
spaceBtn:
  backgroundStyle: transparentBg
  foregroundStyle: [spaceFg]
  animation: [wpPatrol]
wpPatrol:
  animationType: patrol
  role: carry
  target: spaceFg
  duration: 108000
  restRatio: 0.68
  positionUnit: button
  waypoints: [0.0, 0.31, 0.0, -0.31]
  split:
    waypoints: [0.0, 0.24, 0.0, -0.24]
"""
        wp_ok = run_validator_on_yaml(waypoints_valid_yaml)
        self.assertEqual(wp_ok.errors, [], "\n".join(wp_ok.errors))
        self.assertEqual(wp_ok.warnings, [], "\n".join(wp_ok.warnings))

        waypoints_bad_yaml = """
keyboardLayout:
  - HStack:
      subviews:
        - Cell: spaceBtn
spaceFg:
  buttonStyleType: geometry
  normalColor: "#FFFFFF"
spaceBtn:
  backgroundStyle: transparentBg
  foregroundStyle: [spaceFg]
  animation: [badWpPatrol]
badWpPatrol:
  animationType: patrol
  role: walk
  target: spaceFg
  waypoints: [0.1]
  turnImage: missing_turn.png
  walkImages: [missing_walk.png]
"""
        wp_bad = run_validator_on_yaml(waypoints_bad_yaml)
        joined_err = "\n".join(wp_bad.errors)
        self.assertIn("badWpPatrol/waypoints", joined_err)
        self.assertIn("badWpPatrol/turnImage", joined_err)


if __name__ == "__main__":
    unittest.main()
