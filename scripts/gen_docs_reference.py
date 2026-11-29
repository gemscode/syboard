# Copyright 2026 The Syboard Authors
# SPDX-License-Identifier: Apache-2.0
"""Writes the documentation's generated pages from the code, so they never drift from it: docs/reference/cli.md from the syboard
command's own argument parser, docs/reference/requirements.md from resources.REQUIREMENTS and resources.CHECKLIST,
docs/reference/catalog.md from the harness's catalog in catalog_data, and docs/release-notes.md from CHANGELOG.md.

Run from the repository root: python3 scripts/gen_docs_reference.py [--check]. With --check it exits 1 when a page differs from
what the code gives (CI can run it)."""
import argparse
import datetime
import html
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from syboard import __version__, catalog, catalog_data, resources  # noqa: E402
from syboard.cli import parser  # noqa: E402

OUT = os.path.join(ROOT, "docs", "reference", "cli.md")
REQ_OUT = os.path.join(ROOT, "docs", "reference", "requirements.md")
CATALOG_OUT = os.path.join(ROOT, "docs", "reference", "catalog.md")
NOTES_OUT = os.path.join(ROOT, "docs", "release-notes.md")
CHANGELOG = os.path.join(ROOT, "CHANGELOG.md")


def day(iso):
    d = datetime.date.fromisoformat(iso)
    return iso, f"{d.strftime('%B')} {d.day}, {d.year}"


def release_date():
    """The date of the newest version in CHANGELOG.md, as (ISO date, "Month D, YYYY"): the generated pages carry it."""
    m = re.search(r"^## \d+\.\d+\.\d+ \((\d{4}-\d{2}-\d{2})\)", open(CHANGELOG, encoding="utf-8").read(), re.M)
    if not m:
        raise SystemExit("CHANGELOG.md has no version heading such as '## 0.3.0 (2026-11-29)'")
    return day(m.group(1))


def header(title, source, updated):
    """A generated page's front matter and first lines: its version and date, and where it comes from."""
    iso, when = updated
    return ["---", f"version: {__version__}", f"updated: {iso}", "---", "", f"# {title}", "",
            f"Version {__version__} · Updated {when} · Generated from {source} by `scripts/gen_docs_reference.py`.", ""]


EXAMPLES = {
    "node plan": "syboard node plan 203.0.113.10 --ssh-key ~/.ssh/my-node",
    "node install": "syboard node install 203.0.113.10 --ssh-key ~/.ssh/my-node --name node-1 --apply",
    "node verify": "syboard node verify 203.0.113.10 --ssh-key ~/.ssh/my-node --name node-1",
    "node journal": 'syboard node journal 203.0.113.10 --ssh-key ~/.ssh/my-node --since "2026-01-31 08:50:00" --until "2026-01-31 09:10:00"',
    "cloud": "syboard cloud node-1 --what server",
    "catalog list": "syboard catalog list --kind check",
    "catalog show": "syboard catalog show node deploy",
}


def subparsers(p):
    for a in p._actions:
        if isinstance(a, argparse._SubParsersAction):
            helps = {c.dest: c.help for c in a._choices_actions}
            for name, sp in a.choices.items():
                yield name, sp, helps.get(name, "")


def commands():
    out = []
    for name, sp, h in subparsers(parser()):
        inner = list(subparsers(sp))
        if inner:
            for verb, vp, vh in inner:
                out.append((f"{name} {verb}", vp, vh))
        else:
            out.append((name, sp, h))
    return out


def flag_rows(p):
    rows = []
    for a in p._actions:
        if isinstance(a, (argparse._HelpAction, argparse._SubParsersAction)):
            continue
        if a.option_strings:
            name = ", ".join(a.option_strings) + ("" if a.nargs == 0 else f" <{a.dest.replace('_', '-')}>")
        else:
            name = f"<{a.dest}>"
        what = (a.help or "").rstrip(".")
        if a.choices:
            what += ("; " if what else "") + "one of " + ", ".join(f"`{c}`" for c in a.choices)
        default = "" if a.default in (None, False, argparse.SUPPRESS) or a.nargs == 0 else f"`{a.default}`"
        req = "yes" if (a.required or not a.option_strings) else ""
        rows.append(f"| `{name}` | {what} | {req} | {default} |")
    return rows


