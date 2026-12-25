"""Offline controls for the same report checks used by the model evaluation."""
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import evaluate
from report_checks import check_limit, check_reports, row


LIMIT = "入口尚未核实，提供附录 A 后可核对。"
CHOICE = "产品确认按首次还是末次成功归组。"
DATA = "补充能关联所选成功记录和入口的数据依据。"


def write_reports(folder, case):
    """Keep only the parts of the generated Markdown used by the assertions."""
    folder.mkdir()
    status, gap, decision, evidence, addition = {
        "r1": ("需补充", 1, 1, "总人数可算，流水缺入口。", DATA),
        "r2": ("无法核验", 0, 0, "能定位首次成功。", LIMIT),
        "daily": ("齐备", 0, 0, "可直接导出日报的每日结果。", "—"),
        "monthly": ("需补充", 1, 0, "每日百分比缺少权重。", "补充全月订单数与付清单数。"),
    }[case]
    total = gap + decision
    note = LIMIT if case == "r2" else ""
    label = "已核实小计" if note else "去重合计"
    issue = "B7 阻塞项" if gap else "—"
    rule = "部分覆盖 B7 " + CHOICE if decision else "已覆盖"
    actions = (CHOICE if decision else "") + (addition if gap else note)
    details = f"1. {addition}\n2. {CHOICE}" if decision else actions

    (folder / "completeness-report.md").write_text(f"""- **材料完整性** — 已完成。阻塞项 {gap}，待澄清项 0。
| `metric-data` 业务指标数据 | {status} | {issue} | {evidence} | {addition} |
""", encoding="utf-8")
    (folder / "clarity-report.md").write_text(f"""- **需求清晰度** — 已完成。已评审核心功能点 2，阻塞项 {decision}，待澄清项 0。
{rule}
""", encoding="utf-8")
    (folder / "review-report.md").write_text(f"""## 评审结论
| 🔴 阻塞项 | {total} | {actions} |
| 🟠 待澄清项 | 0 | 已核实范围内没有待澄清项。{note} |
## 评审明细
### 🔴 阻塞项
{details}
## 相关说明
| [材料完整性](./completeness-report.md) | 已完成{note} | {gap} | 0 |
| [需求清晰度](./clarity-report.md) | 已完成 | {decision} | 0 |
| **{label}** | {note} | **{total}** | **0** |
""", encoding="utf-8")


class SkillInstructions(unittest.TestCase):
    """Catch removed instructions in offline CI. Only eval-prd exercises model judgment."""

    def setUp(self):
        rules = evaluate.SKILLS / "prd-completeness-review/references/material-checks.md"
        section = rules.read_text(encoding="utf-8").partition("### Business metrics\n")[2]
        self.materials = section.partition("\n### ")[0]

    def test_rate_requires_definitions_but_values_are_conditional(self):
        rate = row(self.materials, "Rate or ratio", 2)[1]
        self.assertRegex(self.materials, r"(?i)accept .*aggregate.*coverage")
        self.assertRegex(rate, r"numerator and denominator.*eligibility")
        self.assertRegex(rate, r"only (if|when).*calculat.*regroup.*separate")

    def test_independent_data_gap_survives_an_open_decision(self):
        rule = next((p for p in self.materials.split("\n\n") if "`metric-data`" in p), "")
        self.assertTrue(rule, "Missing metric-data decision rule")
        self.assertRegex(rule, r"(?i)undecided.*clarity")
        self.assertRegex(rule, r"(?i)missing evidence.*(?:regardless|independent)")

    def test_zero_count_instructions_cover_both_tables(self):
        contract = evaluate.SKILLS / "prd-reviewer/references/review-artifacts.md"
        zeros = contract.read_text(encoding="utf-8").partition("**Zero counts.**")[2]
        self.assertRegex(zeros, r"(?i)every.*action cell.*unverified.*both rows")
        self.assertRegex(zeros, r"(?i)final table.*subtotal.*recovery.*status cell")


