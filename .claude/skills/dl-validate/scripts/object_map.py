#!/usr/bin/env python3
"""Build the object maps: three directed graphs of the repository (ADR-0016).

Usage (from anywhere):

    python .claude/skills/dl-validate/scripts/object_map.py [--root DIR] [--check] [--quiet]

Without --check it writes three files under .claude/map/. With --check it writes
nothing and exits 1 when a committed map differs from a fresh one. The docs check
runs the same comparison as its category "map".

The maps (tab-separated, one node per line, sorted, LF line ends, "-" for an empty cell)
    src.tsv    path  kind  label  defs  links          every source and config file in the git index
    docs.tsv   id    kind  home   label links          every doc, every ADR and every ID defined in /docs
    state.tsv  id    kind  state  label attrs  links   everything that has a state today

A links cell holds "relation:target,target" groups. A target is an ID or a path,
so a search for either finds the node and every node that points at it.

What a map is not
    It is not a rule and not a record. A label is a prefix of the text it points
    at, cut with an ellipsis. The doc, the CSV file or the code is right.

Inputs: the files in the git index, the Markdown under docs/, the storyboard CSV
files and three tables of .claude/state.md. No network, no clock and no package
outside the standard library. A file that git ignores is never opened, so `.env`
is never read. From `.env.example` only the variable names are taken.

Exit code: 0 when the maps are written or fresh, 1 when one is stale, 2 on an error.
"""

from __future__ import annotations

import argparse
import ast
import configparser
import re
import subprocess
import sys
import tomllib
import urllib.parse
from collections import Counter, defaultdict
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath

import check_docs as cd

MAP_DIR = ".claude/map"
HEADERS = {
    "src": ("path", "kind", "label", "defs", "links"),
    "docs": ("id", "kind", "home", "label", "links"),
    "state": ("id", "kind", "state", "label", "attrs", "links"),
}
REGENERATE = "python .claude/skills/dl-validate/scripts/object_map.py"

LABEL = 64  # the longest label of a doc or state node, in characters
SRC_LABEL = 80  # the longest label of a source file

Links = list[tuple[str, Iterable[str]]]


class MapError(Exception):
    """An input a map is built from is missing or cannot be read."""


@dataclass
class Node:
    """One line of state.tsv."""

    ident: str
    kind: str
    state: str
    label: str = ""
    attrs: list[tuple[str, str]] = field(default_factory=list)
    links: Links = field(default_factory=list)


# --------------------------------------------------------------------------
# Text
# --------------------------------------------------------------------------

SEPARATOR_RE = re.compile(r"^\s*\|[\s:|-]+\|\s*$")
RANGE_RE = re.compile(r"\b([A-Z]+)-(\d+) to (?:\1-)?(\d+)\b")
LONGEST_RANGE = 30  # a longer range is left as its two ends


def clean(text: str) -> str:
    """Return a Markdown cell as one line of plain text."""
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"<br\s*/?>", " ", text)
    text = text.replace("`", "").replace("*", "").replace("\\|", "|")
    return re.sub(r"\s+", " ", text).strip()


def cut(text: str, limit: int) -> str:
    """Return text, or its prefix on a word boundary with an ellipsis when it is too long."""
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0].rstrip(" ,;:(") + "…"


def cells(line: str) -> list[str]:
    """Split one Markdown table row into its cells."""
    inner = line.strip()
    inner = inner[1:] if inner.startswith("|") else inner
    inner = inner[:-1] if inner.endswith("|") else inner
    return [c.strip() for c in re.split(r"(?<!\\)\|", inner)]


def ids_in(text: str) -> list[str]:
    """Return every ID cited in text, read as the docs check reads it."""
    return [ident for _, ident in cd.cited_ids(cd.strip_link_targets(text))]


def id_key(ident: str) -> tuple[str, int]:
    """Sort IDs by family and then by number, and anything else by its text."""
    prefix, _, number = ident.rpartition("-")
    return (prefix, int(number)) if number.isdigit() else (ident, 0)


def link_cell(groups: Links) -> str:
    """Render 'relation:target,target' groups, dropping a relation with no target."""
    out = []
    for relation, targets in groups:
        ordered = sorted(set(targets), key=id_key)
        if ordered:
            out.append(relation + ":" + ",".join(ordered))
    return " ".join(out)