def page():
    cmds = commands()
    lines = header("CLI reference", "the `syboard` command's own parser", release_date()) + [
             "The `syboard` command has three command groups: `node` works on a node's machine over SSH, `cloud` reads a Hetzner Cloud "
             "server, and `catalog` reads the harness's catalog that ships inside `syboard`. Every command prints text, or JSON with "
             "`--json`. `syboard --version` prints the version, and `syboard <command> --help` prints a command's help.", "",
             "## Commands", "", "| Command | Description | Example |", "|---|---|---|"]
    for name, _, h in cmds:
        lines.append(f"| `syboard {name}` | {h[:1].upper() + h[1:] if h else ''} | `{EXAMPLES.get(name, 'syboard ' + name)}` |")
    lines += ["", "## Options of each command", ""]
    for name, p, h in cmds:
        lines += [f"### syboard {name}", "", (h[:1].upper() + h[1:] + ".") if h else "", "", "```", p.format_usage().strip(), "```", "",
                  "| Option | Description | Required | Default |", "|---|---|---|---|"] + flag_rows(p) + [""]
    lines += ["## Exit codes", "", "| Code | Meaning |", "|---|---|",
              "| `0` | The command did what it was asked: the plan was shown, every install step is done, every check passed, the log or "
              "server was read, or the catalog was shown. |",
              "| `1` | The command was refused or failed: a missing SSH key, an invalid name, a machine below the minimum, a check that did "
              "not pass, a machine that did not answer, records that could not be written, or a catalog entry that does not exist. The "
              "reason is printed on standard error. |",
              "| `2` | The command line itself was wrong: an unknown command or a missing required option. |",
              "| `130` | Interrupted with Ctrl-C. |",
              "| `141` | The program reading the output stopped early, for example `head` after `syboard catalog list --json`. "
              "Nothing is printed on standard error. |", "",
              "## Environment", "", "| Variable | Used by | What it holds |", "|---|---|---|",
              "| `HETZNER_API_KEY` | `syboard cloud` | The Hetzner Cloud API token, read from the environment or from the file "
              "`--env-file` names. It is sent only to Hetzner's API address. |", "",
              "## Files", "", "| Path | Written by | What it holds |", "|---|---|---|",
              "| `~/.syboard/deployments/<host>.jsonl` | `node install --apply`, `node verify` | One JSON record per install step and per "
              "verified module, with a summary per full verify run. The next `node verify` reads the containers' restart counts from it. |", ""]
    return "\n".join(lines)


def cell(v):
    return str(v).replace("|", "\\|") if v not in (None, "") else ""


def requirements_page():
    lines = header("Node requirements and checklist", "`src/syboard/resources.py`", release_date()) + [
             "## Requirements", "",
             "`syboard node plan` measures a machine against these requirements, and `syboard node install` refuses a machine below any "
             "minimum. A JSON file of the same shape replaces them with `--requirements`.", "",
             "| Requirement | Minimum | Recommended | Why |", "|---|---|---|---|"]
    for r in resources.REQUIREMENTS:
        unit = f" {r['unit']}" if r.get("unit") else ""
        rec = f"{r['recommended']}{unit}" if r.get("recommended") is not None else ""
        lines.append(f"| {cell(r['what'])} (`{r['id']}`) | {cell(str(r['minimum']) + unit)} | {cell(rec)} | {cell(r['why'])} |")
    cl = resources.CHECKLIST
    lines += ["", "## Checklist", "",
              f"`syboard node verify` checks each module of the checklist (version {cl.get('version')}) at three levels. A JSON file of the "
              "same shape replaces it with `--checklist`.", "", "| Level | What passes |", "|---|---|"]
    for level, what in cl["levels"].items():
        lines.append(f"| {level} | {cell(what)} |")
    lines += ["", "| Module | What it is | Present | Running | Working | Fix when it fails |", "|---|---|---|---|---|---|"]
    for m in cl["modules"]:
        chk = lambda k: ", ".join(f"`{x}`" for x in m.get(k) or []) or ""  # noqa: E731
        lines.append(f"| `{m['id']}` | {cell(m['name'])} | {chk('present')} | {chk('running')} | {chk('working')} | {cell(m.get('fix'))} |")
    lines += ["", "One more row, `coverage`, checks that every container on the machine belongs to a module.", "",
              "### Not checked", "", "| What | Why |", "|---|---|"]
    for n in cl.get("not_checked") or []:
        lines.append(f"| {cell(n['what'])} | {cell(n['why'])} |")
    return "\n".join(lines) + "\n"


