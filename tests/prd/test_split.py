"""Exercise the packaged split validator on disposable Markdown reports."""
import hashlib
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[2] / "plugins/prd/skills/prd-split/scripts/validate_coverage.py"
REPORTS = ("completeness-report.md", "clarity-report.md", "review-report.md")
LIST_STEPS = ("1. 退订\n\n   ", "1. 退订\n\n    ", "1. 退订\n\n\t", "1. 退订\n       ", "10. 退订\n会员确认。\n\n    ",
              "100. 退订\n    ", "- 退订\n  - 确认\n\n    ", "1. 退订\n\n   - 确认\n\n       ",
              "1. 退订\n\n   > 会员确认。\n\n    ", "10. 退订\n\n    > 会员确认。\n\n    ")


class SplitCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.write("decomposition.md", "# 会员服务 v1\n\n"
                   "## S1 退订\n\n会员可以停止下期续费。\n\n"
                   "## S2 查看权益\n\n会员可以查看剩余期限。\n\n"
                   "## 推进顺序\n\n两项可并行评审，联合检查退订后的权益。\n")

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def table(self, name, header, *rows):
        divider = " | ".join("---" for _ in header.split("|"))
        self.write(name, "".join(f"| {row} |\n" for row in (header, divider, *rows)))

    def validate(self, *args, code=0, diagnostic=None):
        result = subprocess.run([sys.executable, "-B", SCRIPT, self.root, *args], cwd=self.root,
                                capture_output=True, text=True, timeout=10)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        if diagnostic:
            self.assertIn(diagnostic, result.stderr)
        return result.stdout

    def reject(self, name, old, new, *args, code=2):
        with self.subTest(name=name, old=old, new=new):
            path = self.root / name
            original = path.read_text(encoding="utf-8")
            self.assertIn(old, original)
            path.write_text(original.replace(old, new, 1), encoding="utf-8")
            try:
                self.validate(*args, code=code)
            finally:
                path.write_text(original, encoding="utf-8")


class SplitProposal(SplitCase):
    def test_capabilities_can_have_multiple_steps_and_no_target_count(self):
        for count in (2, 3, 7):
            with self.subTest(count=count):
                plan = "# Project\n\n" + "".join(
                    f"## S{i} Business goal {i}\n\n"
                    "### Choose and preview\n\nCheck the selection before saving.\n\n"
                    "### Save or retry\n\nKeep the original selection on failure.\n\n"
                    for i in range(1, count + 1))
                self.write("decomposition.md", plan)
                self.assertRegex(self.validate("--proposal").strip(), r"^proposal@[0-9a-f]{16}$")

    def test_proposal_stands_alone_before_confirmation(self):
        key = self.validate("--proposal").strip()
        self.assertRegex(key, r"^proposal@[0-9a-f]{16}$")
        self.assertEqual(self.validate("--proposal").strip(), key)
        self.validate(code=2)
        self.assertEqual(list(self.root.iterdir()), [self.root / "decomposition.md"])

    def test_proposal_requires_two_distinct_described_outcomes(self):
        self.reject("decomposition.md", "S2", "S1", "--proposal")
        self.reject("decomposition.md", "## S2 查看权益", "## 查看权益", "--proposal")
        self.reject("decomposition.md", "会员可以查看剩余期限。", "", "--proposal")
        self.reject("decomposition.md", "## S2 查看权益\n\n会员可以查看剩余期限。",
                    "* * *\n\n    ## S2 查看权益\n\n    会员可以查看剩余期限。", "--proposal")

    def test_no_drafts_checks_or_reports_during_proposal(self):
        for name in ("checks", "S1"):
            with self.subTest(name=name):
                path = self.root / name
                path.mkdir()
                self.validate("--proposal", code=2)
                path.rmdir()
        self.write("review-report.md", "# 过早生成的总评")
        self.validate("--proposal", code=2)