def tsv(header: Iterable[str], rows: Iterable[Iterable[str]]) -> str:
    """Render rows as tab-separated text. A cell holds no tab or line break; an empty one is '-'."""
    lines = ["\t".join(header)]
    for row in rows:
        lines.append("\t".join(re.sub(r"\s+", " ", cell).strip() or "-" for cell in row))
    return "\n".join(lines) + "\n"


def state_of(cell: str) -> str:
    """Return the state a cell opens with: its bold lead if it has one, without a date or a reason."""
    bold = re.match(r"\s*\*\*(.+?)\*\*", cell)
    text = clean(bold.group(1) if bold else cell)
    text = re.split(r"[:.;(,]", text, maxsplit=1)[0]
    return re.sub(r"\s+(?:on\s+)?\d{4}-\d{2}-\d{2}.*$", "", text).strip()


def expand_ranges(text: str) -> str:
    """Spell out 'H-1 to H-6' and 'ADR-0002 to 0007' as every ID in the range.

    A member that is not defined is dropped later, where the known IDs are at hand.
    """

    def spell(m: re.Match[str]) -> str:
        prefix, first, last = m.group(1), m.group(2), m.group(3)
        if len(first) != len(last) or not 0 < int(last) - int(first) < LONGEST_RANGE:
            return m.group(0)
        return ", ".join("%s-%0*d" % (prefix, len(first), n) for n in range(int(first), int(last) + 1))

    return RANGE_RE.sub(spell, text)


# --------------------------------------------------------------------------
# Markdown tables
# --------------------------------------------------------------------------

def table_rows(doc: cd.Doc) -> Iterator[tuple[str, str, list[str], list[str], str]]:
    """Yield (section, lead, header, cells, line) for every body row of every table in a doc.

    section is the number of the last numbered heading. lead is the last line of
    prose before the table.
    """
    section, lead, header = "", "", None
    for _, line in doc.prose():
        heading = cd.HEADING_RE.match(line)
        if heading:
            number = cd.NUMBERED_HEADING_RE.match(heading.group(2))
            if number and len(heading.group(1)) >= 2:
                section = number.group(1)
            header = None
        elif not line.lstrip().startswith("|"):
            header = None
            lead = line.strip() or lead
        elif header is None:
            header = cells(line)
        elif not SEPARATOR_RE.match(line):
            yield section, lead, header, cells(line), line


def section_tables(doc: cd.Doc, number: str) -> list[dict[str, str]]:
    """Return the rows of the tables in one numbered section, as header -> cell, plus '_lead'."""
    rows = []
    for section, lead, header, row, _ in table_rows(doc):
        if section == number:
            rows.append(dict(zip(header, row), _lead=lead))
    return rows


# --------------------------------------------------------------------------
# The docs map
# --------------------------------------------------------------------------

KINDS = {
    "INV": "invariant", "F": "finding", "A": "assumption", "OQ": "open-question",
    "PRIM": "primitive", "SC": "success-criterion", "NC": "non-claim", "S": "scope-item",
    "RB": "boundary-rule", "G": "gate", "P": "pipeline", "L": "llm-step",
    "BL": "backlog-item", "R": "risk", "X": "trace-flag", "E": "eng-rule",
    "TB": "trust-boundary", "Q": "owner-decision", "U": "unverified-claim",
    "T": "loose-term", "H": "history-req",
}
COMPONENT_HOME = "docs/05-architecture.md"
TRACE_DOC = "docs/07-traceability.md"
TRACE_SECTIONS = ("1", "2", "3", "4", "5")  # doc 07: the product's trace tables (ADR-0016 D5)
DOC_REF_RE = re.compile(r"(?i:\bdocs? )(0[1-9])\b|(?<![\w.-])(0[1-9])\s*§")


def doc_key(rel: str) -> str:
    """Return the short name a doc is cited by: 05, open-questions or ADR-0006."""
    m = re.match(r"docs/adr/(\d{4})-", rel)
    if m:
        return "ADR-" + m.group(1)
    m = re.match(r"docs/(\d\d)-", rel)
    return m.group(1) if m else PurePosixPath(rel).stem


