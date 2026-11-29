# Copyright 2026 The Syboard Authors
# SPDX-License-Identifier: Apache-2.0
"""syboard catalog: the harness's catalog, read only.

Part 1 checks the embedded data: the counts of each kind, unique ids and names, the fields each kind carries and that none is empty or
only repeats the entry's name, every function an entry reaches present, the checks' levels and modules, the governance permissions
against the effects, and each process a whole state machine (one start, its outcomes its ends, every flow between two of its states,
every state reached from the start and reaching an end) whose states call functions of the catalog and whose parts run catalog steps
and verify catalog modules. Part 2 checks that the data names no person, address, domain, home folder, file of a repository, card
id, chat handle or loopback port; a maintainer can add private patterns to refuse, one regular expression per line, in a file named by
SYBOARD_CATALOG_PATTERNS, which stays outside the repository. Part 3 runs the commands themselves: the list, one kind, JSON, an entry
by its id, its name or its id without the kind in any case, a process, an unknown and an ambiguous entry, a wrong option, all with
the network shut off, and a reader that stops early.
Usage: python tests/test_catalog.py (exit 0 when every check passes)."""
import contextlib
import io
import json
import os
import re
import socket
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), "src")
sys.path.insert(0, SRC)
from syboard import catalog as K, catalog_data as D, cli, verify  # noqa: E402

ok = True


def check(name, cond, detail=""):
    global ok
    ok = ok and bool(cond)
    print(("PASS " if cond else "FAIL ") + name + (f"  ({detail})" if detail and not cond else ""))


