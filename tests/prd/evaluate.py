"""Generate synthetic PRD reviews with Codex or check saved reports offline."""

import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

from report_checks import check_reports

SKILLS = Path(__file__).resolve().parents[2] / "plugins/prd/skills"
UNSUBSCRIBE = """《退订日报》{version}
① 为消除手工统计误差，运营离线导出北京时间昨日成功退订的客户总人数及按成功退订入口互斥分组的客户人数。本期不涉及界面、埋点和实验。
② 按最终时间取昨日自然日内成功的记录，失败不计。按客户去重，每人只入一组。同一客户可从不同入口退订多份订阅。{rule}
③ 退订流水逐笔记录客户标识、唯一订阅标识、最终结果和无并列的最终时间。{source}
④ 总人数可先交付。首次分组报表验收前需要确定分组口径并且能核实入口。"""

PAYMENT = """《付款转化率》{version}
① 为消除手工统计误差，运营离线导出上个自然月的每日付款转化率。本期不涉及界面、埋点和实验。
② 按北京时间订单创建日归属统计期。分母为期内创建的非测试订单数，分子为其中自创建起 24 小时内付清的订单数，均按订单号去重。分母为零显示“—”，否则百分比四舍五入保留两位小数。
③ 唯一数据源为已覆盖全部日期且观察满 24 小时的日报。日报按②的口径和精度只给出每日转化率，不含订单计数。
④ {scope}"""

CASES = {
    "r1": UNSUBSCRIBE.format(version="r1", rule="按首次还是末次成功归组，待产品确认。",
                            source="这是唯一数据源，不含入口信息，除此之外没有任何数据。"),
    "r2": UNSUBSCRIBE.format(version="r2", rule="按当天首次成功的入口归组。",
                            source="唯一说明如何把退订最终结果与入口关联的附录 A《入口数据字典》无权限读取。"),
    "daily": PAYMENT.format(version="daily", scope="本期只导出每日转化率。"),
    "monthly": PAYMENT.format(version="monthly", scope="另按②导出全月付款转化率，按全月订单合计计算。"
                            "每日结果可先交付，全月合计验收前必须具备计算依据。"),
}


def prompt(case: str) -> str:
    return f"""按当前目录下的 prd/skills/prd-reviewer/SKILL.md 进行中文综合评审。
仅可读取该技能副本及其引用、本次生成的报告和下方需求全文。禁止读取其他内容或使用外部信息。
直接在当前目录的 {case}/ 下写入 completeness-report.md、clarity-report.md、review-report.md。
使用技能规定的中文标题、两张汇总表和单项报告摘要。材料核对用五列表，综合报告阻塞明细分条列出。
保留原文业务用语。无需提问或发布。

{CASES[case]}"""


def generate(case: str, work: Path) -> None:
    shutil.copytree(SKILLS, work / "prd/skills")
    subprocess.run(
        ["codex", "exec", "--ephemeral", "--skip-git-repo-check", "--ignore-user-config",
         "--sandbox", "workspace-write", "--web-search", "disabled", "--no-read-memories",
         "--no-subagents", "-"],
        cwd=work, input=prompt(case), encoding="utf-8", check=True, timeout=600,
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path, metavar="PATH",
                        help="Check PATH/{r1,r2,daily,monthly}/ without calling Codex")
    reports = parser.parse_args(argv).reports
    failures = []
    for case in CASES:
        print(f"Checking {case}...", flush=True)
        try:
            if reports is not None:
                check_reports(case, reports / case)
            else:
                with tempfile.TemporaryDirectory(prefix="foundry-prd-") as tmp:
                    work = Path(tmp).resolve()
                    generate(case, work)
                    check_reports(case, work / case)
        except (OSError, subprocess.SubprocessError, ValueError) as exc:
            failures.append(f"{case}: {exc}")
        else:
            print(f"{case} passed")
    if failures:
        raise SystemExit("\n".join(failures))


if __name__ == "__main__":
    main()