def kind_of(ident: str, home: str) -> str:
    """Return what an ID is. C-nn is a component in doc 05 and a tension in open questions."""
    prefix = ident.rpartition("-")[0]
    if prefix == "C":
        return "component" if home == COMPONENT_HOME else "tension"
    return KINDS[prefix]


def defining_rows(docs: dict[str, cd.Doc]) -> Iterator[tuple[str, str, str, list[str], list[str], str]]:
    """Yield (id, home, section, header, cells, line) for every row that defines an ID in its home."""
    homes = sorted({home for listed in cd.HOMES.values() for home in listed})
    for home in homes:
        doc = docs.get(home)
        if doc is None:
            continue
        for section, _, header, row, line in table_rows(doc):
            m = cd.FIRST_CELL_RE.match(line)
            if m and home in cd.HOMES.get(m.group(1).rpartition("-")[0], ()):
                yield m.group(1), home, section, header, row, line


def trace_edges(docs: dict[str, cd.Doc]) -> dict[str, set[str]]:
    """Read the trace tables of doc 07: the IDs a row opens with point at the IDs in its other cells.

    A row may hold two tables side by side, parted by an empty cell. Text in
    brackets in the first cell is context, not a source. A range names every member.
    """
    edges: dict[str, set[str]] = defaultdict(set)
    doc = docs.get(TRACE_DOC)
    if doc is None:
        raise MapError("%s is missing; the trace links are read from it" % TRACE_DOC)
    for section, _, _, row, _ in table_rows(doc):
        if section.split(".")[0] not in TRACE_SECTIONS:
            continue
        group: list[str] = []
        for cell in [*row, ""]:
            if cell:
                group.append(cell)
                continue
            if len(group) > 1:
                sources = ids_in(expand_ranges(re.sub(r"\([^)]*\)", "", group[0])))
                targets = [i for c in group[1:] for i in ids_in(c)]
                for source in sources:
                    edges[source].update(targets)
            group = []
    return edges


def doc_refs(doc: cd.Doc, root: Path, docs: dict[str, cd.Doc]) -> set[str]:
    """Return the docs and ADRs a doc points at, by link, by ADR number or by 'doc 05' and '05 §'."""
    refs: set[str] = set()
    for _, line in doc.prose():
        for m in cd.LINK_RE.finditer(cd.strip_code_spans(line)):
            target = m.group(2).strip("<>").partition("#")[0]
            if not target or re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I):
                continue
            target = urllib.parse.unquote(target)
            dest = (doc.path.parent / target).resolve()
            if dest.is_relative_to(root) and dest.relative_to(root).as_posix() in docs:
                refs.add(dest.relative_to(root).as_posix())
        plain = cd.strip_link_targets(line)
        refs.update("ADR:" + i for i in ids_in(plain) if i.startswith("ADR-"))
        refs.update("NUM:" + (m.group(1) or m.group(2)) for m in DOC_REF_RE.finditer(plain))
    keys = set()
    for ref in refs:
        if ref.startswith("ADR:"):
            keys.add(ref[4:])
        elif ref.startswith("NUM:"):
            keys.add(ref[4:])
        elif ref.startswith("docs/"):
            keys.add(doc_key(ref))
    known = {doc_key(rel) for rel in docs if rel.startswith("docs/")}
    return (keys & known) - {doc_key(doc.rel)}


