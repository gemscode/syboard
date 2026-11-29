---
version: 0.3.0
updated: 2026-11-29
---

# How the harness and a node's lifecycle work

Version 0.3.0 · Updated November 29, 2026

Syboard is a governed agent harness that runs on NATS and Elasticsearch. This page explains the pieces the
[harness catalog](../reference/catalog.md) names and how a node's lifecycle runs. To read the catalog itself, see
[Read the harness's catalog](../guides/read-the-catalog.md).

## The root node and its nodes

The operator runs the harness from the root node: the operator's own machine, which holds the Syboard root certificate and the
harness's commands. Each node is a Linux machine the root node reaches over SSH. The root node gives every node a certificate that its
node certificate authority signs (`node certify`), each node checks its own certificate (`node trust`), and the root node can revoke a
node's certificate at once (`node revoke`).

## The harness's functions

The catalog sorts the harness's functions into five kinds:

- **Commands** (`cli`) are what the operator runs on the root node, such as `node deploy`, `node verify` or `process run`.
- **Kernel contracts** (`kernel`) are the requests each node's kernel answers on NATS, on the subject `syb.<prefix>.kernel.<name>`,
  where the prefix is the node's own.
- **Install steps** (`step`) are the stages of `node deploy` and `cloudflare host`. Each step runs its check first and changes nothing
  when the check passes, so a second run does nothing and a stopped run resumes at the step that stopped.
- **Checks** (`check`) are what `node verify` judges. Each check belongs to one level: present (the module's containers and files are
  in place), running (its containers are up, healthy and stable) or working (a real read passes).
- **Jobs** (`job`) are the work the node's job bridge does for the build engine.

A function's entry lists the functions its code can reach. A command that reads a table of steps or checks reaches every entry of that
table, even the ones it does not run.

## Governance and decision cards

Every administrative command and every kernel contract that writes passes the node's governance check first: may this principal do this
operation on this object? The check is strict, so an answer it cannot give is a refusal, and every call leaves an audit record. The
permissions a function needs, such as `admin/node-deploy`, are in its catalog entry.

A command that changes something shows its plan and changes nothing until it is given `--apply` with the urn of the operator's ruled
decision card; a few, such as `node register`, take the operator's words instead. A card asks the operator one question, and the
option the operator picks lets the change run or stops it.

## A node's lifecycle

A node goes from a bare machine, or from its last release to a new one, through one macro process, `process.node_lifecycle`. It runs
eight parts in order: the prerequisites and the environment, the release, the stores, the apps, the public name, the harness, the
sign-in and the verification. The public name, the harness and the sign-in run only when the run is started with `--name`, `--harness`
or `--signin`; otherwise their parts are skipped.

Each part is one run of a part process:

- `process.node_apply` reads the part's plan, asks the operator to apply the steps that are due, applies them and records the part.
- `process.node_apply_verify` does the same, then verifies the modules the part installs.
- `process.node_verification` verifies every module of the node and posts the node's card, one row per module.

A runner on the root node drives every process as a state machine. Its service tasks call the harness's functions, its user tasks wait
for the operator's decision card, its receive tasks wait for a part's process to end, and its gateways choose the next state. Every
change on the node goes through `node deploy` or `cloudflare host` under the operator's card.

## Failures, holds and resuming

A step that fails or stops runs again by itself. The third identical result, or the sixth result in a row that is not a success, sends
the run to the breaker: it reports one issue and holds the run on the operator's card. A refusal holds at once, with no issue. A part
never ends on a failure: it waits for the operator, who can retry the step where it stopped, run an earlier part again when that part
fixes the failed module, or abandon the run.

A node has one open run at a time. Starting the lifecycle again for the same node resumes the open run where it stopped, so a stopped
runner never starts over.