def esc(v):
    """A table cell's text: pipes escaped, and < and > as entities so that <node> shows instead of being read as a tag."""
    return cell(v).replace("<", "&lt;").replace(">", "&gt;")


def code(v):
    """A cell's code: a code span, or an HTML code element with the pipe as an entity when the value holds a pipe (a table splits on a
    bare pipe, and MkDocs keeps the backslash of an escaped pipe inside a code span); - when empty."""
    if not v:
        return "-"
    s = str(v)
    return "<code>" + html.escape(s, quote=False).replace("|", "&#124;") + "</code>" if "|" in s else f"`{s}`"


WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}


def words(n):
    return WORDS.get(n, str(n))


def when_cell(f):
    """A flow's condition: its code, then the condition its states' texts add, or - when it has neither."""
    out = [code(f["when"])] if f.get("when") else []
    if f.get("note"):
        out.append(esc(f["note"]))
    return " ".join(out) or "-"


def command_section(u):
    """One command of the harness in full: its description, usage, options, effect, preconditions, records, exit codes, permissions."""
    i = u["interface"]
    lines = [f"### {u['name']}", "", esc(u["description"]), "", "```text", i["usage"], "```", ""]
    if i.get("options"):
        lines += ["| Option | Description | Required | Default |", "|---|---|---|---|"]
        for o in i["options"]:
            name = o["name"] + (" VALUE" if o.get("value") else "")
            default = esc(o["default"]) if o.get("default") not in (None, "") else ""
            lines.append(f"| `{name}` | {esc(o.get('help'))} | {'yes' if o.get('required') else ''} | {default} |")
        lines.append("")
    for label, key in (("Effect", "effect"), ("Preconditions", "preconditions"), ("Records", "records"), ("Exit codes", "exit_codes")):
        if u.get(key):
            lines.append(f"- **{label}**: {esc(u[key])}")
    if u["permissions"]:
        lines.append(f"- **Permissions**: {', '.join(f'`{p}`' for p in u['permissions'])}")
    return lines + [""]


def part_row(pt):
    flag, _, when = (pt.get("option") or "").partition(", ")
    cmd = code(pt["command"]) + (f" {code(flag)}" if flag else "") + (f" ({esc(when)})" if when else "")
    steps = ", ".join(s + (f" ({pt['conditional'][s]})" if s in pt["conditional"] else "") for s in pt["steps"])
    if pt.get("reads"):
        steps = f"reads {pt['reads']}" + (f"; then {steps}" if steps else "")
    mods = ", ".join(f"`{m}`" for m in pt["modules"]) or (esc(pt["note"]) if pt.get("note") else "-")
    return f"| {pt['part']}. {esc(pt['title'])} | `{pt['phase']}` | `{pt['process']}` | {cmd} | {esc(steps) or '-'} | {mods} |"