def docs_rows(root: Path, docs: dict[str, cd.Doc], known: set[str]) -> list[list[str]]:
    """Build docs.tsv: one node per doc and ADR, then one per ID defined in its home doc."""
    nodes: dict[tuple[str, str], dict[str, object]] = {}
    for ident, home, section, _, row, line in defining_rows(docs):
        node = nodes.setdefault((ident, home), {
            "section": section,
            "label": cut(clean(row[1]), LABEL) if len(row) > 1 else "",
            "cites": set(),
        })
        cited = set(ids_in(line)) | (set(ids_in(expand_ranges(line))) & known)
        node["cites"].update(cited - {ident})  # type: ignore[union-attr]

    trace = trace_edges(docs)
    defines: dict[str, Counter[str]] = defaultdict(Counter)
    id_lines = []
    for (ident, home), node in sorted(nodes.items(), key=lambda kv: (id_key(kv[0][0]), kv[0][1])):
        kind = kind_of(ident, home)
        defines[home][ident.rpartition("-")[0]] += 1
        traced = () if kind == "tension" else trace.get(ident, ())
        where = doc_key(home) + ("§" + str(node["section"]) if node["section"] else "")
        id_lines.append([ident, kind, where, str(node["label"]),
                         link_cell([("cites", node["cites"]), ("trace", traced)])])  # type: ignore[list-item]

    doc_lines = []
    for rel in sorted((r for r in docs if r.startswith("docs/")), key=lambda r: id_key(doc_key(r))):
        doc = docs[rel]
        title = clean(doc.lines[0].lstrip("#")) if doc.lines else ""
        title = re.sub(r"^(?:\d\d|ADR-\d{4})\s*·\s*", "", title)
        defined = ["%s=%d" % (p, n) for p, n in sorted(defines.get(rel, {}).items())]
        doc_lines.append([doc_key(rel), "adr" if "/adr/" in rel else "doc", rel, cut(title, LABEL),
                          link_cell([("cites", doc_refs(doc, root, docs)), ("defines", defined)])])
    return doc_lines + id_lines


# --------------------------------------------------------------------------
# The state map
# --------------------------------------------------------------------------

STATE_DOC = ".claude/state.md"
STAGES, SPRINTS, GATES = "2.1", "2.3", "2.6"  # the sections of state.md that are the record
KIND_ORDER = ("sum", "stage", "sprint", "gate", "epic", "story", "intake", "adr",
              "component", "owner-decision", "open-question")
STARTED = ("In progress", "In review", "Done")
# For each kind, the states that a session should see named at the top of the map.
WATCH = {
    "story": ("active", ("In sprint", "In progress", "In review")),
    "intake": ("new", ("New",)),
    "adr": ("proposed", ("Proposed",)),
    "component": ("in-build", ("In build",)),
    "owner-decision": ("open", ("Open", "Partly done")),
    "open-question": ("open", ("Open", "Partly answered")),
}


def stage_nodes(state: cd.Doc) -> list[Node]:
    """Read the loop stages from state.md, which is their record."""
    nodes = [Node("stage-" + r["#"], "stage", state_of(r.get("State", "")), clean(r.get("Stage", "")))
             for r in section_tables(state, STAGES) if r.get("#", "").isdigit()]
    if not nodes:
        raise MapError("%s §%s has no table of loop stages" % (STATE_DOC, STAGES))
    return nodes


def sprint_nodes(state: cd.Doc) -> list[Node]:
    """Read the sprints from state.md. A table with no State column takes it from the line above."""
    nodes = []
    for r in section_tables(state, SPRINTS):
        ident = clean(r.get("Sprint", ""))
        if not re.fullmatch(r"SP-\d+", ident):
            continue
        branch = re.search(r"release/[\w.-]+", r.get("Release branch", ""))
        stories = [i for i in ids_in(r.get("Stories", "")) if i.startswith(("ST-", "DL-"))]
        nodes.append(Node(ident, "sprint", state_of(r.get("State") or r["_lead"]),
                          cut(clean(r.get("Goal", "")), LABEL),
                          [("branch", branch.group(0))] if branch else [], [("has", stories)]))
    return nodes


def gate_nodes(state: cd.Doc) -> list[Node]:
    """Read the human gates from state.md: is a person named for each."""
    nodes = []
    for r in section_tables(state, GATES):
        m = re.match(r"(G-\d+)\s+(.*)", clean(r.get("Gate", "")))
        if m:
            named = clean(r.get("Named person", ""))
            nodes.append(Node(m.group(1), "gate", "Not named" if named.lower().startswith("not named") else "Named",
                              m.group(2), [("role", clean(r.get("Role", "")))], [("cites", ids_in(named))]))
    return nodes