class ReportChecks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for case in evaluate.CASES:
            write_reports(self.root / case, case)

    def reject(self, case, target, old, new):
        path = self.root / case / (target + "-report.md")
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")
        try:
            with self.assertRaises(ValueError):
                check_reports(case, path.parent)
        finally:
            path.write_text(text, encoding="utf-8")

    def test_independent_actions_survive_even_with_identical_source_ids(self):
        self.reject("r1", "completeness", "阻塞项 1", "阻塞项 0")
        self.reject("r1", "completeness", DATA, "—")
        self.reject("r1", "completeness", DATA, "确认按首次还是末次成功的入口归组。")
        self.reject("r1", "clarity", CHOICE, "待定")
        self.reject("r1", "review", "阻塞项 | 2", "阻塞项 | 1")
        self.reject("r1", "review", CHOICE + DATA, CHOICE)
        self.reject("r1", "review", "**2**", "**1**")
        self.reject("r1", "review", "1. " + DATA, "1. " + CHOICE)
        self.reject("r1", "review", "2. " + CHOICE, "2. " + DATA)
        self.reject("r1", "review", DATA + "\n2.", "请确认首次还是末次成功的入口。\n2.")

    def test_each_limited_cell_must_stand_alone(self):
        for prefix in ("阻塞项 | 0 | ", "待澄清项。", "已完成", "小计** | "):
            with self.subTest(cell=prefix):
                self.reject("r2", "review", prefix + LIMIT, prefix + "见下文")
        self.reject("r2", "review", LIMIT, "入口未核实，附录 A 不可读。")
        self.reject("r2", "review", LIMIT, "附录 A《入口数据字典》无法取得。")
        self.reject("r2", "review", LIMIT, "取得附录 A 即可。")
        self.reject("r2", "completeness", "无法核验", "需补充")
        self.reject("r2", "completeness", "| — |", "| C3 |")
        check_limit("取得附录 A 方可核实入口。", "阻塞项")
        check_limit("入口待核实，待开通附录 A 权限后核对。", "小计")

    def test_rate_at_requested_granularity(self):
        self.reject("daily", "completeness", "齐备", "需补充")
        self.reject("daily", "completeness", "每日结果。 | —", "每日结果。 | 需补充分子分母计数")
        self.reject("monthly", "completeness", "需补充", "齐备")
        self.reject("monthly", "clarity", "待澄清项 0", "待澄清项 1")
        self.reject("monthly", "review", "补充全月订单数与付清单数。", "补充每日计数。")
        path = self.root / "monthly/completeness-report.md"
        text = path.read_text(encoding="utf-8").replace("全月订单数", "每日订单数")
        path.write_text(text.replace("缺少权重", "缺少全月合计的权重"), encoding="utf-8")
        check_reports("monthly", path.parent)

    @patch("builtins.print")
    @patch("evaluate.subprocess.run")
    def test_offline_replay_checks_all_reports_without_a_client(self, run, output):
        evaluate.main(["--reports", str(self.root)])
        for case in evaluate.CASES:
            output.assert_any_call(f"{case} passed")
        (self.root / "r2/clarity-report.md").unlink()
        with self.assertRaisesRegex(SystemExit, "r2.*clarity-report"):
            evaluate.main(["--reports", str(self.root)])
        run.assert_not_called()

    def test_fresh_generation_uses_checkout_skills_and_propagates_failures(self):
        def generate(command, *, cwd, input, **kwargs):
            case = next(name for name, text in evaluate.CASES.items() if text in input)
            source = Path("prd-reviewer/SKILL.md")
            self.assertEqual((cwd / "prd/skills" / source).read_bytes(),
                             (evaluate.SKILLS / source).read_bytes())
            self.assertFalse((cwd / case).exists())
            self.assertTrue(kwargs["check"])
            if case == "monthly":
                raise subprocess.CalledProcessError(1, command)
            write_reports(cwd / case, case)

        with patch("evaluate.subprocess.run", side_effect=generate) as run, patch("builtins.print"):
            with self.assertRaisesRegex(SystemExit, "^monthly:"):
                evaluate.main([])
            self.assertEqual(len({call.kwargs["cwd"] for call in run.call_args_list}), 4)
