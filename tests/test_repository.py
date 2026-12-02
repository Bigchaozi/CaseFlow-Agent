import json
import os
import re
import unittest
import zipfile
from decimal import Decimal
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "caseflow-litigation"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W_NS}


def qn(local_name):
    return f"{{{W_NS}}}{local_name}"


class RepositoryStructureTests(unittest.TestCase):
    def test_required_files_exist(self):
        required = [
            "AGENT.md",
            "README.md",
            "LICENSE",
            "kimi.plugin.json",
            "package.json",
            "package-lock.json",
            "locales/en-US.json",
            "skills/caseflow-litigation/SKILL.md",
            "skills/caseflow-litigation/references/material-intake.md",
            "skills/caseflow-litigation/references/closed-loop.md",
            "skills/caseflow-litigation/references/dispute-rules.md",
            "skills/caseflow-litigation/references/drafting-quality.md",
            "skills/caseflow-litigation/references/word-style.md",
            "skills/caseflow-litigation/scripts/legal_style.json",
            "skills/caseflow-litigation/scripts/create_legal_docx.js",
            "skills/caseflow-litigation/scripts/sample_content.json",
            "examples/脱敏演示.md",
            "examples/案序文书样式示例.docx",
            "evals/cases.json",
            "adapters/README.md",
            "adapters/claude/CLAUDE.md",
            "面试项目说明.md",
            ".github/workflows/validate.yml",
            ".github/workflows/build-example.yml",
        ]
        missing = [path for path in required if not (ROOT / path).is_file()]
        self.assertEqual(missing, [], f"缺少必要文件：{missing}")

    def test_no_symlinks(self):
        links = [
            str(path.relative_to(ROOT))
            for path in ROOT.rglob("*")
            if "node_modules" not in path.parts and path.is_symlink()
        ]
        self.assertEqual(links, [], f"仓库不应包含符号链接：{links}")