def board_nodes(board: dict[str, list[dict[str, str]]]) -> list[Node]:
    """Read epics, stories and intake records from the storyboard CSV files, which are their record."""
    stories = board.get("stories", [])
    nodes = []
    for e in board.get("epics", []):
        mine = [s.get("Status", "") for s in stories if s.get("Epic ID") == e.get("Epic ID")]
        done = bool(mine) and all(s in ("Done", "Rejected") for s in mine)
        attrs = [("phase", e.get("Phase", "")), ("order", e.get("Proposed order", "")),
                 ("rank", e.get("Owner rank", "")), ("stories", str(len(mine))),
                 ("done", str(mine.count("Done")) if mine.count("Done") else "")]
        nodes.append(Node(e.get("Epic ID", ""), "epic", "Done" if done else "Open", e.get("Epic", ""), attrs))
    for s in stories:
        attrs = [("tier", s.get("Risk tier", "")), ("phase", s.get("Phase", "")), ("size", s.get("Size", "")),
                 ("confirmed", "yes" if s.get("Confirmed by owner") == "Yes" else ""),
                 ("ready", "yes" if cd.computed_ready(s) == "Ready" else "")]
        links: Links = [("epic", [s.get("Epic ID", "")]), ("needs", ids_in(s.get("Depends on", ""))),
                        ("from", ids_in(s.get("Source intake", "")))]
        nodes.append(Node(s.get("Story ID", ""), "story", s.get("Status", ""),
                          cut(s.get("Title", ""), LABEL), attrs, links))
    for i in board.get("intake", []):
        attrs = [("who", i.get("From", "")), ("type", i.get("Type", ""))]
        nodes.append(Node(i.get("Intake ID", ""), "intake", i.get("Disposition", ""), "", attrs))
    return nodes


def adr_nodes(docs: dict[str, cd.Doc]) -> list[Node]:
    """Read each ADR's status from its own status line."""
    nodes = []
    for rel in sorted(r for r in docs if re.match(r"docs/adr/\d{4}-", r)):
        doc, ident = docs[rel], doc_key(rel)
        status, line_no = cd.adr_status(doc)
        line = doc.lines[line_no - 1] if doc.lines else ""
        title = re.sub(r"^ADR-\d{4}\s*·\s*", "", clean(doc.lines[0].lstrip("#"))) if doc.lines else ""
        attrs = [("note", "in force")] if re.search(r"\bin force\b", line, re.I) else []
        nodes.append(Node(ident, "adr", status or "", cut(title, LABEL), attrs,
                          [("cites", [i for i in ids_in(line) if i != ident])]))
    return nodes


def component_nodes(docs: dict[str, cd.Doc], board: dict[str, list[dict[str, str]]]) -> list[Node]:
    """Derive each component's state from the stories that build it (state.md §1.2; doc 07 §3)."""
    status = {s.get("Story ID", ""): s.get("Status", "") for s in board.get("stories", [])}
    trace = trace_edges(docs)
    nodes = []
    for ident, home, _, _, row, _ in defining_rows(docs):
        if kind_of(ident, home) != "component":
            continue
        built_by = sorted({"ST-" + t[3:] for t in trace.get(ident, ()) if t.startswith("BL-")} & set(status),
                          key=id_key)
        states = [status[s] for s in built_by]
        if states and all(s == "Done" for s in states):
            state = "Built"
        elif any(s in STARTED for s in states):
            state = "In build"
        else:
            state = "Planned"
        nodes.append(Node(ident, "component", state, cut(clean(row[1]), LABEL) if len(row) > 1 else "",
                          [], [("built-by", built_by)]))
    return nodes


def question_nodes(docs: dict[str, cd.Doc]) -> list[Node]:
    """Read the owner's decisions (Q) and the open questions (OQ) with the state each row gives."""
    nodes = []
    for ident, home, _, header, row, _ in defining_rows(docs):
        kind = kind_of(ident, home)
        if kind not in ("owner-decision", "open-question"):
            continue
        column = next((i for i, h in enumerate(header) if clean(h) in ("State", "Status")), None)
        if column is None or column >= len(row):
            raise MapError("%s: the row of %s has no State or Status column" % (home, ident))
        nodes.append(Node(ident, kind, state_of(row[column]), cut(clean(row[1]), LABEL)))
    return nodes


def summary_nodes(nodes: list[Node]) -> list[Node]:
    """Count each kind by state, and name the nodes a session should look at first."""
    out = []
    for kind in KIND_ORDER:
        mine = [n for n in nodes if n.kind == kind]
        if kind in ("sum", "stage", "sprint", "gate") or not mine:
            continue
        counts = Counter(n.state for n in mine)
        tally = " ".join("%s=%d" % (s, c) for s, c in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])))
        links: Links = []
        if kind in WATCH:
            relation, states = WATCH[kind]
            links.append((relation, [n.ident for n in mine if n.state in states]))
        if kind == "story":
            links.append(("ready", [n.ident for n in mine if ("ready", "yes") in n.attrs and n.state == "Draft"]))
        out.append(Node("=" + kind, "sum", tally, "", [], links))
    return out


