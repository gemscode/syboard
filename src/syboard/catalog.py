# Copyright 2026 The Syboard Authors
# SPDX-License-Identifier: Apache-2.0
"""syboard catalog: the harness's catalog, read only. It lists and shows the functions and processes embedded in catalog_data; it
reaches no machine and no network.

A function's depends_on lists the functions its code can reach: a command that reads a table of steps or checks reaches every entry of
that table. The reverse is shown as "Reached by", and the process states that call a function as "Called by"."""
import difflib

from . import catalog_data

KINDS = {
    "cli": "the harness's commands",
    "kernel": "the kernel's contracts, each a request on NATS",
    "step": "the install steps of node deploy and cloudflare host",
    "check": "the checks of node verify",
    "job": "the jobs the node's job bridge serves",
    "process": "the processes of a node's lifecycle",
}


class CatalogError(Exception):
    pass


def entries():
    """Every function, then every process."""
    return list(catalog_data.UNITS) + list(catalog_data.PROCESSES)


def counts():
    out = {k: 0 for k in KINDS}
    for e in entries():
        out[e["kind"]] += 1
    return out


def short_id(e):
    return e["id"].split(".", 1)[1]


def find(query):
    """The entry a query names: its id (cli.node-deploy), its name (node deploy) or its id without the kind (node-deploy), compared
    without regard to case. Refused when no entry matches, naming the closest ids, or when several match, naming them all."""
    q = " ".join(query.split())
    every = entries()
    for e in every:
        if e["id"] == q:
            return e
    k = q.casefold()
    hits = [e for e in every if k in (e["id"].casefold(), e["name"].casefold(), short_id(e).casefold())]
    if len(hits) == 1:
        return hits[0]
    if hits:
        raise CatalogError(f"{q!r} names {len(hits)} entries: " + ", ".join(e["id"] for e in hits) + "; give the id")
    keys = {}
    for e in every:
        for key in (e["id"], e["name"], short_id(e)):
            keys.setdefault(key.casefold(), e["id"])
    close = []
    for match in difflib.get_close_matches(k, list(keys), n=10, cutoff=0.6):
        if keys[match] not in close:
            close.append(keys[match])
    hint = f"; did you mean {', '.join(close[:3])}?" if close else "; syboard catalog list shows every id"
    raise CatalogError(f"no catalog entry {q!r}{hint}")


def reached_by(eid):
    """The functions whose code can reach an entry."""
    return [u["id"] for u in catalog_data.UNITS if eid in u["depends_on"]]


def called_by(eid):
    """The process states that call an entry, and the processes whose parts run it."""
    out = []
    for p in catalog_data.PROCESSES:
        states = [s["id"] for s in p["states"] if eid in s["functions"]]
        if states:
            out.append(f"{p['id']} ({', '.join(states)})")
        parts = [str(pt["part"]) for pt in p["parts"] if pt["process"] == eid]
        if parts:
            out.append(f"{p['id']} (part{'s' if len(parts) > 1 else ''} {', '.join(parts)})")
    return out


def listing(kind=None):
    """The JSON of syboard catalog list: the date, the counts and the entries (of one kind when kind is given)."""
    return {"as_of": catalog_data.AS_OF, "counts": counts(), "entries": [e for e in entries() if kind in (None, e["kind"])]}


def list_lines(kind=None):
    n = counts()
    fns = sum(v for k, v in n.items() if k != "process")
    width = max(len(e["id"]) for e in entries()) + 2
    lines = [f"The harness's catalog, as of {catalog_data.AS_OF}: {fns} functions and {n['process']} processes."]
    for k, what in KINDS.items():
        if kind not in (None, k):
            continue
        lines += ["", f"{k}: {what} ({n[k]})"]
        lines += [f"  {e['id']:<{width}}{e['summary']}" for e in entries() if e["kind"] == k]
    lines += ["", "syboard catalog show ID prints one entry in full."]
    return lines


def _field(label, value):
    return [f"{label + ':':<15}{value}"] if value not in (None, "", []) else []