class SplitArtifacts(SplitCase):
    def write_drafts(self, proposal):
        self.proposal = proposal
        self.table("checks/requirements.md", "ID | 出处 | 原始规则",
                   "R1 | §1 | 会员可退订", "R2 | §2 | 会员可查权益", "R3 | §3 | 退订后仍可用至到期")
        with (self.root / "checks/requirements.md").open("a", encoding="utf-8") as stream:
            stream.write(f"\n产品经理确认按 `{self.proposal}` 中的两个范围拆分。\n")
        self.write("S1/prd.md", "# 退订\n\n## 用户操作\n\n会员可退订。\n\n"
                   "## 验收\n\n确认后停止下期扣费，本期权益保留至到期。\n")
        self.write("S2/prd.md", "# 查看权益\n\n## 用户操作\n\n会员打开权益页。\n\n"
                   "## 验收\n\n显示当前权益和到期日，退订后仍可查看。\n")
        self.table("checks/S1.md", "ID | 章节", "R1 | 用户操作", "R3 | 验收")
        self.table("checks/S2.md", "ID | 章节", "R2 | 验收", "R3 | 验收")
        self.table("checks/joint-checks.md", "ID | 参与者 | 原始规则 | 场景和结果",
                   "J1 | S1, S2 | R3 | 退订后查看权益仍有效")
        self.table("checks/coverage-matrix.md", "ID | 承接 | 状态 | 依据",
                   "R1 | S1 | covered | 可退订", "R2 | S2 | covered | 可查权益",
                   "R3 | S1, S2, J1 | covered | 到期前有效")

    def write_reviews(self):
        keys = re.findall(r"^S\d+@[0-9a-f]{16}$", self.validate(), re.MULTILINE)
        self.assertCountEqual([key.split("@")[0] for key in keys], ["S1", "S2"])
        for key in keys:
            for name in REPORTS:
                path = self.root / key.split("@")[0] / name
                path.write_text(f"# 评审 {name}\n\n范围 `{key}`\n", encoding="utf-8")
        overall = self.validate("--children").strip()
        self.assertRegex(overall, r"^overall@[0-9a-f]{16}$")
        self.table("review-report.md", "ID | 状态 | 依据",
                   "S1 | done | 退订", "S2 | done | 查看权益", "J1 | done | 到期前保留权益")
        with (self.root / "review-report.md").open("a", encoding="utf-8") as stream:
            stream.write(f"\n范围 `{overall}`\n")
        self.validate("--reviews")


class LegacyDevelopmentSplit(SplitArtifacts):
    def setUp(self):
        super().setUp()
        self.write("decomposition.md", "# 会员服务 v1\n\n"
                   "## S1 退订\n\n> 无需其他任务。\n\n会员可退订。与 S2 联合检查剩余期限。\n\n"
                   "## S2 查看权益\n\n> 读取S1返回的续费状态。\n\n会员可查权益。\n")

    def test_only_input_lines_define_dependencies(self):
        with (self.root / "decomposition.md").open("a", encoding="utf-8") as stream:
            stream.write("\n## S3 Display summary\n\n> S1 supplies status and S2 supplies benefits.\n\n"
                         "Display both values.\n")
        key = self.validate("--ai-proposal").strip()
        self.assertRegex(key, r"^ai-proposal@[0-9a-f]{16}$")
        self.reject("decomposition.md", "S2 supplies", "S4 supplies", "--ai-proposal")
        self.reject("decomposition.md", "无需其他任务。", "依赖 S3。", "--ai-proposal")
        self.write("S1/prd.md", "# Premature draft")
        self.validate("--ai-proposal", code=2)

    def test_each_task_needs_one_input_line_and_an_outcome(self):
        for line in ("", "> ", ">无需其他任务。", "> 无需其他任务。\n> 依赖站外数据。"):
            self.reject("decomposition.md", "> 无需其他任务。", line, "--ai-proposal")
        self.reject("decomposition.md", "会员可查权益。", "", "--ai-proposal")

    def test_dependencies_must_be_known_and_acyclic(self):
        for needs in ("依赖S1。", "依赖 S2。", "依赖 S99。"):
            self.reject("decomposition.md", "无需其他任务。", needs, "--ai-proposal")

    def test_all_stages_remain_bound_to_the_confirmed_plan(self):
        self.write_drafts(self.validate("--ai-proposal").strip())
        self.write_reviews()
        for args in ((), ("--children",), ("--reviews",)):
            self.reject("decomposition.md", "读取S1返回的续费状态。", "无需其他任务。", *args)