def state_rows(docs: dict[str, cd.Doc], board: dict[str, list[dict[str, str]]]) -> list[list[str]]:
    """Build state.tsv: counts first, then stages, sprints and gates, then every other node."""
    state = docs.get(STATE_DOC)
    if state is None:
        raise MapError("%s is missing; stages, sprints and gates are read from it" % STATE_DOC)
    nodes = (stage_nodes(state) + sprint_nodes(state) + gate_nodes(state) + board_nodes(board)
             + adr_nodes(docs) + component_nodes(docs, board) + question_nodes(docs))
    nodes = summary_nodes(nodes) + nodes
    nodes.sort(key=lambda n: (KIND_ORDER.index(n.kind), id_key(n.ident)))
    return [[n.ident, n.kind, n.state, n.label,
             "; ".join("%s=%s" % (k, v) for k, v in n.attrs if v and v != "–"), link_cell(n.links)]
            for n in nodes]


# --------------------------------------------------------------------------
# The source map
# --------------------------------------------------------------------------

ENV_NAME_RE = re.compile(r"^\s*(?:export\s+)?([A-Z][A-Z0-9_]*)\s*=", re.M)
HOOK_ID_RE = re.compile(r"^\s*-\s+id:\s*([\w.-]+)", re.M)
CONTRACT = "importlinter:contract:"


def tracked_files(root: Path) -> list[str]:
    """Return the files in the git index that exist in the working tree."""
    try:
        done = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--cached"],
                              capture_output=True, check=True)
    except (OSError, subprocess.CalledProcessError) as error:
        raise MapError("cannot list the git index under %s (%s); the source map needs a git work tree"
                       % (root, type(error).__name__)) from error
    names = sorted(set(done.stdout.decode("utf-8").split("\0")) - {""})
    return [n for n in names if (root / n).is_file()]


def source_kind(rel: str) -> str | None:
    """Return the kind of a source file, or None for a file the source map leaves out.

    Left out: docs/ and storyboard/, the harness's Markdown and maps, every other
    Markdown file outside .github/, the licence and the workbook. The docs check
    and the other two maps cover those.
    """
    path = PurePosixPath(rel)
    parts, name = path.parts, path.name
    if parts[0] in ("docs", "storyboard") or name == "LICENSE" or path.suffix in (".xlsx", ".xlsm"):
        return None
    if parts[0] == ".claude":
        return "harness" if path.suffix in (".py", ".ps1") else None
    if path.suffix == ".md" and parts[0] != ".github":
        return None
    if parts[0] == ".github" and "workflows" in parts:
        return "ci"
    if path.suffix == ".py":
        if "tests" in parts:
            return "test" if name.startswith("test_") else "test-support"
        return "module"
    return "package" if name == "pyproject.toml" else "config"


def read_text(path: Path) -> str | None:
    """Return a file's text, or None when it is not UTF-8 text."""
    try:
        return path.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        return None


def module_name(rel: str) -> str:
    """Return the dotted name a Python file is imported by."""
    parts = list(PurePosixPath(rel).with_suffix("").parts)
    if "src" in parts:
        parts = parts[parts.index("src") + 1:]
    if parts and parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def first_line(text: str, comments_only: bool = False) -> str:
    """Return the line a file opens with, without its comment or heading marks.

    Only the top of the file is read: blank lines, a shebang, a bare comment opener
    and a PowerShell help keyword are stepped over, and the next line is the label
    if it has three words or more. A section heading such as '# Secrets' is not one.
    """
    for line in text.splitlines():
        stripped = line.strip()
        said = stripped.lstrip("#/<!-*;").rstrip("->").strip()
        if not said or stripped.startswith("#!") or re.fullmatch(r"\.[A-Z]+", said):
            continue
        if comments_only and not stripped.startswith("#"):
            return ""
        return cut(clean(said), SRC_LABEL) if len(re.findall(r"[A-Za-z]{2,}", said)) >= 3 else ""
    return ""