def _unit_lines(e):
    i = e["interface"]
    lines = [f"{e['id']} ({e['kind']}: {KINDS[e['kind']].split(', ')[0]})", "", e["description"], ""]
    if "usage" in i:
        lines += _field("Usage", i["usage"])
    if i.get("options"):
        lines.append("Options:")
        w = max(len(o["name"]) + (6 if o.get("value") else 0) for o in i["options"])
        for o in i["options"]:
            name = o["name"] + (" VALUE" if o.get("value") else "")
            notes = [x for x in ("required" if o.get("required") else "",
                                 f"default {o['default']}" if o.get("default") not in (None, "") else "") if x]
            lines.append(f"  {name:<{w}}  {o.get('help') or ''}" + (f" ({'; '.join(notes)})" if notes else ""))
    for label, key in (("Subject", "subject"), ("Request", "request"), ("Returns", "returns"), ("Command", "command")):
        lines += _field(label, i.get(key))
    if "stage" in i:
        lines += _field("Stage", f"{i['stage']}, step {i['step']} (position {i['position']})")
    if "levels" in i:
        lines += _field("Levels", ", ".join(i["levels"]) or "none (outside the three levels)")
        lines += _field("Modules", ", ".join(i["modules"]) or "none")
    lines += _field("Effect", e.get("effect"))
    lines += _field("Preconditions", e.get("preconditions"))
    lines += _field("Records", e.get("records"))
    lines += _field("Permissions", ", ".join(e.get("permissions") or []))
    lines += _field("Exit codes", e.get("exit_codes"))
    lines += _field("Reaches", ", ".join(e.get("depends_on") or []))
    lines += _field("Reached by", ", ".join(reached_by(e["id"])))
    lines += _field("Called by", ", ".join(called_by(e["id"])))
    return lines


def _part_lines(pt):
    steps = [s + (f" ({pt['conditional'][s]})" if s in pt.get("conditional", {}) else "") for s in pt["steps"]]
    runs = f"     {pt['process']} runs {pt['command']}" + (f" {pt['option']}" if pt.get("option") else "")
    out = [f"  {pt['part']}. {pt['title']}", runs + ";" if steps or pt.get("reads") or pt["modules"] or pt.get("note") else runs]
    details = []
    if pt.get("reads"):
        details.append(f"reads {pt['reads']}")
    if steps:
        details.append(f"steps {', '.join(steps)}")
    if pt["modules"]:
        details.append(f"verifies {', '.join(pt['modules'])}")
    if pt.get("note"):
        details.append(pt["note"])
    out += [f"     {d}" for d in details]
    return out


def _process_lines(p):
    lines = [f"{p['id']} (process)", "", p["title"], "", p["purpose"], ""]
    lines += _field("Trigger", p["trigger"])
    lines += _field("Outcomes", ", ".join(p["outcomes"]))
    lines += _field("Actors", "; ".join(p["actors"]))
    lines += _field("Rule", p.get("rule"))
    lines += _field("Covers", "; ".join(p["covers"]))
    lines += _field("Not covered", "; ".join(p["not_covered"]))
    if p["parts"]:
        lines += ["", "Parts:"]
        for pt in p["parts"]:
            lines += _part_lines(pt)
    w = max(len(s["id"]) for s in p["states"])
    t = max(len(s["type"]) for s in p["states"])
    lines += ["", f"States ({len(p['states'])}):"]
    for s in p["states"]:
        lines.append(f"  {s['id']:<{w}}  {s['type']:<{t}}  {s['name']}" + (f" [{', '.join(s['functions'])}]" if s["functions"] else "")
                     + (f" ({s['actor']})" if s.get("actor") not in (None, "runner") else ""))
    lines += ["", f"Flows ({len(p['flows'])}):"]
    for f in p["flows"]:
        lines.append(f"  {f['from']} -> {f['to']}" + (f"  on {f['on']}" if f["on"] else "") + (f"  when {f['when']}" if f.get("when") else "")
                     + (f"  ({f['note']})" if f.get("note") else ""))
    callers = called_by(p["id"])
    if callers:
        lines += [""] + _field("Called by", ", ".join(callers))
    return lines


def show_lines(e):
    return _process_lines(e) if e["kind"] == "process" else _unit_lines(e)


def show_json(e):
    return dict(e, reached_by=reached_by(e["id"]), called_by=called_by(e["id"]))
