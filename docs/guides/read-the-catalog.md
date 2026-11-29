---
version: 0.3.0
updated: 2026-11-29
---

# Read the harness's catalog

Version 0.3.0 · Updated November 29, 2026

The harness's catalog lists every function of the Syboard harness and the four processes that take a node from a bare machine to a
verified node. The harness itself comes in a later release; the catalog ships inside `syboard` now, so you can read what the harness
does, how each function is called and what each one changes. `syboard catalog` reads only the catalog: it works offline and changes
nothing. For what the harness's pieces are, see [How the harness and a node's lifecycle work](../concepts/harness-and-lifecycle.md).

## List the catalog

```bash
syboard catalog list
```

The list starts with the catalog's date and counts, then prints one line per entry under its kind:

| Kind | What it holds |
|---|---|
| `cli` | The harness's commands, such as `node deploy` and `node verify`. |
| `kernel` | The kernel's contracts. Each one is a request on NATS, on the subject `syb.<prefix>.kernel.<name>`. |
| `step` | The install steps of `node deploy` and `cloudflare host`, in their stages and order. |
| `check` | The checks of `node verify`, each with its level (present, running or working) and its modules. |
| `job` | The jobs the node's job bridge serves for the build engine. |
| `process` | The processes of a node's lifecycle. |

To list one kind, give `--kind`:

```bash
syboard catalog list --kind check
```

## Show one entry

```bash
syboard catalog show node deploy
```

You can name an entry by its id (`cli.node-deploy`), by its name (`node deploy`) or by its id without the kind (`node-deploy`), in any
case. When nothing matches, `syboard` names the closest ids and exits with 1; when a name fits more than one entry, it names them all.

A command's entry shows:

| Field | What it says |
|---|---|
| Usage and Options | How the command is called, with each option's help, and whether it is required or has a default. A default in angle brackets, such as `<the root node's own domain>`, is a value of each deployment. |
| Effect | What the command reads or changes. Most commands only show a plan until `--apply` is given. |
| Preconditions | What must hold before it runs, such as an SSH key or the operator's decision card. |
| Records | The records it writes. |
| Permissions | The governance permissions it needs. Every administrative command passes the node's governance check first. |
| Exit codes | What each exit code means. |
| Reaches | The functions its code can reach. A command that reads a table of steps or checks reaches every entry of that table. |
| Reached by | The functions whose code can reach it. |
| Called by | The process states that call it, and the processes whose parts run it. |

A check's entry shows its level and the modules it covers, and a kernel contract's entry shows its request and reply. Each field
appears only when the entry has something in it.

## Read a process

```bash
syboard catalog show process.node_lifecycle
```

A process entry shows its trigger, outcomes, actors and rule, then its parts (for the node's lifecycle), its states and its flows:

- Each part names the part process that runs it, the command it runs with the option that makes it run, its steps (a step marked
  `with --syboard-host` runs only for a node that serves Syboard) and the modules it verifies.
- Each state shows its type and, in brackets, the functions it calls. A service task calls those functions, a user task waits for the
  operator's decision card, a receive task waits for a part's process to end, and a gateway chooses the next state.
- Each flow names the outcome it follows (`on`) and its condition (`when`). A condition in parentheses is one the process keeps in
  words, such as when a rerun is offered.

## Use the catalog in scripts

Both commands print JSON with `--json`:

```bash
syboard catalog list --json
syboard catalog show cli.node-verify --json
```

`list --json` prints the date, the counts and every entry in full. `show --json` prints the entry as it is embedded, with
`reached_by` and `called_by` lists added. The full catalog, with every entry's description, is also in the
[Harness catalog](../reference/catalog.md) reference.