def public_names(tree: ast.Module) -> list[str]:
    """Return a module's public top-level functions and classes, in source order. A function ends with ()."""
    names: list[str] = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            names.append(node.name + "()")
        elif isinstance(node, ast.ClassDef):
            names.append(node.name)
    return [n for n in names if not n.startswith("_")]


def resolve(name: str, members: list[str], rel: str, modules: dict[str, str]) -> set[str]:
    """Return the tracked files an import names: its member modules, the module, or a sibling script."""
    found = {modules[name + "." + m] for m in members if name + "." + m in modules}
    parts = name.split(".")
    while parts:
        if ".".join(parts) in modules:
            found.add(modules[".".join(parts)])
            break
        parts.pop()
    sibling = PurePosixPath(rel).with_name(name.split(".")[0] + ".py").as_posix()
    if not found and sibling in modules.values():
        found.add(sibling)
    return found


def imports_of(tree: ast.Module, rel: str, modules: dict[str, str]) -> tuple[set[str], set[str]]:
    """Return (files of this repository a module imports, third-party packages it imports)."""
    here = module_name(rel)
    package = here if rel.endswith("__init__.py") else here.rpartition(".")[0]
    inside: set[str] = set()
    outside: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            wanted = [(alias.name, [], False) for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                parent = package.split(".") if package else []
                parent = parent[: max(len(parent) - (node.level - 1), 0)]
                base = ".".join(parent + ([base] if base else []))
            wanted = [(base, [alias.name for alias in node.names], bool(node.level))]
        else:
            continue
        for name, members, relative in wanted:
            found = resolve(name, members, rel, modules)
            inside |= found
            top = name.split(".")[0]
            # The set of standard modules is that of the running Python; the project pins 3.12.
            if not found and not relative and top and top not in sys.stdlib_module_names:
                outside.add(top)
    return inside - {rel}, outside


def describe_python(rel: str, text: str, modules: dict[str, str]) -> tuple[str, list[str], Links]:
    """Return (label, public names, links) for a Python file, read without running it."""
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return "(does not parse)", [], []
    docstring = (ast.get_docstring(tree) or "").strip()
    inside, outside = imports_of(tree, rel, modules)
    label = cut(docstring.splitlines()[0], SRC_LABEL) if docstring else ""
    return label, public_names(tree), [("imports", inside), ("uses", outside)]


def describe_project(rel: str, text: str, projects: dict[str, str]) -> tuple[str, list[str], Links]:
    """Return (label, project name, links) for a pyproject.toml: what it needs here and from outside."""
    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError:
        return "(does not parse)", [], []
    project = data.get("project", {})
    wanted = list(project.get("dependencies", []))
    for group in data.get("dependency-groups", {}).values():
        wanted += [d for d in group if isinstance(d, str)]
    names = [m.group(0) for m in (re.match(r"[A-Za-z0-9_.-]+", d) for d in wanted) if m]
    needs = {projects[n] for n in names if n in projects and projects[n] != rel}
    return (cut(project.get("description", ""), SRC_LABEL), [project.get("name", "")],
            [("needs", needs), ("uses", {n for n in names if n not in projects})])


def import_contracts(text: str, modules: dict[str, str]) -> tuple[list[str], dict[str, set[str]]]:
    """Read .importlinter: the contract names, and for each source module the modules it must not import."""
    parser = configparser.ConfigParser(interpolation=None)
    try:
        parser.read_string(text)
    except configparser.Error:
        return [], {}
    names, forbids = [], defaultdict(set)
    for section in parser.sections():
        if not section.startswith(CONTRACT):
            continue
        names.append(section[len(CONTRACT):])
        if parser.get(section, "type", fallback="") != "forbidden":
            continue
        for source in parser.get(section, "source_modules", fallback="").split():
            for target in parser.get(section, "forbidden_modules", fallback="").split():
                forbids[modules.get(source, source)].add(modules.get(target, target))
    return names, forbids


def describe_other(rel: str, text: str, modules: dict[str, str]) -> tuple[str, list[str], Links]:
    """Return (label, names, links) for a config file. From an env file, take the variable names only."""
    name = PurePosixPath(rel).name
    if name.startswith(".env"):
        return first_line(text, comments_only=True), ENV_NAME_RE.findall(text), []
    if name == ".pre-commit-config.yaml":
        return first_line(text), HOOK_ID_RE.findall(text), []
    if name == ".importlinter":
        return first_line(text), import_contracts(text, modules)[0], []
    if name.endswith(".json"):
        named = re.search(r'^\s*"name"\s*:\s*"([^"]*)"', text, re.M)
        return ("name: " + named.group(1) if named else ""), [], []
    return first_line(text), [], []


def src_rows(root: Path, known: set[str]) -> list[list[str]]:
    """Build src.tsv: one node per source or config file in the git index."""
    files = tracked_files(root)
    kinds = {f: k for f in files if (k := source_kind(f))}
    modules = {module_name(f): f for f in files if f.endswith(".py")}
    texts = {f: read_text(root / f) for f in kinds}
    projects = {}
    for rel, kind in kinds.items():
        if kind == "package" and texts[rel]:
            name = describe_project(rel, texts[rel] or "", {})[1]
            projects.update({n: rel for n in name if n})
    forbids = import_contracts(texts.get(".importlinter") or "", modules)[1]

    rows = []
    for rel in sorted(kinds):
        text, kind = texts[rel], kinds[rel]
        if text is None or rel.endswith(".lock"):
            rows.append([rel, kind, "", "", ""])
            continue
        if rel.endswith(".py"):
            label, names, links = describe_python(rel, text, modules)
        elif kind == "package":
            label, names, links = describe_project(rel, text, projects)
        else:
            label, names, links = describe_other(rel, text, modules)
        # A harness script handles IDs as data (patterns, examples), so its row cites nothing.
        cited = set() if kind == "harness" else {i for line in text.splitlines() for i in ids_in(line)}
        links = [*links, ("forbids", forbids.get(rel, ())), ("cites", cited & known),
                 ("unresolved", cited - known)]
        rows.append([rel, kind, label, ",".join(names), link_cell(links)])
    return rows


# --------------------------------------------------------------------------
# Build, compare, write
# --------------------------------------------------------------------------

def build(root: Path) -> dict[str, str]:
    """Return the text of each map, keyed by its path from the repository root."""
    docs = cd.collect_docs(root)
    board = cd.read_board(root)
    defined = cd.defined_ids(docs, board)
    known = {ident for ids in defined.values() for ident in ids}
    rows = {"src": src_rows(root, known), "docs": docs_rows(root, docs, known), "state": state_rows(docs, board)}
    return {"%s/%s.tsv" % (MAP_DIR, name): tsv(HEADERS[name], rows[name]) for name in HEADERS}


def stale(root: Path) -> list[tuple[str, str]]:
    """Compare each committed map with a fresh one. Return (path, problem) for each that differs."""
    problems = []
    for rel, fresh in build(root).items():
        path = root / rel
        if not path.is_file():
            problems.append((rel, "the map is missing. Run: " + REGENERATE))
            continue
        have = path.read_bytes().decode("utf-8", errors="replace").replace("\r\n", "\n").splitlines()
        want = fresh.splitlines()
        if have != want:
            first = next((i for i, (a, b) in enumerate(zip(have, want)) if a != b), min(len(have), len(want)))
            problems.append((rel, "the map is stale: it has %d lines, a fresh one has %d, and they first "
                                  "differ at line %d. Run: %s" % (len(have), len(want), first + 1, REGENERATE)))
    return problems


def write(root: Path) -> list[tuple[str, int]]:
    """Write the three maps. Return (path, node count) for each."""
    written = []
    for rel, text in build(root).items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        written.append((rel, text.count("\n") - 1))
    return written


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Build or check the object maps under .claude/map/.")
    parser.add_argument("--root", help="repository root (default: found from this script's location)")
    parser.add_argument("--check", action="store_true", help="write nothing; exit 1 if a map is stale")
    parser.add_argument("--quiet", action="store_true", help="print problems only")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parents[4]
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        if args.check:
            problems = stale(root)
            for rel, problem in problems:
                print("%s:1: [map] %s" % (rel, problem))
            if not problems and not args.quiet:
                print("the object maps are fresh")
            return 1 if problems else 0
        for rel, count in write(root):
            if not args.quiet:
                print("wrote %s: %d nodes" % (rel, count))
    except MapError as error:
        print("error: %s" % error, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