class DocumentationTests(unittest.TestCase):
    def test_requested_cross_platform_guides_are_complete(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        adapters = (ROOT / "adapters" / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("作为面试或开源作品", readme)
        self.assertIn("物业服务、物业费、物业合同", readme)
        self.assertIn("每个阶段都有对应交付物", readme)
        self.assertIn("固定版式生成 DOCX", readme)
        for heading in (
            "### OpenAI Codex（Code X）",
            "### Gemini",
            "### Google Antigravity",
            "### WorkBuddy",
        ):
            self.assertIn(heading, readme)
        for tool in ("OpenAI Codex（Code X）", "Gemini Gem", "Gemini CLI", "Google Antigravity", "WorkBuddy"):
            self.assertIn(tool, adapters)
        for required in ("AGENTS.md", ".agents/skills/", "GEMINI.md", "System Prompt", "npm ci"):
            self.assertIn(required, readme)


class PluginManifestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((ROOT / "kimi.plugin.json").read_text(encoding="utf-8"))
        cls.locale = json.loads((ROOT / "locales" / "en-US.json").read_text(encoding="utf-8"))

    def test_identity_and_version(self):
        self.assertEqual(self.manifest["name"], "caseflow-agent")
        self.assertEqual(self.manifest["version"], "0.3.3")
        self.assertEqual(self.manifest["author"], "RenChao")
        self.assertEqual(self.manifest["license"], "MIT")
        self.assertRegex(self.manifest["version"], r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?$")

    def test_kimi_skill_path_and_override_match(self):
        self.assertEqual(self.manifest["skills"], "./skills/")
        overrides = self.manifest["interface"]["skillOverrides"]
        self.assertEqual(list(overrides), ["caseflow-litigation"])

    def test_interface_copy_limits(self):
        interface = self.manifest["interface"]
        self.assertLessEqual(len(interface["shortDescription"]), 20)
        self.assertLessEqual(len(interface["longDescription"]), 500)
        self.assertEqual(interface["defaultLocale"], "zh-CN")
        self.assertEqual(interface["locales"], "./locales/")
        self.assertEqual(interface["developerName"], "RenChao")
        self.assertEqual(len(interface["tryPrompts"]), 3)
        self.assertEqual(interface["tryPrompts"][0], "把你手头上的资料都给我，我来帮你干活")
        for prompt in interface["tryPrompts"]:
            self.assertLessEqual(len(prompt), 60)
            self.assertFalse(prompt.endswith(("。", "！", "？")))

    def test_locale_has_required_fields(self):
        required = {"displayName", "shortDescription", "longDescription", "developerName", "tryPrompts", "skillOverrides"}
        self.assertTrue(required.issubset(self.locale))
        self.assertLessEqual(len(self.locale["shortDescription"]), 20)
        self.assertLessEqual(len(self.locale["longDescription"]), 500)
        self.assertEqual(self.locale["developerName"], "RenChao")
        self.assertIn("caseflow-litigation", self.locale["skillOverrides"])
        for prompt in self.locale["tryPrompts"]:
            self.assertLessEqual(len(prompt), 60)

    def test_icon_uses_verified_public_svg(self):
        self.assertEqual(
            self.manifest["interface"]["iconUrl"],
            "https://cdn.jsdelivr.net/npm/lucide-static@0.468.0/icons/scale.svg",
        )

    def test_docx_dependency_is_reproducible(self):
        package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        self.assertEqual(package["version"], self.manifest["version"])
        self.assertEqual(package["dependencies"]["docx"], "9.5.1")
        self.assertEqual(package["type"], "module")


class SkillTests(unittest.TestCase):
    def test_frontmatter_is_minimal_and_matches_directory(self):
        text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(match)
        fields = {}
        for line in match.group(1).splitlines():
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
        self.assertEqual(set(fields), {"name", "description"})
        self.assertEqual(fields["name"], "caseflow-litigation")
        self.assertGreater(len(fields["description"]), 100)

    def test_skill_reference_paths_exist(self):
        text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        references = sorted(set(re.findall(r"`(references/[^`]+\.md)`", text)))
        self.assertEqual(len(references), 5)
        missing = [ref for ref in references if not (SKILL_DIR / ref).is_file()]
        self.assertEqual(missing, [], f"技能引用路径无效：{missing}")

    def test_fixed_style_is_wired_into_runtime(self):
        skill = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        drafting = (SKILL_DIR / "references" / "drafting-quality.md").read_text(encoding="utf-8")
        script = (SKILL_DIR / "scripts" / "create_legal_docx.js").read_text(encoding="utf-8")
        self.assertIn("references/word-style.md", skill)
        self.assertIn("create_legal_docx.js", drafting)
        self.assertIn("CASEFLOW_CONTENT", script)
        self.assertIn("legal_style.json", script)

    def test_runtime_files_have_no_todo_markers(self):
        runtime_files = [ROOT / "AGENT.md", ROOT / "kimi.plugin.json", ROOT / "locales/en-US.json"]
        runtime_files.extend(path for path in SKILL_DIR.rglob("*") if path.is_file())
        offenders = []
        for path in runtime_files:
            text = path.read_text(encoding="utf-8")
            if re.search(r"\b(?:TODO|FIXME|TBD)\b", text, re.I):
                offenders.append(str(path.relative_to(ROOT)))
        self.assertEqual(offenders, [], f"运行文件仍有占位标记：{offenders}")


class FixedStyleParameterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.style = json.loads((SKILL_DIR / "scripts" / "legal_style.json").read_text(encoding="utf-8"))

    def test_page_and_fonts_match_baseline(self):
        self.assertEqual(self.style["page"]["width"], 11906)
        self.assertEqual(self.style["page"]["height"], 16838)
        self.assertEqual(
            self.style["page"]["margin"],
            {"top": 1440, "right": 1530, "bottom": 1440, "left": 1700, "header": 708, "footer": 708, "gutter": 0},
        )
        self.assertEqual(self.style["page"]["grid"], {"linePitch": 360, "charSpace": 0})
        self.assertEqual(self.style["font"], {
            "ascii": "Times New Roman",
            "hAnsi": "Times New Roman",
            "cs": "Times New Roman",
            "eastAsia": "宋体",
        })

    def test_title_body_and_headings_match_baseline(self):
        self.assertEqual(self.style["title"]["fontSize"], 44)
        self.assertEqual(self.style["title"]["spacingAfter"], 360)
        self.assertTrue(self.style["title"]["blankParagraphAfter"])
        self.assertEqual(self.style["body"], {
            "fontSize": 28,
            "alignment": "both",
            "firstLine": 561,
            "spacingAfter": 80,
            "line": 420,
            "lineRule": "auto",
        })
        self.assertEqual(self.style["heading1"]["fontSize"], 30)
        self.assertEqual(self.style["heading1"]["spacingBefore"], 240)
        self.assertEqual(self.style["heading1"]["spacingAfter"], 100)
        self.assertEqual(self.style["heading2"]["fontSize"], 28)
        self.assertEqual(self.style["heading2"]["spacingBefore"], 120)
        self.assertEqual(self.style["heading2"]["spacingAfter"], 60)

    def test_closing_header_and_footer_match_baseline(self):
        closing = self.style["closing"]
        self.assertEqual(closing["salutation"]["spacingBefore"], 240)
        self.assertEqual(closing["court"]["firstLine"], 1123)
        self.assertEqual(closing["signature"]["spacingBefore"], 360)
        self.assertEqual(closing["signature"]["alignment"], "right")
        self.assertEqual(closing["attachmentLabel"]["spacingBefore"], 300)
        self.assertEqual(self.style["header"], {"fontSize": 20, "color": "666666", "alignment": "center", "spacingAfter": 0})
        self.assertEqual(self.style["footer"]["field"], "PAGE")
        self.assertEqual(self.style["footer"]["fontSize"], 20)


class GeneratedDocxTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        default_path = ROOT / "examples" / "案序文书样式示例.docx"
        cls.docx_path = Path(os.environ.get("CASEFLOW_SAMPLE_DOCX", default_path))
        with zipfile.ZipFile(cls.docx_path) as archive:
            cls.document = ET.fromstring(archive.read("word/document.xml"))
            cls.header = ET.fromstring(archive.read("word/header1.xml"))
            cls.footer = ET.fromstring(archive.read("word/footer1.xml"))
        cls.paragraphs = cls.document.findall(".//w:body/w:p", NS)

    @staticmethod
    def text(element):
        return "".join(node.text or "" for node in element.findall(".//w:t", NS))

    def paragraph_starting(self, prefix):
        for paragraph in self.paragraphs:
            if self.text(paragraph).startswith(prefix):
                return paragraph
        self.fail(f"DOCX 中找不到段落：{prefix}")

    def assert_fonts_and_size(self, run_properties, size):
        self.assertIsNotNone(run_properties)
        fonts = run_properties.find("w:rFonts", NS)
        self.assertIsNotNone(fonts)
        for channel in ("ascii", "hAnsi", "cs"):
            self.assertEqual(fonts.get(qn(channel)), "Times New Roman")
        self.assertEqual(fonts.get(qn("eastAsia")), "宋体")
        self.assertEqual(run_properties.find("w:sz", NS).get(qn("val")), str(size))

    def test_page_settings_are_written_into_docx(self):
        section = self.document.find(".//w:sectPr", NS)
        size = section.find("w:pgSz", NS)
        self.assertEqual(size.get(qn("w")), "11906")
        self.assertEqual(size.get(qn("h")), "16838")
        margin = section.find("w:pgMar", NS)
        expected = {"top": "1440", "right": "1530", "bottom": "1440", "left": "1700", "header": "708", "footer": "708", "gutter": "0"}
        for key, value in expected.items():
            self.assertEqual(margin.get(qn(key)), value)
        grid = section.find("w:docGrid", NS)
        self.assertEqual(grid.get(qn("linePitch")), "360")
        self.assertEqual(grid.get(qn("charSpace")), "0")
        columns = section.find("w:cols", NS)
        self.assertEqual(columns.get(qn("num")), "1")
        self.assertEqual(columns.get(qn("space")), "720")

    def test_title_body_and_heading_properties_are_written_into_docx(self):
        title = self.paragraphs[0]
        self.assertEqual(self.text(title), "民 事 答 辩 状")
        self.assertEqual(title.find("w:pPr/w:jc", NS).get(qn("val")), "center")
        self.assertEqual(title.find("w:pPr/w:spacing", NS).get(qn("after")), "360")
        self.assert_fonts_and_size(title.find("w:r/w:rPr", NS), 44)
        self.assertIsNotNone(title.find("w:r/w:rPr/w:b", NS))

        body = self.paragraphs[2]
        paragraph_properties = body.find("w:pPr", NS)
        spacing = paragraph_properties.find("w:spacing", NS)
        self.assertEqual(spacing.get(qn("after")), "80")
        self.assertEqual(spacing.get(qn("line")), "420")
        self.assertEqual(spacing.get(qn("lineRule")), "auto")
        self.assertEqual(paragraph_properties.find("w:ind", NS).get(qn("firstLine")), "561")
        self.assertEqual(paragraph_properties.find("w:jc", NS).get(qn("val")), "both")
        self.assert_fonts_and_size(body.find("w:r/w:rPr", NS), 28)

        heading1 = self.paragraph_starting("一、")
        self.assert_fonts_and_size(heading1.find("w:r/w:rPr", NS), 30)
        self.assertEqual(heading1.find("w:pPr/w:spacing", NS).get(qn("before")), "240")
        self.assertEqual(heading1.find("w:pPr/w:spacing", NS).get(qn("after")), "100")

        heading2 = self.paragraph_starting("（一）")
        self.assert_fonts_and_size(heading2.find("w:r/w:rPr", NS), 28)
        self.assertEqual(heading2.find("w:pPr/w:spacing", NS).get(qn("before")), "120")
        self.assertEqual(heading2.find("w:pPr/w:spacing", NS).get(qn("after")), "60")

    def test_header_footer_and_closing_are_written_into_docx(self):
        header_run = self.header.find(".//w:r/w:rPr", NS)
        self.assert_fonts_and_size(header_run, 20)
        self.assertEqual(header_run.find("w:color", NS).get(qn("val")), "666666")
        self.assertIn("完全虚构演示", self.text(self.header))
        footer_fields = " ".join(node.text or "" for node in self.footer.findall(".//w:instrText", NS))
        self.assertIn("PAGE", footer_fields)
        self.assert_fonts_and_size(self.footer.find(".//w:r/w:rPr", NS), 20)

        court = self.paragraph_starting("某市某区人民法院")
        self.assertEqual(court.find("w:pPr/w:ind", NS).get(qn("firstLine")), "1123")
        signature = self.paragraph_starting("答辩人：")
        self.assertEqual(signature.find("w:pPr/w:jc", NS).get(qn("val")), "right")
        self.assertEqual(signature.find("w:pPr/w:spacing", NS).get(qn("before")), "360")

    def test_sample_is_fictional_and_has_no_common_sensitive_identifiers(self):
        text = self.text(self.document) + self.text(self.header)
        self.assertIn("完全虚构", text)
        self.assertIsNone(re.search(r"(?<!\d)1[3-9]\d{9}(?!\d)", text))
        self.assertIsNone(re.search(r"(?<!\d)\d{17}[\dXx](?!\d)", text))
        self.assertIsNone(re.search(r"（20\d{2}）[^\s，。；]+号", text))


class EvaluationAndExampleTests(unittest.TestCase):
    def test_eval_cases_are_valid_and_unique(self):
        data = json.loads((ROOT / "evals" / "cases.json").read_text(encoding="utf-8"))
        self.assertEqual(data["version"], "0.3.3")
        cases = data["cases"]
        ids = [case["id"] for case in cases]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(len(cases), 9)
        self.assertIn("fixed-word-style", ids)
        for case in cases:
            self.assertTrue({"id", "prompt", "context", "expected", "forbidden"}.issubset(case))
            self.assertGreaterEqual(len(case["expected"]), 2)
            self.assertGreaterEqual(len(case["forbidden"]), 1)

    def test_demo_contains_reproducible_calculations_and_privacy_notice(self):
        text = (ROOT / "examples" / "脱敏演示.md").read_text(encoding="utf-8")
        self.assertIn("完全虚构", text)
        self.assertIn("2.2 × 90 × 6 = 1188元", text)
        self.assertIn("2.8 × 90 × 12 = 3024元", text)
        self.assertIn("3024 - 2376 = 648元", text)
        self.assertEqual(Decimal("2.2") * 90 * 6, Decimal("1188"))
        self.assertEqual(Decimal("2.2") * 90 * 12, Decimal("2376"))
        self.assertEqual(Decimal("2.8") * 90 * 12, Decimal("3024"))
        self.assertEqual(Decimal("3024") - Decimal("2376"), Decimal("648"))


if __name__ == "__main__":
    unittest.main()