def catalog_page():
    n = catalog.counts()
    fns = sum(v for k, v in n.items() if k != "process")
    procs = catalog_data.PROCESSES
    lc = next(p for p in procs if p["parts"])
    shapes = sorted({pt["process"] for pt in lc["parts"]})
    lines = header("Harness catalog", "`src/syboard/catalog_data.py`", day(catalog_data.AS_OF)) + [
        f"The catalog lists every function of the Syboard harness and the {words(len(procs))} processes of a node's lifecycle, as of "
        f"{catalog_data.AS_OF}: {fns} functions and {len(procs)} processes. The harness itself comes in a later release; the catalog "
        "ships inside `syboard` now, so you can read what it does. `syboard catalog list` lists the entries, and `syboard catalog show "
        "ID` prints one in full with the functions it reaches, the functions that reach it and the process states that call it. See "
        "[Read the harness's catalog](../guides/read-the-catalog.md) and "
        "[How the harness and a node's lifecycle work](../concepts/harness-and-lifecycle.md).", "",
        "| Kind | What it holds | Entries |", "|---|---|---|"]
    lines += [f"| `{k}` | {what[:1].upper() + what[1:]} | {n[k]} |" for k, what in catalog.KINDS.items()]
    for k, what in catalog.KINDS.items():
        if k == "process":
            continue
        units = [u for u in catalog_data.UNITS if u["kind"] == k]
        lines += ["", f"## {what[:1].upper() + what[1:]}", ""]
        if k == "cli":
            lines += ["Each command shows its usage and options, then its effect, preconditions, records, exit codes and the governance "
                      "permissions it needs.", ""]
            for u in units:
                lines += command_section(u)
        elif k == "kernel":
            lines += ["| Contract | What it does | Governance |", "|---|---|---|"]
            lines += [f"| `{u['id']}` | {esc(u['description'])} | {esc(u['effect'])} |" for u in units]
        elif k == "step":
            lines += ["| Step | What it does | Command | Stage, position | How it runs |", "|---|---|---|---|---|"]
            lines += [f"| `{u['id']}` | {esc(u['description'])} | {code(u['interface']['command'])} | {u['interface']['stage']}, "
                      f"{u['interface']['position']} | {esc(u['effect'])} |" for u in units]
        elif k == "check":
            lines += ["| Check | What it checks | Level | Modules |", "|---|---|---|---|"]
            lines += [f"| `{u['id']}` | {esc(u['description'])} | {', '.join(u['interface']['levels']) or '-'} | "
                      f"{', '.join(f'`{m}`' for m in u['interface']['modules']) or '-'} |" for u in units]
        else:
            lines += ["| Job | What it does | Subject |", "|---|---|---|"]
            lines += [f"| `{u['id']}` | {esc(u['description'])} | {code(u['interface']['subject'])} |" for u in units]
    lines += ["", "## The processes of a node's lifecycle", "",
              f"A node's lifecycle is one macro process, `{lc['id']}`, that runs {words(len(lc['parts']))} parts in order, skipping the "
              f"parts a run does not carry. Each part is an instance of one of {words(len(shapes))} part processes. A runner drives every "
              "process as a state machine: its service tasks call the harness's functions, its user tasks wait for the operator's "
              "decision card, its receive tasks wait for a part's process to end, and a step that fails runs again until a breaker "
              "reports it and holds the run."]
    for p in procs:
        lines += ["", f"### {p['title']}", "", f"`{p['id']}`. {esc(p['purpose'])}", "",
                  f"- **Trigger**: {esc(p['trigger'])}", f"- **Outcomes**: {', '.join(f'`{o}`' for o in p['outcomes'])}",
                  f"- **Actors**: {esc('; '.join(p['actors']))}", f"- **Rule**: {esc(p['rule'])}",
                  f"- **Covers**: {esc('; '.join(p['covers']))}", f"- **Not covered**: {esc('; '.join(p['not_covered']))}"]
        if p["parts"]:
            lines += ["", "| Part | Phase | Process | Command | Steps | Modules verified |", "|---|---|---|---|---|---|"]
            lines += [part_row(pt) for pt in p["parts"]]
        lines += ["", "| State | Type | What happens | Calls |", "|---|---|---|---|"]
        lines += [f"| `{s['id']}` | {s['type']} | {esc(s['name'])} | {', '.join(code(f) for f in s['functions']) or '-'} |"
                  for s in p["states"]]
        lines += ["", "| From | To | On | When |", "|---|---|---|---|"]
        lines += [f"| `{f['from']}` | `{f['to']}` | {esc(f['on']) or '-'} | {when_cell(f)} |" for f in p["flows"]]
    return "\n".join(lines) + "\n"


def notes_page():
    text = open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8").read()
    body = text.split("\n", 1)[1] if text.startswith("# ") else text
    iso, when = release_date()
    return "\n".join(["---", f"version: {__version__}", f"updated: {iso}", "---", "", "# Release notes", "",
                      f"Version {__version__} · Updated {when} · Copied from `CHANGELOG.md` by `scripts/gen_docs_reference.py`.",
                      ""]) + body


if __name__ == "__main__":
    pages = {OUT: page(), REQ_OUT: requirements_page(), CATALOG_OUT: catalog_page(), NOTES_OUT: notes_page()}
    if "--check" in sys.argv:
        stale = [p for p, text in pages.items() if not os.path.exists(p) or open(p, encoding="utf-8").read() != text]
        print("the generated pages are up to date" if not stale else
              "differs from the code: " + ", ".join(os.path.relpath(p, ROOT) for p in stale) + " (run scripts/gen_docs_reference.py)")
        sys.exit(1 if stale else 0)
    for p, text in pages.items():
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        print(os.path.relpath(p, ROOT))
