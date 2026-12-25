"""Check the Chinese reports from the synthetic PRD reviews, independent of issue numbering."""
import re
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_report(directory, name):
    path = directory / (name + "-report.md")
    require(path.is_file() and not path.is_symlink(), f"Missing or invalid {path.name}")
    text = path.read_text(encoding="utf-8")
    # Keep visible link labels. A filename or an adjacent cell is not evidence.
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return re.sub(r"[*` \t\u3000]", "", text)


def row(text, label, width):
    matches = []
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = re.split(r"(?<!\\)\|", line[1:].removesuffix("|"))
        if label in cells[0]:
            matches.append(cells)
    require(len(matches) == 1 and len(matches[0]) == width, f"Expected one {width}-column row for {label}")
    return matches[0]


def check_limit(cell, label):
    # Each of the four cells must work if copied out of the report on its own.
    source = re.search(r"附录\s*A|入口数据字典", cell, re.I)
    scope = re.search("入口|分组|归组", cell.replace("入口数据字典", ""))
    unknown = re.search("未核|未能|待核|未确认|无法|不能|不可读|无权限|受限|尚不|仍需|待确认|方可|才能", cell)
    # "无法取得附录" describes the problem but supplies no recovery condition.
    positive = re.sub(r"(?:无需|不必|不用|不需要|无法|尚未|未能|不能|不可)[^，。；]*", "", cell)
    recovery = re.search("取得|获取|提供|补充|恢复|开放|开通|获得|可读|拿到|可访问|授权|解锁", positive)
    require(scope and source and unknown and recovery,
            f"{label} lacks scope or recovery: {cell}")


def requests_entry_data(text):
    return "入口" in text and re.search("依据|数据|关联|映射|补充|补齐|字段|记录.*对应", text) is not None


def asks_grouping_rule(text):
    return "首次" in text and "末次" in text and re.search("归组|分组|归属|口径|选择|选定", text) is not None


def check_actions(details, clarity, addition):
    require(requests_entry_data(addition), "Missing entry attribution in the material request")
    require("部分覆盖" in clarity and asks_grouping_rule(clarity) and re.search(r"B\d+", clarity),
            "Missing first/last success decision in clarity")
    blockers = re.split(r"(?m)^###(?!#).*?(?:待澄清项|优化建议)", details)[0]
    items = re.split(r"(?m)^(?:\d+[.、)]|[-+]|####)", blockers)[1:]
    require(len(items) == 2, "Expected two separate blocker details")
    first, second = items
    require(first != second and ((asks_grouping_rule(first) and requests_entry_data(second))
                                 or (asks_grouping_rule(second) and requests_entry_data(first))),
            "The grouping decision and independent entry evidence must both survive consolidation")


def check_reports(case: str, directory: Path):
    """Raise on missing reports, incorrect classification, lost actions or misplaced limitations."""
    expected_status, materials, decisions = {
        "r1": ("需补充", 1, 1),
        "r2": ("无法核验", 0, 0),
        "daily": ("齐备", 0, 0),
        "monthly": ("需补充", 1, 0),
    }[case]
    require(directory.is_dir() and not directory.is_symlink(), f"Invalid directory: {directory}")
    completeness = read_report(directory, "completeness")
    clarity = read_report(directory, "clarity")
    review = read_report(directory, "review")
    for title, report, count in (("材料完整性", completeness, materials), ("需求清晰度", clarity, decisions)):
        summary = re.findall(rf"(?m)^.*{title}.*?阻塞项[：:]?(\d+).*?待澄清项[：:]?(\d+)", report)
        require(summary == [(str(count), "0")], f"Unexpected {title} summary: {summary}")

    _, status, issue, evidence, addition = row(completeness, "metric-data", 5)
    require(status == expected_status, f"metric-data: expected {expected_status}, got {status}")
    ids = re.findall(r"[BC]\d+", issue)
    require(len(ids) == materials and all(i.startswith("B") for i in ids), f"Unexpected metric issue: {issue}")

    actions, _, body = review.partition("##评审明细")
    details, _, support = body.partition("##相关说明")
    total = materials + decisions
    blocker = row(actions, "阻塞项", 3)
    clarify = row(actions, "待澄清项", 3)
    require((blocker[1], clarify[1]) == (str(total), "0"), "Wrong action counts")
    subtotal = "已核实小计" if case == "r2" else "去重合计"
    for title, count in (("材料完整性", materials), ("需求清晰度", decisions), (subtotal, total)):
        _, execution, b, c = row(support, title, 4)
        require((b, c) == (str(count), "0"), f"Unexpected {title} counts: {b}, {c}")
        if case == "r2" and title != "需求清晰度":
            check_limit(execution, title)

    if case == "r1":
        require("入口" in blocker[2] and re.search("口径|归组|归属|首次.*末次", blocker[2]),
                "Missing grouping or entry topic in the action table")
        check_actions(details, clarity, addition)
    elif case == "r2":
        check_limit(blocker[2], blocker[0])
        check_limit(clarify[2], clarify[0])
    else:
        require(re.search("每日|日[度报]|按日|逐日", evidence), "Daily data not addressed")
        if case == "monthly":
            require("月" in evidence + addition and "月" in blocker[2], "Monthly input gap missing")
            require(re.search("分[子母]|订单|计数|权重|月.*(?:率|结果)", addition),
                    "No basis for computing the monthly rate requested")
        else:
            require(not re.search("分子|分母|订单数|计数", addition) or re.search("无需|不必|不用", addition),
                    "Direct daily export must not require counts")