class SplitFigma(SplitArtifacts):
    design = "https://www.figma.com/design/TeamABC/Membership"
    node = design + "?node-id=12-34"
    mapping = "checks/figma/S1.md"

    def setUp(self):
        super().setUp()
        self.write_drafts(self.validate("--proposal").strip())

    def nodes(self, child, *rows):
        self.table(f"checks/figma/{child}.md", "ID | 需求 | 功能和状态 | 节点 | 状态 | 依据", *rows)

    def test_list_continuations_need_node_records_in_both_directions(self):
        link = f"[`确认`]({self.node})"
        for step in LIST_STEPS:
            with self.subTest(step=step):
                self.write("S1/prd.md", f"# 退订\n\n## 用户操作\n\n{step}{link}\n\n"
                           "## 验收\n\n本期权益保留。\n")
                self.validate(code=2)
                self.nodes("S1", f"F1 | R1 | 退订确认 | {self.node} | verified | 弹窗 v1")
                try:
                    self.validate()
                finally:
                    (self.root / self.mapping).unlink()

    def test_nodes_need_a_mapped_section_including_links_in_headings(self):
        link = f"[`确认退订`]({self.node})"
        self.reject("S1/prd.md", "# 退订", f"# 退订\n\n{link}")
        self.table("checks/S1.md", "ID | 章节", f"R1 | 用户操作 {link}", "R3 | 验收")
        self.write("S1/prd.md", f"# 退订\n\n## 用户操作 {link}\n\n确认退订。\n\n## 验收\n\n本期权益保留。\n")
        self.validate(code=2, diagnostic="Unrecorded Figma node")
        self.nodes("S1", f"F1 | R1 | 退订确认 | {self.node} | verified | 弹窗 v1")
        self.validate()
        self.reject("S1/prd.md", "# 退订", f"# 退订\n\n{link}")

    def test_escaped_table_pipe_matches_the_draft_heading_and_node(self):
        self.write("S1/prd.md", f"# 退订\n\n## 用户 | 操作\n\n[确认]({self.node})。\n\n## 验收\n\n保留权益。\n")
        self.table("checks/S1.md", "ID | 章节", r"R1 | 用户 \| 操作", "R3 | 验收")
        self.nodes("S1", f"F1 | R1 | 退订确认 | {self.node} | verified | 弹窗 v1")
        self.validate()
        self.reject("checks/S1.md", r"\|", "|")
        self.reject("checks/S1.md", "用户", "其他")

    def test_one_rule_can_have_multiple_states_and_children_can_share_a_node(self):
        branch = "https://www.figma.com/design/TeamABC/branch/DevXYZ/Membership"
        confirm = "https://www.figma.com/file/DevXYZ/Membership?node-id=12%3A34"
        instance = branch + "?node-id=I12%3A34%3B9%3A8"
        self.write("S1/prd.md", f"# 退订\n\n## 用户操作\n\n[确认]({branch}?node-id=12-34)后停止续费。"
                   f"失败时[重试]({instance})。\n\n## 验收\n\n[本期权益]({self.node})仍可用。\n")
        self.nodes("S1", f"F1 | R1 | 退订确认 | {confirm} | verified | 确认框 v2",
                   f"F2 | R1 | 退订失败 | {instance} | verified | 重试按钮 v2",
                   f"F3 | R3 | 本期权益 | {self.node} | verified | 权益卡 v1")
        with (self.root / "S2/prd.md").open("a", encoding="utf-8") as stream:
            stream.write(f"\n[权益卡]({self.node})\n")
        self.nodes("S2", f"F1 | R2 | 查到期日 | {self.node} | verified | 到期日 v1",
                   f"F2 | R3 | 退订后查看 | {self.node} | verified | 权益卡 v1")
        self.write_reviews()
        self.reject(self.mapping, "/file/DevXYZ/", "/file/TeamABC/")
        self.reject(self.mapping, "%3B9%3A8", "%3B9%3A7")
        self.reject("S1/prd.md", f"[本期权益]({self.node})", "本期权益")

    def test_node_links_and_local_rules_must_agree_in_both_directions(self):
        link = f"[确认退订]({self.node})"
        self.write("S1/prd.md", f"# 退订\n\n## 用户操作\n\n会员可退订。{link}\n\n## 验收\n\n权益保留。\n")
        self.validate(code=2)
        self.nodes("S1", f"F1 | R1 | 退订确认 | {self.node} | verified | 弹窗 v1")
        self.validate()
        for rule in ("R2", "R3", "R99"):
            self.reject(self.mapping, "R1", rule)
        self.reject("S1/prd.md", "权益保留。", "权益保留。" + link)
        for hidden in (f"\n\n```markdown\n{link}\n```", f"`{link}`", f"<!-- {link} -->",
                       f"\n\n> ```md\n> {link}\n> ```", f"\n\n>     {link}",
                       f"<!--\n{link}\n-->", "\\" + link, f"[确认退订](<{self.node})"):
            self.reject("S1/prd.md", link, hidden)
        self.reject("S1/prd.md", "## 用户操作\n\n会员可退订。" + link,
                    f"```markdown\n## 用户操作\n{link}\n```")
        self.reject("S1/prd.md", "TeamABC", "OtherXYZ")
        self.reject(self.mapping, "退订确认", "")
        self.reject(self.mapping, "弹窗 v1", "")

    def test_inline_links_support_design_names_with_parentheses_and_titles(self):
        url = self.design + "-(v2)?mode=design&amp;node-id=12%3A34"
        self.nodes("S1", f"F1 | R1 | 退订确认 | {self.node} | verified | 确认框 v2")
        for href in (url, f'<{url}> "来源"', f'{url} "确认框"', f'{url}\n  "确认框"'):
            with self.subTest(href=href):
                self.write("S1/prd.md", f"# 退订\n\n## 用户操作\n\n点击[确认]({href})。\n\n## 验收\n\n权益保留。\n")
                self.validate()

    def test_only_local_mappings_for_planned_children_are_accepted(self):
        self.nodes("S3", "F1 | R1 | 退订确认 | 56:78 | candidate | 导出表 v1")
        self.validate(code=2)
        source = self.root / "checks/figma/S3.md"
        saved = source.rename(self.root / "saved.md")
        (self.root / self.mapping).symlink_to(saved)
        self.validate(code=2)

    def test_matching_strings_do_not_make_a_verified_node(self):
        for url in (self.design, self.design + "?page-id=12-34", self.design + "?node-id=invalid",
                    self.node + "&node-id=56-78", self.node.replace("figma.com", "figma.com.invalid"),
                    self.node.replace("https:", "http:"), "12:34", "-"):
            with self.subTest(target=url):
                self.write("S1/prd.md", f"# 退订\n\n## 用户操作\n\n会员可[退订]({url})。\n\n## 验收\n\n权益保留。\n")
                self.nodes("S1", f"F1 | R1 | 退订确认 | {url} | verified | 弹窗 v1")
                self.validate(code=2)

    def test_candidate_and_missing_nodes_preserve_uncertainty_and_bind_reviews(self):
        with (self.root / "S1/prd.md").open("a", encoding="utf-8") as stream:
            stream.write(f"\n[设计文件]({self.design})，尚未核实[退订后权益]({self.node})。\n")
        self.nodes("S1", "F1 | R1 | 退订确认 | 56:78 | candidate | 导出表 v1 缺文件标识",
                   "F2 | R1 | 退订失败 | - | missing | 缺失败状态",
                   f"F3 | R3 | 退订后权益 | {self.node} | candidate | 暂无权限")
        self.write_reviews()
        self.reject(self.mapping, "candidate", "verified")
        self.reject(self.mapping, "missing", "verified")
        self.reject(self.mapping, "candidate", "unknown")
        self.reject(self.mapping, "- | missing", "12:34 | missing")
        self.reject(self.mapping, "56:78", "截图 2")
        before = self.validate().splitlines()
        path = self.root / self.mapping
        self.write(self.mapping, path.read_text(encoding="utf-8").replace("导出表 v1", "导出表 v2"))
        changed = self.validate().splitlines()
        self.assertNotEqual(before[0], changed[0])
        self.assertEqual(before[1], changed[1])
        self.validate("--children", code=2)
        self.validate("--reviews", code=2)


