"""Check a split proposal, its standalone PRDs and their reviews without editing them."""
import argparse
import hashlib
import re
import sys
from graphlib import CycleError, TopologicalSorter
from html import unescape
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

REPORTS = ("completeness-report.md", "clarity-report.md", "review-report.md")


def read(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Expected a regular file at {path}")
    return path.read_text(encoding="utf-8")


def fields(line):
    if not line.startswith("|") or not line.endswith("|"):
        raise ValueError("Enclose each table row in pipes")
    return [cell.strip().replace(r"\|", "|") for cell in re.split(r"(?<!\\)\|", line[1:-1])]


def table(path, prefix, width):
    """Use one ID table per document, leaving localized prose and other tables alone."""
    lines = list(prose_lines(read(path)))
    starts = [i for i, line in enumerate(lines) if re.match(r"^\|\s*ID\s*\|", line)]
    if len(starts) != 1:
        raise ValueError(f"{path} needs one table starting with | ID |")
    start = starts[0]
    if start + 1 >= len(lines) or len(fields(lines[start])) != width:
        raise ValueError(f"Expected {width} columns in {path}")
    separator = fields(lines[start + 1])
    if len(separator) != width or not all(re.fullmatch(r":?-+:?", cell) for cell in separator):
        raise ValueError(f"Invalid table separator in {path}")
    rows = {}
    end = next((i for i in range(start + 2, len(lines)) if not lines[i]), len(lines))
    for line in lines[:start] + lines[end:]:
        if re.match(rf"^\|\s*[{prefix}][0-9]+\s*\|", line):
            raise ValueError(f"ID row outside the table in {path}")
    for number, line in enumerate(lines[start + 2:end], start + 3):
        cells = fields(line)
        key = cells[0]
        if len(cells) != width or not all(cells) or not re.fullmatch(f"[{prefix}][1-9][0-9]*", key):
            raise ValueError(f"Invalid ID or missing fields in {path} on line {number}")
        if key in rows:
            raise ValueError(f"Duplicate {key} in {path}")
        rows[key] = cells[1:]
    if not rows:
        raise ValueError(f"Empty ID table in {path}")
    return rows


def ids(value, allowed, owner):
    items = [part.strip() for part in value.split(",")]
    if len(items) != len(set(items)):
        raise ValueError(f"Duplicate IDs for {owner}")
    unknown = set(items).difference(allowed)
    if unknown:
        raise ValueError(f"Unknown IDs for {owner}: {sorted(unknown)}")
    return set(items)


def match(expected, actual, label):
    if set(expected) != set(actual):
        missing = sorted(set(expected) - set(actual))
        extra = sorted(set(actual) - set(expected))
        raise ValueError(f"{label}: missing {missing}, unexpected {extra}")


def sections(path, *, draft=False):
    """Collect named sections using the simple Markdown format in the writing guide."""
    text = "\n".join(prose_lines(read(path), keep_quotes=not draft))
    parts = re.split(r"^##[ \t]+(.+)$", text, flags=re.MULTILINE)
    if draft and any(linked_nodes(parts[0])):
        raise ValueError(f"Move Figma node links into a mapped section in {path}")
    result = {}
    for title, body in zip(parts[1::2], parts[2::2]):
        title = title.strip().replace(r"\|", "|")
        if title in result or not body.strip():
            raise ValueError(f"Duplicate or empty section in {path}: {title}")
        result[title] = body
    return result


LIST_ITEM = re.compile(r" {0,3}(?:[-+*]|[0-9]{1,9}[.)])(?: {1,4}(?=\S)| |$)")
THEMATIC_BREAK = re.compile(r" {0,3}([*_-])(?: *\1){2,} *$")
HEADING = re.compile(r" {0,3}#{1,6}(?: |$)")
FENCE = re.compile(r" {0,3}(`{3,}|~{3,})")
QUOTE = re.compile(r" {0,3}> ?")
HTML_BLOCK = re.compile(r" {0,3}<(pre|script|style|textarea)(?=\s|>|$)", re.I)
CODE_SPAN = re.compile(r"(?<![\\`])(`+)(?!`)(.*?)(?<!`)\1(?!`)")
SCOPE_KEY = re.compile(r"(?:S[0-9]+|overall|proposal|ai-proposal)@[0-9a-f]{16}")
LINK_TITLE = r"""(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\((?:\\.|[^()\\])*\))"""
REFERENCE = re.compile(
    r"^ {0,3}\[[^\[\]\n]+\]:[ \t]*(?:\n[ \t]*)?(?:<[^<>\n]*>|\S+)"
    rf"(?:(?:[ \t]+|[ \t]*\n[ \t]*){LINK_TITLE})?[ \t]*$", re.MULTILINE
)


def container_content(raw, containers, paragraph):
    """Keep the outer list when a nested quotation or list ends."""
    prefix = ""
    for index, width in enumerate(containers):
        if width is None:  # Block quote
            quote = QUOTE.match(raw)
            if quote:
                prefix += quote[0]
                raw = raw[quote.end():]
                continue
        elif raw.startswith(" " * width):
            raw = raw[width:]
            continue

        # Markdown permits a paragraph to continue without repeating its prefix.
        if paragraph and raw.strip() and not any(p.match(raw) for p in
                (LIST_ITEM, QUOTE, HEADING, FENCE, THEMATIC_BREAK, HTML_BLOCK)):
            break
        del containers[index:]
        break
    return prefix, raw


def block_lines(text, keep_quotes):
    """Strip code and comments, preserving a blank line for every excluded line."""
    containers = []  # List content widths and quote markers, from outer to inner
    fence = closing_tag = ""
    paragraph = comment = False
    for raw in text.expandtabs(4).splitlines():
        continuing, paragraph = paragraph, False
        if comment:
            _, end, raw = raw.partition("-->")
            if not end:
                yield ""
                continue
            comment = False
        if not raw.strip():
            yield ""
            continue
        depth = len(containers)
        prefix, line = container_content(raw, containers, continuing)
        if len(containers) < depth:
            fence = closing_tag = ""
            continuing = False
        if closing_tag:
            if closing_tag in line.lower():
                closing_tag = ""
            yield ""
            continue
        if fence:
            if FENCE.match(line) and line.strip().startswith(fence) and not line.strip().strip(fence[0]):
                fence = ""
            yield ""
            continue

        while not THEMATIC_BREAK.fullmatch(line):
            quote = QUOTE.match(line)
            item = LIST_ITEM.match(line)
            if quote:
                prefix += quote[0]
                containers.append(None)
                line = line[quote.end():]
            elif item:
                containers.append(item.end())
                line = line[item.end():]
            else:
                break
            continuing = False

        # Four spaces start code relative to the current container, but
        # indented code cannot interrupt an open paragraph.
        indented = line.startswith("    ")
        if indented and not continuing:
            yield ""
            continue
        tag = HTML_BLOCK.match(line)
        if tag:
            end = f"</{tag[1].lower()}>"
            if end not in line.lower():
                closing_tag = end
            yield ""
            continue
        marker = FENCE.match(line)
        if marker:
            fence = marker[1]
            yield ""
            continue
        line = re.sub(r"<!--.*?-->", "", line)
        if "<!--" in line:
            line = line.split("<!--", 1)[0]
            comment = True
        paragraph = bool(line.strip()) and not (THEMATIC_BREAK.fullmatch(line) or HEADING.match(line))
        # Older proposals use a leading '>' to mark dependencies.
        yield (prefix if keep_quotes else "") + (line.rstrip() if indented else line.strip())


def prose_lines(text, *, keep_quotes=False):
    """Link definitions and their optional titles may span several lines."""
    body = "\n".join(block_lines(text, keep_quotes))
    return REFERENCE.sub(lambda m: "\n" * m[0].count("\n"), body).split("\n")


def image_digests(draft, text):
    """Hash standalone Markdown images in document order."""
    for number, line in enumerate(prose_lines(text), 1):
        line = line.strip()
        if not line.startswith("!["):
            continue
        location = f"{draft} on line {number}"
        image = re.fullmatch(r"!\[([^\]]*)\]\(\s*(<[^<>]+>|[^\s<>]+)\s*\)", line)
        if not image or not image[1].strip():
            raise ValueError(f"Expected an image description and path in {location}")
        yield image_digest(draft.parent, image[2].strip("<>"), location)


def image_digest(folder, href, location):
    """Resolve the image from the child directory without leaving the run or following links."""
    source = unquote(href, errors="strict")
    if not source.strip() or re.search(r"[:\\\x00-\x1f]", source) or re.search(r"[?#]", href):
        raise ValueError(f"Expected a local image path in {location}")
    path = folder
    for part in source.split("/"):
        if not part or (part == ".." and path == folder.parent) or not path.is_dir():
            raise ValueError(f"Expected an image inside the run in {location}")
        path = path.parent if part == ".." else path / part
        if path.is_symlink():
            raise ValueError(f"Unexpected symlink in image path in {location}")
    if not path.is_file() or not path.stat().st_size:
        raise ValueError(f"Expected a nonempty image file in {location}")
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.digest()


NODE_ID = re.compile(r"I?[0-9]+[:-][0-9]+(?:;[0-9]+[:-][0-9]+)*")
INLINE_LINK = re.compile(
    r"(?<!\\)(!?)\[([^\]]*)\]\(\s*"
    r"(<[^<>]+>|(?:[^\s<>()]|\([^()\s]*\))+)"
    rf"(?:\s+{LINK_TITLE})?\s*\)"
)


def figma_node(href):
    """Identify a Figma design node within its file or branch, without fetching it."""
    url = urlsplit(href)
    if url.scheme != "https" or url.netloc.lower() not in {"figma.com", "www.figma.com"}:
        return None
    path = re.fullmatch(r"/(?:design|file|proto)/([A-Za-z0-9]+)(?:/branch/([A-Za-z0-9]+))?(?:/[^/]*)?/?",
                        url.path)
    nodes = parse_qs(url.query, keep_blank_values=True).get("node-id", [])
    if path and len(nodes) == 1 and NODE_ID.fullmatch(nodes[0]) and not re.search(r"\s", href):
        return path[2] or path[1], nodes[0].replace("-", ":")
    return None


def linked_nodes(body):
    """Read inline Markdown links with visible labels, excluding examples and images."""
    # Keep wrapped link titles together and preserve code-formatted labels.
    visible = CODE_SPAN.sub(lambda m: "x" if m[2].strip() else "", body)
    for image, label, href in INLINE_LINK.findall(visible):
        if not image and label.strip() and "figma.com/" in href.lower():
            node = figma_node(unescape(href.strip("<>")))
            if node:
                yield node


def check_nodes(path, assignments, headings):
    """Match each verified link to the owning requirement's section and vice versa."""
    links = {(heading, node) for heading, body in headings.items()
             for node in linked_nodes(heading + "\n" + body)}
    rows = table(path, "F", 6) if path.exists() else {}
    recorded = set()
    for key, (rule, state, href, status, basis) in rows.items():
        if rule not in assignments or state == "-" or basis == "-":
            raise ValueError(f"{path} {key} needs an assigned requirement, feature state and evidence")
        heading, = assignments[rule]
        node = figma_node(href)
        if status == "verified":
            if not node or (heading, node) not in links:
                raise ValueError(f"{path} {key} needs a matching Figma node link under {heading}")
        elif status == "candidate":
            if not node and not NODE_ID.fullmatch(href):
                raise ValueError(f"{path} {key} needs a candidate node link or ID")
        elif status != "missing" or href != "-":
            raise ValueError(f"{path} {key} has an invalid node status or target")
        if node:
            recorded.add((heading, node))
    for heading, _ in links - recorded:
        raise ValueError(f"Unrecorded Figma node under {heading} in {path.stem}/prd.md")


def prerequisites(key, body):
    """Recheck dependency lines in older AI assignment plans."""
    lines = [line.strip() for line in body.splitlines() if line.strip()]
    quotes = [line for line in lines if line.startswith(">")]
    if len(quotes) != 1 or not re.fullmatch(r">\s+\S.*", quotes[0]):
        raise ValueError(f"{key} needs one quoted line describing its inputs")
    if not any(not line.startswith((">", "#")) for line in lines):
        raise ValueError(f"{key} needs a description of the outcome")
    return set(re.findall(r"(?<![A-Za-z0-9_])S[0-9]+(?![A-Za-z0-9_])", quotes[0]))


def proposal(root, only=False, ai=False):
    path = root / "decomposition.md"
    if only:
        extra = [p.name for p in root.iterdir() if p != path and p.name != ".DS_Store"]
        if extra:
            raise ValueError(f"Expected the proposal alone, found {sorted(extra)}")
    children = {}
    for title, body in sections(path).items():
        if not re.match(r"S[0-9]", title):
            continue
        key, *name = title.split(maxsplit=1)
        if not re.fullmatch(r"S[1-9][0-9]*", key) or not name or key in children:
            raise ValueError(f"Invalid or duplicate outcome in {path}: {title}")
        children[key] = prerequisites(key, body) if ai else set()
    # One capability stays intact. Only actual splits produce a proposal file.
    if len(children) < 2:
        raise ValueError("No split to validate. Keep a single capability together.")
    for key, needs in children.items():
        unknown = needs.difference(children)
        if unknown:
            raise ValueError(f"{key} requires unknown tasks: {sorted(unknown)}")
    # TopologicalSorter also rejects a task that depends on itself.
    try:
        TopologicalSorter(children).prepare()
    except CycleError as error:
        raise ValueError("Circular prerequisites: " + " -> ".join(error.args[1])) from error
    prefix = "ai-proposal@" if ai else "proposal@"
    return children, prefix + hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def check_split(root):
    checks = root / "checks"
    if checks.is_symlink():
        raise ValueError("Expected a local checks directory")
    inventory = checks / "requirements.md"
    plan_key, _ = scoped_document(inventory)
    children, version = proposal(root, ai=plan_key.startswith("ai-proposal@"))
    if plan_key != version:
        raise ValueError(f"{inventory} must identify the current proposal {version}")
    requirements = table(inventory, "R", 3)
    folders = [p.name for p in root.iterdir() if re.fullmatch(r"S[1-9][0-9]*", p.name)
               and p.is_dir() and not p.is_symlink()]
    match(children, folders, "Child directories")
    match(children, [p.stem for p in checks.glob("S[0-9]*.md")], "Child mappings")
    figma = checks / "figma"
    if figma.is_symlink() or (figma.exists() and not figma.is_dir()):
        raise ValueError("Expected a local Figma mapping directory")
    for path in figma.glob("*.md"):
        if path.is_symlink() or path.stem not in children:
            raise ValueError(f"Unexpected Figma mapping: {path}")

    # Trace each assignment to a section of the draft without imposing a table on the PRD.
    targets = {key: set() for key in requirements}
    scopes = {}
    baseline = hashlib.sha256(inventory.read_bytes())
    for child in children:
        draft = root / child / "prd.md"
        headings = sections(draft, draft=True)
        if len(headings) < 2 or not any(
            line.strip() and not line.lstrip().startswith(("#", "|", "!["))
            for body in headings.values() for line in body.splitlines()
        ):
            raise ValueError(f"Expected a standalone PRD with prose and sections in {draft}")
        mapping = checks / f"{child}.md"
        assignments = table(mapping, "R", 2)
        for key, (heading,) in assignments.items():
            if key not in targets:
                raise ValueError(f"{child} refers to unknown {key}")
            if heading not in headings:
                raise ValueError(f"{child} maps {key} to a missing section: {heading}")
            targets[key].add(child)
        digest = baseline.copy()
        content = draft.read_bytes()
        digest.update(b"\0" + content)
        digest.update(b"\0" + mapping.read_bytes())
        nodes = figma / mapping.name
        check_nodes(nodes, assignments, headings)
        if nodes.exists():
            digest.update(b"\0figma\0" + nodes.read_bytes())
        for fingerprint in image_digests(draft, content.decode("utf-8")):
            digest.update(b"\0" + fingerprint)
        scopes[child] = f"{child}@{digest.hexdigest()[:16]}"

    path = checks / "joint-checks.md"
    joints = table(path, "J", 4) if path.exists() else {}
    for joint, (members, rules, _) in joints.items():
        if len(ids(members, children, joint)) < 2:
            raise ValueError(f"{joint} needs at least two distinct children")
        for key in ids(rules, requirements, joint):
            targets[key].add(joint)

    matrix = table(checks / "coverage-matrix.md", "R", 4)
    match(requirements, matrix, "Coverage matrix")
    expected = set(children) | set(joints)
    gaps = []
    for key, (assigned, status, _) in matrix.items():
        actual = set() if assigned == "-" else ids(assigned, expected, key)
        match(targets[key], actual, key)
        if status not in {"covered", "partial", "missing", "drift", "unknown"}:
            raise ValueError(f"{key} has an invalid coverage status")
        if not actual or status != "covered":
            gaps.append(f"{key} lacks a destination" if not actual else f"{key} is {status}")
    return scopes, expected, gaps


def scoped_document(path):
    """Use only visible scope keys for validation, but bind the original report text."""
    text = read(path)
    # Keep the displayed link label, excluding image and link metadata even
    # when the title is on the following line.
    body = "\n".join(prose_lines(text))
    visible = INLINE_LINK.sub(lambda m: "" if m[1] else m[2], body)
    keys = {value for _, value in CODE_SPAN.findall(visible) if SCOPE_KEY.fullmatch(value)}
    if len(keys) != 1:
        raise ValueError(f"{path} must identify a single scope in the report text")
    return keys.pop(), text


def check_scope(path, scope):
    key, text = scoped_document(path)
    if key != scope:
        raise ValueError(f"{path} must identify only the current scope {scope}")
    return text


def check_children(root, scopes):
    # Changes to joint behavior or a child finding require a new overall assessment.
    digest = hashlib.sha256()
    for name in ("decomposition.md", "checks/coverage-matrix.md", "checks/joint-checks.md"):
        if (root / name).exists():
            digest.update(hashlib.sha256(read(root / name).encode()).digest())
    for child, scope in scopes.items():
        reports = set()
        for name in REPORTS:
            path = root / child / name
            text = check_scope(path, scope)
            fingerprint = hashlib.sha256(text.strip().encode()).digest()
            if fingerprint in reports:
                raise ValueError(f"{path} duplicates another report")
            reports.add(fingerprint)
            digest.update(fingerprint)
    return f"overall@{digest.hexdigest()[:16]}"


def check_overall(root, scope, expected):
    path = root / "review-report.md"
    check_scope(path, scope)
    results = table(path, "SJ", 3)
    match(expected, results, "Overall review")
    for key, (status, _) in results.items():
        if status not in {"done", "limited", "incomplete"}:
            raise ValueError(f"{key} has an invalid review status")
        if status != "done":
            yield f"{key} review is {status}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    stage = parser.add_mutually_exclusive_group()
    stage.add_argument("--ai-proposal", action="store_true", help="Recheck an older AI assignment proposal")
    stage.add_argument("--proposal", action="store_true", help="Check a business capability proposal")
    stage.add_argument("--children", action="store_true", help="Check child reports and print the overall key")
    stage.add_argument("--reviews", action="store_true", help="Check child reports and the overall review")
    args = parser.parse_args()
    try:
        if args.proposal or args.ai_proposal:
            _, version = proposal(args.directory, only=True, ai=args.ai_proposal)
            print(version)
            return 0
        scopes, expected, gaps = check_split(args.directory)
        if args.children or args.reviews:
            overall = check_children(args.directory, scopes)
            print(overall)
            if args.reviews:
                gaps.extend(check_overall(args.directory, overall, expected))
        else:
            for scope in scopes.values():
                print(scope)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    for gap in gaps:
        print(gap, file=sys.stderr)
    return 1 if gaps else 0


if __name__ == "__main__":
    sys.exit(main())