def run(*argv):
    """cli.main on argv -> (exit code, standard output, standard error)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            rc = cli.main(list(argv))
        except SystemExit as e:
            rc = e.code
    return rc, out.getvalue(), err.getvalue()


def strings(obj):
    if isinstance(obj, dict):
        for v in obj.values():
            yield from strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from strings(v)
    elif isinstance(obj, str):
        yield obj


ENTRIES = K.entries()
IDS = [e["id"] for e in ENTRIES]
FUNCS = {u["id"]: u for u in D.UNITS}
PROCS = {p["id"]: p for p in D.PROCESSES}

# 1. the data
check("166 functions: 44 commands, 45 kernel contracts, 34 install steps, 35 checks and 8 jobs; 4 processes",
      K.counts() == {"cli": 44, "kernel": 45, "step": 34, "check": 35, "job": 8, "process": 4}, json.dumps(K.counts()))
check("every id is unique and starts with its kind", len(IDS) == len(set(IDS)) and all(e["id"].split(".", 1)[0] == e["kind"] for e in ENTRIES),
      str(len(IDS) - len(set(IDS))))
keys = {}
for e in ENTRIES:
    for key in {e["name"].casefold(), K.short_id(e).casefold()}:
        keys.setdefault(key, set()).add(e["id"])
shared = {k: sorted(v) for k, v in keys.items() if len(v) > 1}
check("no two entries share a name or an id without the kind, so each is found by either", not shared, json.dumps(shared)[:300])
need = {"id", "kind", "name", "summary", "description", "interface", "effect", "permissions", "depends_on"}
check("every function has its fields, and every command its usage, preconditions, records and exit codes",
      all(need <= set(u) for u in D.UNITS)
      and all(u["interface"]["usage"].startswith("harness ") and u["preconditions"] and u["records"] and u["exit_codes"]
              for u in D.UNITS if u["kind"] == "cli"),
      ", ".join(u["id"] for u in D.UNITS if not need <= set(u)))
empty = [u["id"] for u in D.UNITS if not u["description"].strip() or not u["effect"].strip()]
check("no function has an empty description or effect", not empty, ", ".join(empty))
STUB = re.compile(r"the [\w-]+ (check of node verify|step of [\w ]+)|the kernel's \w+ contract\.?|the job bridge's handler of .*", re.I)
stubs = [u["id"] for u in D.UNITS if STUB.fullmatch(u["description"].strip())]
check("every description says what the function does, not only its name", not stubs, ", ".join(stubs[:8]))
check("every summary is one line of at most 100 characters ending with a period",
      all(len(e["summary"]) <= 100 and e["summary"].endswith(".") and "\n" not in e["summary"] for e in ENTRIES),
      ", ".join(e["id"] for e in ENTRIES if len(e["summary"]) > 100 or not e["summary"].endswith(".")))
missing = sorted({d for u in D.UNITS for d in u["depends_on"] if d not in FUNCS})
check("every function an entry reaches is in the catalog", not missing, ", ".join(missing))
checks = [u for u in D.UNITS if u["kind"] == "check"]
bad_levels = [u["id"] for u in checks if not set(u["interface"]["levels"]) <= set(verify.LEVELS)
              or (u["interface"]["levels"] and not u["interface"]["modules"])]
check("every check's levels are present, running or working, and a check with a level names its modules", not bad_levels, ", ".join(bad_levels))
not_run = sorted(u["id"] for u in checks if u["id"] not in FUNCS["cli.node-verify"]["depends_on"])
check("node verify reaches every check", not not_run, ", ".join(not_run))
check("every kernel contract names its NATS subject",
      all(u["interface"].get("subject") == f"syb.<prefix>.kernel.{u['name']}" for u in D.UNITS if u["kind"] == "kernel"))
GOV = re.compile(r"checked by the node's governance on (\S+?)[,;\s]")
wrong = [u["id"] for u in D.UNITS if u["kind"] == "kernel"
         and u["permissions"] != ([GOV.search(u["effect"] + " ").group(1)] if GOV.search(u["effect"] + " ") else [])]
check("a kernel contract's permissions are the one its effect says the governance checks, and none otherwise", not wrong, ", ".join(wrong))
open_cmds = [u["id"] for u in D.UNITS if u["kind"] == "cli" and not u["permissions"] and not u["effect"].startswith("read only")]
check("a command that needs no permission only reads", not open_cmds, ", ".join(open_cmds))
STEPS = {"node deploy": {u["interface"]["step"] for u in D.UNITS if u["kind"] == "step" and u["interface"]["command"] == "node deploy"},
         "cloudflare host": {u["interface"]["step"] for u in D.UNITS if u["kind"] == "step" and u["interface"]["command"] == "cloudflare host"}}
MODULES = {m for u in checks for m in u["interface"]["modules"]}
for p in D.PROCESSES:
    states = {s["id"]: s for s in p["states"]}
    starts = [s["id"] for s in p["states"] if s["type"] == "startEvent"]
    ends = {s["id"] for s in p["states"] if s["type"] == "endEvent"}
    outs = {s: [f["to"] for f in p["flows"] if f["from"] == s] for s in states}
    ins = {s: [f["from"] for f in p["flows"] if f["to"] == s] for s in states}
    bad_flows = [f for f in p["flows"] if f["from"] not in states or f["to"] not in states]
    seen, todo = set(), list(starts[:1])
    while todo:
        x = todo.pop()
        if x not in seen:
            seen.add(x)
            todo += outs.get(x, [])
    back, todo = set(), list(ends)
    while todo:
        x = todo.pop()
        if x not in back:
            back.add(x)
            todo += ins.get(x, [])
    check(f"{p['id']}: one start with no flow in, its outcomes are its ends with no flow out, every other state has a flow out",
          len(starts) == 1 and not ins.get(starts[0]) and sorted(p["outcomes"]) == sorted(ends) and len(p["outcomes"]) == len(set(p["outcomes"]))
          and all(not outs[e] for e in ends) and all(outs[s] for s in states if s not in ends) and len(states) == len(p["states"]),
          f"starts {starts}, ends {sorted(ends)}, outcomes {p['outcomes']}")
    check(f"{p['id']}: every flow joins two of its states, every state is reached from the start and reaches an end",
          not bad_flows and seen == set(states) and back == set(states),
          f"bad flows {bad_flows[:2]}, unreached {sorted(set(states) - seen)}, dead ends {sorted(set(states) - back)}")
    calls = [f for s in p["states"] for f in s["functions"]]
    check(f"{p['id']}: every function its states call and every process its parts run are in the catalog",
          all(c in FUNCS for c in calls) and all(pt["process"] in PROCS for pt in p["parts"]), ", ".join(c for c in calls if c not in FUNCS))
    for pt in p["parts"]:
        check(f"{p['id']} part {pt['part']}: its steps are steps of {pt['command']}, its modules are modules of the checks",
              set(pt["steps"]) <= STEPS.get(pt["command"], set()) and set(pt["modules"]) <= MODULES
              and set(pt["conditional"]) <= set(pt["steps"]),
              f"steps {sorted(set(pt['steps']) - STEPS.get(pt['command'], set()))}, modules {sorted(set(pt['modules']) - MODULES)}")
lc = PROCS["process.node_lifecycle"]
check("the node lifecycle has its eight parts in order, each run by one of the part processes",
      [pt["part"] for pt in lc["parts"]] == list(range(1, 9))
      and {pt["process"] for pt in lc["parts"]} == {"process.node_apply", "process.node_apply_verify", "process.node_verification"})

# 2. nothing private
PRIVATE = {
    "a person (the catalog names the operator by role)": re.compile(r"\b(?:his|him|he|she|her)\b", re.I),
    "a home or machine folder": re.compile(r"/Users/|/home/|(?:~|/(?:opt|srv|var|root|mnt|data))/(?!\.ssh\b|\.syboard\b|syboard\b)[\w.-]+"),
    "a file of a repository": re.compile(r"\b[\w-]+\.(?:py|sh|js|ts|rb|go)\b"),
    "an e-mail address": re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b"),
    "a domain": re.compile(r"\b(?:[a-z0-9-]+\.)+(?:com|net|org|io|app|dev|us|cloud|ai|co|eu|uk|de)\b", re.I),
    "an address other than loopback or the documentation ranges":
        re.compile(r"\b(?!127\.0\.0\.1\b|192\.0\.2\.|198\.51\.100\.|203\.0\.113\.)\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b"),
    "an IPv6 address": re.compile(r"\b(?:[0-9a-fA-F]{1,4}:){2,7}(?::|[0-9a-fA-F]{1,4})\b"),
    "a card, commit or digest id": re.compile(r"(?<![0-9A-Za-z])[0-9A-Fa-f]{16,}(?![0-9A-Za-z])|_[0-9a-f]{12,}\b"),
    "a chat handle": re.compile(r"(?<![\w.])@[A-Za-z]+"),
    "a loopback address with its port": re.compile(r"\b(?:127\.0\.0\.1|localhost):\d{2,5}\b"),
}
if os.environ.get("SYBOARD_CATALOG_PATTERNS"):
    with open(os.environ["SYBOARD_CATALOG_PATTERNS"], encoding="utf-8") as f:
        mine = [ln.strip() for ln in f if ln.strip() and not ln.startswith("#")]
    PRIVATE.update({f"the maintainer's private pattern {i}": re.compile(rx) for i, rx in enumerate(mine, 1)})
for what, rx in PRIVATE.items():
    hits = [s[:80] for e in ENTRIES for s in strings(e) if rx.search(s)]
    check(f"no text holds {what}", not hits, " | ".join(hits[:3]))

# 3. the commands, with the network shut off
real_socket = socket.socket


def no_network(*a, **k):
    raise AssertionError("syboard catalog opened a socket")


socket.socket = no_network
try:
    rc, out, err = run("catalog", "list")
    rows = [ln for ln in out.splitlines() if re.match(r"^  [a-z]+\.", ln)]
    check("list: the date and the counts, then one line per entry under its kind",
          rc == 0 and out.startswith(f"The harness's catalog, as of {D.AS_OF}: 166 functions and 4 processes.")
          and len(rows) == len(ENTRIES) and "check: the checks of node verify (35)" in out, f"rc {rc}, {len(rows)} rows")
    starts = {len(r) - len(r[2:].split(" ", 1)[1].lstrip()) for r in rows}
    check("list: every id is followed by space, and every summary starts in the same column",
          all(re.match(r"^  \S+ {2,}\S", r) for r in rows) and len(starts) == 1, str(sorted(starts)))
    rc, out, _ = run("catalog", "list", "--kind", "check")
    rows = [ln for ln in out.splitlines() if re.match(r"^  [a-z]+\.", ln)]
    check("list --kind check: the 35 checks only", rc == 0 and len(rows) == 35 and all(r.strip().startswith("check.") for r in rows), str(len(rows)))
    rc, out, _ = run("catalog", "list", "--json")
    js = json.loads(out) if rc == 0 else {}
    check("list --json: the date, the counts and every entry in full",
          js.get("as_of") == D.AS_OF and js.get("counts", {}).get("kernel") == 45 and len(js.get("entries", [])) == len(ENTRIES)
          and js["entries"][0] == ENTRIES[0])
    rc, out, _ = run("catalog", "show", "cli.node-deploy")
    check("show cli.node-deploy: its description, usage, options, effect, permissions, what it reaches and what calls it",
          rc == 0 and "Usage:         harness node deploy <node>" in out and "--ssh-key VALUE" in out and "(required)" in out
          and "Permissions:   admin/node-deploy" in out and "Reaches:       cli.node-register" in out and "Reached by:    cli.process-run" in out
          and "Called by:     process.node_apply (d_read, d_deploy), process.node_apply_verify (d_read, d_deploy)" in out, out[:300])
    by_name = run("catalog", "show", "node", "deploy")
    by_short = run("catalog", "show", "node-deploy")
    by_case = run("catalog", "show", "Node", "Deploy")
    check("an entry is also found by its name (node deploy), its id without the kind (node-deploy) and in any case",
          by_name[0] == by_short[0] == by_case[0] == 0 and by_name[1] == out == by_short[1] == by_case[1])
    rc, out, _ = run("catalog", "show", "cli.cloudflare-host")
    check("show cli.cloudflare-host: the public name part's states call it", rc == 0 and "process.node_apply (d_read, d_deploy)" in out, out[-300:])
    rc, out, _ = run("catalog", "show", "process.node_lifecycle")
    check("show process.node_lifecycle: its parts, its 24 states and its 108 flows",
          rc == 0 and "Parts:" in out and "  8. Verification" in out and "States (24):" in out and "Flows (108):" in out
          and "e0 -> environment_starting" in out and "(with --syboard-host)" in out, out[:300])
    rc, out, _ = run("catalog", "show", "process.node_apply")
    check("show process.node_apply: the node lifecycle calls it for parts 1, 2 and 5", rc == 0 and "process.node_lifecycle (parts 1, 2, 5)" in out)
    rc, out, _ = run("catalog", "show", "check.es_health", "--json")
    js = json.loads(out) if rc == 0 else {}
    check("show --json: the entry as embedded, with what reaches it and what calls it",
          {k: v for k, v in js.items() if k not in ("reached_by", "called_by")} == FUNCS["check.es_health"]
          and "cli.node-verify" in js.get("reached_by", []) and js.get("called_by") == [])
    rc, out, err = run("catalog", "show", "nodedeploy")
    check("an unknown entry is refused (exit 1), naming the closest ids", rc == 1 and not out and "no catalog entry 'nodedeploy'" in err
          and "cli.node-deploy" in err and "did you mean node deploy" not in err, err)
    D.UNITS.append(dict(FUNCS["cli.node-show"], id="cli.node-show-copy"))
    try:
        rc, out, err = run("catalog", "show", "node", "show")
    finally:
        D.UNITS.pop()
    check("a name two entries share is refused (exit 1), naming both", rc == 1 and "cli.node-show, cli.node-show-copy" in err, err)
    D.UNITS.append(dict(FUNCS["kernel.node_show"], id="kernel.probe", name="node-deploy"))
    try:
        rc, out, err = run("catalog", "show", "node-deploy")
    finally:
        D.UNITS.pop()
    check("a name equal to another entry's id without the kind is refused too, naming both", rc == 1 and "cli.node-deploy" in err
          and "kernel.probe" in err, err)
    rc, out, err = run("catalog", "list", "--kind", "bogus")
    check("a kind that does not exist is a usage error (exit 2)", rc == 2 and "invalid choice" in err, err[-200:])
finally:
    socket.socket = real_socket

p = subprocess.Popen([sys.executable, "-m", "syboard", "catalog", "list", "--json"], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                     env=dict(os.environ, PYTHONPATH=SRC))
first = p.stdout.readline()
p.stdout.close()
err = p.stderr.read().decode()
p.wait(timeout=60)
check("a reader that stops early ends the command quietly (exit 141, nothing on standard error)",
      first.strip() == b"{" and p.returncode == 141 and not err, f"rc {p.returncode}, {err[-200:]}")

print("ALL PASS" if ok else "SOME CHECKS FAILED")
sys.exit(0 if ok else 1)