class SplitCoverage(SplitArtifacts):
    def setUp(self):
        super().setUp()
        self.write_drafts(self.validate("--proposal").strip())

    def test_multiple_steps_share_one_capability_and_one_review(self):
        self.write("S1/prd.md", "# 退订\n\n## 用户操作\n\n选择订阅并确认退订。\n\n"
                   "## 失败恢复\n\n失败后可重试，无需重新选择。\n\n"
                   "## 验收\n\n停止下期扣费，本期权益保留至到期。\n")
        self.table("checks/S1.md", "ID | 章节", "R1 | 用户操作", "R3 | 验收",
                   "R4 | 用户操作", "R5 | 失败恢复")
        inventory = self.root / "checks/requirements.md"
        rules, decision = inventory.read_text(encoding="utf-8").split("\n\n")
        inventory.write_text(rules + "\n| R4 | §1 | 确认退订 |\n| R5 | §1 | 失败后保留选择并重试 |\n\n"
                             + decision, encoding="utf-8")
        with (self.root / "checks/coverage-matrix.md").open("a", encoding="utf-8") as stream:
            stream.write("| R4 | S1 | covered | 确认 |\n| R5 | S1 | covered | 重试 |\n")
        self.write_reviews()
        self.reject("checks/S1.md", "| R5 | 失败恢复 |\n", "")

    def test_coverage_needs_a_reference_to_the_current_proposal(self):
        self.reject("checks/requirements.md", f"`{self.proposal}`", "")
        # An AI key for the same bytes must recheck the missing dependency lines.
        self.reject("checks/requirements.md", self.proposal, f"ai-{self.proposal}")
        self.reject("decomposition.md", "停止下期续费", "立即取消本期权益")

    def test_trace_must_point_to_real_sections_of_a_standalone_prd(self):
        self.reject("checks/S1.md", "用户操作", "其他章节")
        self.reject("checks/S1.md", "| R3 | 验收 |\n", "")
        self.reject("S2/prd.md", "会员打开权益页。", "")
        self.reject("S2/prd.md", "## 用户操作\n\n会员打开权益页。\n\n", "")
        self.reject("S1/prd.md", "## 验收", "## 用户操作")

    def test_matching_headings_do_not_make_a_matrix_into_a_prd(self):
        self.write("S1/prd.md", "# 退订\n\n## 用户操作\n\n| ID | 规则 |\n|---|---|\n| R1 | 会员可退订 |\n\n"
                   "## 验收\n\n| ID | 规则 |\n|---|---|\n| R3 | 不提前收回权益 |\n")
        self.validate(code=2)

    def test_links_and_image_examples_keep_the_text_only_key(self):
        with (self.root / "S1/prd.md").open("a", encoding="utf-8") as stream:
            stream.write("\n[设计原稿](https://example.invalid/design)\n\n"
                         "[设计文件](https://www.figma.com/design/TeamABC/Membership)\n\n"
                         "```markdown\n![示例](missing.png)\n```\n\n"
                         "~~~~\n![示例](missing.png)\n~~~~\n\n    ![示例](missing.png)\n"
                         "\n* * *\n\n    ![星号后示例](missing.png)\n"
                         "\n- - -\n\n    ![短线后示例](missing.png)\n")
        files = ("checks/requirements.md", "S1/prd.md", "checks/S1.md")
        previous = hashlib.sha256(b"\0".join((self.root / name).read_bytes() for name in files))
        self.assertIn(f"S1@{previous.hexdigest()[:16]}", self.validate().splitlines())
        self.reject("S1/prd.md", "    ![示例]", "![示例]")

    def test_image_replacement_invalidates_reviews_of_each_affected_child(self):
        private = self.root / "S1/confirm.png"
        private.write_bytes(b"\x89PNG\x00\x01")
        self.write("source/权益 页.svg", "<svg>v1</svg>")
        with (self.root / "S1/prd.md").open("a", encoding="utf-8") as stream:
            stream.write("\n![确认退订](confirm.png)\n\n![退订后的权益](<../source/权益 页.svg>)\n")
        with (self.root / "S2/prd.md").open("a", encoding="utf-8") as stream:
            stream.write("\n![查看到期日](../source/权益%20页.svg)\n")
        self.write_reviews()
        before = self.validate().splitlines()
        private.write_bytes(b"\x89PNG\x00\x02")
        changed = self.validate().splitlines()
        self.assertNotEqual(before[0], changed[0])
        self.assertEqual(before[1], changed[1])
        self.validate("--children", code=2)
        self.write("source/权益 页.svg", "<svg>v2</svg>")
        self.assertTrue(set(changed).isdisjoint(self.validate().splitlines()))
        self.validate("--reviews", code=2)

    def test_images_under_list_steps_bind_the_review_but_code_examples_do_not(self):
        with (self.root / "S1/prd.md").open("a", encoding="utf-8") as draft:
            for index, step in enumerate(LIST_STEPS, 1):
                self.write(f"source/{index}.svg", "<svg>v1</svg>")
                draft.write(f"\n{step}![步骤](../source/{index}.svg)\n")
            draft.write("\n1. 退订\n\n       ![缩进示例](missing.svg)\n\n    ~~~\n    ![围栏示例](missing.svg)\n    ~~~\n")
        self.write_reviews()
        for index in range(1, len(LIST_STEPS) + 1):
            with self.subTest(step=index):
                path = self.root / f"source/{index}.svg"
                try:
                    path.write_bytes(b"<svg>v2</svg>")
                    self.validate("--reviews", code=2)
                    path.unlink()
                    self.validate(code=2)
                finally:
                    path.write_bytes(b"<svg>v1</svg>")

    def test_images_need_descriptions_and_nonempty_local_files(self):
        self.write("source/confirm.png", "preview")
        self.write("source/empty.png", "")
        valid = "../source/confirm.png"
        for image in (f"![]({valid})", f"![  ]({valid})", "![确认]()", "![确认](missing.png)",
                      "![确认](../source/empty.png)", "![确认](../source)",
                      "![确认](https://example.invalid/preview.png)",
                      f"![确认]({self.root}/source/confirm.png)",
                      f"![确认](../%2e%2e/{self.root.name}/source/confirm.png)"):
            self.reject("S1/prd.md", "会员可退订。", "会员可退订。\n\n" + image)

    def test_images_cannot_follow_file_or_directory_symlinks(self):
        self.write("source/confirm.png", "preview")
        (self.root / "S1/linked.png").symlink_to("../source/confirm.png")
        (self.root / "S1/linked").symlink_to("../source", target_is_directory=True)
        for path in ("linked.png", "linked/confirm.png"):
            self.reject("S1/prd.md", "会员可退订。", f"会员可退订。\n\n![确认]({path})")

    def test_images_do_not_replace_the_prd_text(self):
        self.write("source/confirm.png", "preview")
        self.write("S1/prd.md", "# 退订\n\n## 用户操作\n\n![确认](../source/confirm.png)\n\n"
                   "## 验收\n\n![权益](../source/confirm.png)\n")
        self.validate(code=2)

    def test_unplanned_draft_or_mapping_is_rejected(self):
        self.table("checks/S3.md", "ID | 章节", "R1 | 用户操作")
        self.validate(code=2)
        (self.root / "checks/S3.md").unlink()
        self.write("S3/prd.md", (self.root / "S1/prd.md").read_text(encoding="utf-8"))
        self.validate(code=2)

    def test_independent_outcomes_need_no_joint_file(self):
        (self.root / "checks/joint-checks.md").unlink()
        self.table("checks/coverage-matrix.md", "ID | Owners | Status | Basis",
                   "R1 | S1 | covered | Cancel", "R2 | S2 | covered | View",
                   "R3 | S1, S2 | covered | Until expiry")
        self.validate()

    def test_matrix_matches_the_inventory_and_each_destination(self):
        self.reject("checks/coverage-matrix.md", "S1, S2, J1", "S2, J1")
        self.reject("checks/coverage-matrix.md", "S1, S2, J1", "S1, S2")
        self.reject("checks/coverage-matrix.md", "R1 | S1", "R1 | S1, S2")
        self.reject("checks/coverage-matrix.md", "R1 | S1", "R1 | -")
        self.reject("checks/coverage-matrix.md", "R1 | S1", "R1 | S1, S1")
        self.reject("checks/requirements.md", "会员可退订 |", "会员可退订 |\n| R4 | §4 | 禁止续费 |")
        self.reject("checks/requirements.md", "会员可退订 |", "会员可退订 |\n| R1 | §1 | 会员可退订 |")

    def test_a_covered_rule_must_have_at_least_one_destination(self):
        self.table("checks/S1.md", "ID | 章节", "R3 | 验收")
        self.reject("checks/coverage-matrix.md", "R1 | S1", "R1 | -", code=1)

    def test_children_need_rules_and_joint_checks_need_distinct_participants(self):
        self.reject("checks/S1.md", "R3 | 验收 |", "R3 | 验收 |\n| R9 | 验收 |")
        self.reject("checks/S1.md", "R1 | 用户操作", "R1 | ")
        self.reject("checks/joint-checks.md", "S1, S2", "S1")
        self.reject("checks/joint-checks.md", "S1, S2", "S1, S1")
        self.reject("checks/joint-checks.md", "S1, S2", "S1, S9")
        self.table("checks/S1.md", "ID | 章节")
        self.validate(code=2)

    def test_only_covered_counts_as_complete(self):
        for status in ("partial", "missing", "drift", "unknown"):
            self.reject("checks/coverage-matrix.md", "covered", status, code=1)

    def test_blank_line_cannot_hide_an_original_requirement(self):
        with (self.root / "checks/requirements.md").open("a", encoding="utf-8") as stream:
            stream.write("\n| R9 | §9 | 到期后停止续费 |\n")
        self.validate(code=2)

    def test_each_report_must_match_the_current_scope(self):
        self.write_reviews()
        for name in REPORTS:
            with self.subTest(report=name):
                path = self.root / "S1" / name
                original = path.read_bytes()
                path.unlink()
                self.validate("--reviews", code=2)
                path.write_bytes((self.root / "S2" / name).read_bytes())
                self.validate("--reviews", code=2)
                path.write_bytes(original)
        self.reject("S1/prd.md", "会员可退订", "试用会员可退订", "--reviews")
        self.reject("checks/S1.md", "用户操作", "验收", "--reviews")
        self.reject("checks/requirements.md", "会员可退订", "试用会员可退订", "--reviews")
        self.reject("checks/coverage-matrix.md", "covered", "partial", "--children", code=1)

    def test_cross_references_do_not_allow_combining_or_copying_child_reports(self):
        self.write_reviews()
        other = (self.root / "S2/clarity-report.md").read_text(encoding="utf-8")
        self.reject("S1/clarity-report.md", "# 评审", other + "# 评审", "--children")
        self.reject("S1/clarity-report.md", "clarity-report", "completeness-report", "--children")

    def test_overall_review_must_match_the_current_joint_scenarios_and_findings(self):
        self.write_reviews()
        self.reject("checks/coverage-matrix.md", "covered", "partial", "--reviews")
        self.reject("checks/joint-checks.md", "退订后查看权益仍有效", "退订后权益失效", "--reviews")
        for name in REPORTS:
            self.reject(f"S2/{name}", "# 评审", "# 修订后的评审", "--reviews")

    def test_refreshed_overall_key_preserves_coverage_gaps(self):
        self.write_reviews()
        matrix = self.root / "checks/coverage-matrix.md"
        matrix.write_text(matrix.read_text(encoding="utf-8").replace("covered", "partial", 1), encoding="utf-8")
        current = self.validate("--children", code=1).strip()
        report = (self.root / "review-report.md").read_text(encoding="utf-8")
        self.write("review-report.md", re.sub(r"overall@[0-9a-f]{16}", current, report))
        self.validate("--reviews", code=1, diagnostic="R1 is partial")

    def test_examples_and_comments_cannot_supply_required_tables_or_scope_keys(self):
        self.write_reviews()
        overall = (self.root / "review-report.md").read_text(encoding="utf-8")
        table, key = overall.strip().split("\n\n")
        child_key = (self.root / "S1/clarity-report.md").read_text(encoding="utf-8").splitlines()[-1]
        proposal = (self.root / "checks/requirements.md").read_text(encoding="utf-8").splitlines()[-1]
        for wrapper in ("<!--\n{}\n\n-->", "```md\n{}\n\n```", "~~~\n{}\n\n~~~", "<pre>\n{}\n\n</pre>"):
            self.reject("review-report.md", table, wrapper.format(table), "--reviews")
            self.reject("review-report.md", key, wrapper.format(key), "--reviews")
            self.reject("S1/clarity-report.md", child_key, wrapper.format(child_key), "--children")
            self.reject("checks/requirements.md", proposal, wrapper.format(proposal))
        self.reject("review-report.md", key, "    " + key, "--reviews")
        self.reject("review-report.md", table, "    " + table.replace("\n", "\n    "), "--reviews")

    def test_scope_excludes_quoted_code_and_link_definitions(self):
        self.write_reviews()
        path = self.root / "review-report.md"
        table, key = path.read_text(encoding="utf-8").strip().split("\n\n")
        for example in ("> ```md\n> {}\n> ```", ">     {}", "* * *\n\n    {}", "- - -\n\n    {}",
                        '[example]: /example "{}"', "[//]: # ({})", '[示例](a.md "{}")', "`` 示例 {} ``",
                        '[ref]: /summary\n  "{}"', "[ref]:\n  /summary\n  '{}'", "![图](img.svg ({}))",
                        '[查阅](summary.md\n  "{}")', '![图](img.svg "{}")'):
            self.reject("review-report.md", key, example.format(key), "--reviews")
        path.write_text(f"{table}\n\n> {key}\n", encoding="utf-8")
        self.validate("--reviews")

    def test_hidden_examples_do_not_select_legacy_mode_or_duplicate_visible_records(self):
        path = self.root / "checks/requirements.md"
        original = path.read_text(encoding="utf-8")
        with path.open("a", encoding="utf-8") as stream:
            stream.write(f"\n<!-- `ai-{self.proposal}` -->\n\n```md\n{original}\n```\n")
        self.validate()

    def test_overall_review_must_cover_every_child_and_joint_check(self):
        self.write_reviews()
        self.reject("review-report.md", "S1 | done", "S1 | limited", "--reviews", code=1)
        self.reject("review-report.md", "J1 | done", "J1 | incomplete", "--reviews", code=1)
        self.reject("review-report.md", "| S2 | done | 查看权益 |\n", "", "--reviews")
        self.reject("review-report.md", "| J1 | done | 到期前保留权益 |\n", "", "--reviews")
        (self.root / "review-report.md").unlink()
        self.validate("--reviews", code=2)
