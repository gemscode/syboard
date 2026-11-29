---
version: 0.3.0
updated: 2026-11-29
---

# Harness catalog

Version 0.3.0 · Updated November 29, 2026 · Generated from `src/syboard/catalog_data.py` by `scripts/gen_docs_reference.py`.

The catalog lists every function of the Syboard harness and the four processes of a node's lifecycle, as of 2026-11-29: 166 functions and 4 processes. The harness itself comes in a later release; the catalog ships inside `syboard` now, so you can read what it does. `syboard catalog list` lists the entries, and `syboard catalog show ID` prints one in full with the functions it reaches, the functions that reach it and the process states that call it. See [Read the harness's catalog](../guides/read-the-catalog.md) and [How the harness and a node's lifecycle work](../concepts/harness-and-lifecycle.md).

| Kind | What it holds | Entries |
|---|---|---|
| `cli` | The harness's commands | 44 |
| `kernel` | The kernel's contracts, each a request on NATS | 45 |
| `step` | The install steps of node deploy and cloudflare host | 34 |
| `check` | The checks of node verify | 35 |
| `job` | The jobs the node's job bridge serves | 8 |
| `process` | The processes of a node's lifecycle | 4 |

## The harness's commands

Each command shows its usage and options, then its effect, preconditions, records, exit codes and the governance permissions it needs.

### agent define

Checks the agents' definitions, adds their principals to the node's governance on the operator's card, and writes each agent's first settings record.

```text
harness agent define <agent>...
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--card VALUE` | the urn of the operator's ruled card | yes |  |

- **Effect**: writes the principals and the settings records
- **Preconditions**: the operator's card names the agents
- **Records**: agent settings records
- **Exit codes**: 0 done (plan shown, or every step applied and checked); 1 refused (governance, a missing option or card), a step failed or its check did not pass; 2 an unknown command
- **Permissions**: `admin/agent-deploy`

### agent deploy

Defines the agents, rebuilds the node's agent host, checks that it holds each agent, runs the probe and keeps one deployment record per agent.

```text
harness agent deploy <agent>...
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--card VALUE` | the urn of the operator's ruled card | yes |  |
| `--probe VALUE` | a command to run after the rebuild |  |  |

- **Effect**: rebuilds the node's agent host
- **Preconditions**: the operator's card names the agents
- **Records**: one deployment record per agent
- **Exit codes**: 0 done (plan shown, or every step applied and checked); 1 refused (governance, a missing option or card), a step failed or its check did not pass; 2 an unknown command
- **Permissions**: `admin/agent-deploy`, `admin/node-rebuild`

### authentik blueprint

A rolled-back dry run of an Authentik blueprint (with no file, the harness's own blueprint): every change an apply would make.

```text
harness authentik blueprint [<file>]
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--sync` | bring the file in line with what Authentik runs |  |  |
| `--card VALUE` | the urn of the operator's ruled card (or relayed chat words) for this change; required with --apply |  |  |
| `--apply` | make the change; without it the command only shows the plan |  |  |

- **Effect**: the dry run reads only; --sync --apply edits the file
- **Preconditions**: the root node's Authentik answers; the operator's card for --sync --apply
- **Records**: authentik-blueprint:&lt;file&gt; (written by --sync --apply only)
- **Exit codes**: 0 done (plan shown, or every step applied and checked); 1 refused (governance, a missing option or card), a step failed or its check did not pass; 2 an unknown command
- **Permissions**: `admin/authentik-blueprint`

### authentik redirect

Adds one strict sign-in address to an Authentik provider.

```text
harness authentik redirect <https://<host>/auth/callback>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--app VALUE` | the provider's application |  | &lt;the root node's sign-in application&gt; |
| `--card VALUE` | the urn of the operator's ruled card (or relayed chat words) for this change; required with --apply |  |  |
| `--apply` | make the change; without it the command only shows the plan |  |  |

- **Effect**: the plan reads only; --apply adds the address
- **Preconditions**: the root node's Authentik answers; the operator's card for --apply
- **Records**: authentik-redirect:&lt;app&gt;
- **Exit codes**: 0 done (plan shown, or every step applied and checked); 1 refused (governance, a missing option or card), a step failed or its check did not pass; 2 an unknown command
- **Permissions**: `admin/authentik-redirect`

### authentik signup

Takes the password sign-up off the root node's Authentik.

```text
harness authentik signup
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--card VALUE` | the urn of the operator's ruled card (or relayed chat words) for this change; required with --apply |  |  |
| `--apply` | make the change; without it the command only shows the plan |  |  |

- **Effect**: the plan reads only; --apply deletes the sign-up flow
- **Preconditions**: the root node's Authentik answers; the operator's card for --apply
- **Records**: authentik-signup:&lt;application&gt;
- **Exit codes**: 0 done (plan shown, or every step applied and checked); 1 refused (governance, a missing option or card), a step failed or its check did not pass; 2 an unknown command
- **Permissions**: `admin/authentik-signup`

### catalog check

Checks the catalog against the code it is derived from: every function's record, the catalog list, its export, the command reference and the node lifecycle's four processes, with the branch guard's verdict, and the perimeter grammar (the outside modules and members the harness's code may use) against the code; with --worktree the grammar alone, on the working tree as the next commit would hold it.

```text
harness catalog check
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--worktree` | check only the grammar, on the working tree as the next commit would hold it (before a commit: the records follow the commit and its sync) |  |  |
| `--json` | print the result, or the refusal, as JSON |  |  |

- **Effect**: read only: git at HEAD, the catalog's records, the command reference record and the workflow store; --worktree writes git objects only (a commit of the working tree made with a temporary index, on no branch) and reads nothing else
- **Preconditions**: the root node's Elasticsearch and workflow store answer
- **Records**: none
- **Exit codes**: 0 every copy is in line and the grammar is current; 1 a copy differs (its rows are printed; a diverged catalog list is the branch guard's refusal), a use is outside the grammar or an entry of it is unused (its lines are printed), or the check was refused (the reason is on stderr); 2 an unknown command

### catalog show

Shows the catalog's records: with no key every key, with a key its revision in force (Live, else its newest), or one revision.

```text
harness catalog show [<key>]
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--rev VALUE` | one revision of the key |  |  |
| `--json` | print the result, or the refusal, as JSON |  |  |

- **Effect**: read only
- **Preconditions**: the root node's Elasticsearch answers
- **Records**: none
- **Exit codes**: 0 shown; 1 no such key or revision, or refused (the reason is on stderr); 2 an unknown command

### catalog sync

Brings the catalog in line with the code at HEAD: the function records, the catalog list and its export, the command reference and the node lifecycle's four processes.

```text
harness catalog sync
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--card VALUE` | the urn of the operator's ruled card (or relayed chat words) for this change; required with --apply |  |  |
| `--apply` | make the change; without it the command only shows the plan |  |  |
| `--replaces VALUE` | the synced commit that an amend, a squash or a rebase replaced with changed code; accepted only when it is the commit the branch guard refuses; with --apply, the operator's card |  |  |
| `--live` | makes the four process records Live: each newest revision that is a Draft is put again as Live with its text unchanged and gets a stored Draft version that names it (the workflow store's versions stay Drafts); refused before any write unless every copy of the four is in line |  |  |
| `--json` | print the result, or the refusal, as JSON |  |  |

- **Effect**: the plan writes nothing and shows the grammar's lines; --apply writes the function records, the catalog list, the four process records, the command reference, the export file and a Draft version of each process in the workflow store, then checks again; --live also puts each process's Draft again as a Live revision and stores a Draft version that names it in the workflow store, whose versions stay Drafts (publishing them is the operator's)
- **Preconditions**: the code committed; the kernel answers (the governance check runs for the plan too); the root node's Elasticsearch and workflow store answer; the operator's card or relayed words for --apply; the branch guard: every key the catalog holds was last written by a sync at HEAD, at an ancestor of HEAD, or at a commit whose code is that of one of them, unless --replaces names that commit; with --apply, the grammar current at HEAD
- **Records**: the catalog list, one record per function and per process, the command reference, a Draft version of each process in the workflow store, and catalog-sync:&lt;commit&gt;
- **Exit codes**: 0 the plan shown, or every write made and every copy in line after it; 1 refused (governance, --apply without --card, --live while a process is out of line, --apply on a commit whose grammar is not current, the branch guard, a store that did not answer), a sync that stopped partway (its writes are printed and recorded), a copy that still differs after --apply, or a service record not written; 2 an unknown command
- **Permissions**: `admin/service-deploy`

### cloudflare host

Puts a name on the node's own Cloudflare tunnel: the tunnel, its route, one DNS record and the connector on the node; every existing record is checked unchanged.

```text
harness cloudflare host <name>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--node VALUE` | the node | yes |  |
| `--host VALUE` | the node's public address | yes |  |
| `--ssh-key VALUE` | the key's file name in ~/.ssh | yes |  |
| `--unchanged VALUE` | hosts that must stay unchanged |  | &lt;the root node's own domain&gt; |
| `--card VALUE` | the urn of the operator's ruled card (or relayed chat words) for this change; required with --apply |  |  |
| `--apply` | make the change; without it the command only shows the plan |  |  |
| `--run VALUE` | the lifecycle run that owns the node's apply lock (it takes its own lock over after a crash) |  |  |
| `--json` | a refusal or a failure as JSON with its kind |  |  |

- **Effect**: the plan reads only; --apply changes Cloudflare and the node
- **Preconditions**: CLOUDFLARE_API_KEY; ~/.ssh/&lt;key&gt;; the operator's card for --apply
- **Records**: one record per step and a summary
- **Exit codes**: 0 done (plan shown, or every step applied and checked); 1 refused (governance, a missing option or card), a step failed or its check did not pass; 2 an unknown command
- **Permissions**: `admin/node-publish`

### cloudflare read

Cloudflare as the token sees it: the token's status, zones, a zone's DNS records, tunnels and widgets.

```text
harness cloudflare read
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--what VALUE` | verify, zones, dns, tunnels or widgets |  | verify |
| `--zone VALUE` | a zone's domain |  |  |
| `--name VALUE` | a host name |  |  |
| `--json` | a refusal or a failure as JSON with its kind (the result is always JSON) |  |  |

- **Effect**: read only (GET)
- **Preconditions**: CLOUDFLARE_API_KEY is set
- **Records**: none
- **Exit codes**: 0 done; 1 refused (governance, a missing key or option) or the target did not answer; 2 an unknown command
- **Permissions**: `admin/node-publish`

### issue report

Reports a failure of the node's lifecycle as one issue per failure signature in the issue register, and counts a repeat on the open issue (the lifecycle runner's d_report).

```text
harness issue report
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--node VALUE` | the node | yes |  |
| `--run VALUE` | the lifecycle run | yes |  |
| `--visit VALUE` | the step's visit |  | 0 |
| `--step VALUE` | the step that failed | yes |  |
| `--failure VALUE` | the failure's text (its first line is its signature) | yes |  |
| `--evidence VALUE` | what shows it |  |  |
| `--severity VALUE` | Critical, High, Medium or Low: a new issue's (Medium without it); on a repeat it replaces the open issue's severity, kept without it |  |  |
| `--json` | a refusal as JSON with its kind |  |  |

- **Effect**: writes one issue, or counts a repeat on the open issue with the same signature; once per run, node and visit
- **Preconditions**: the issue register's Elasticsearch answers
- **Records**: the issue, in the issue register
- **Exit codes**: 0 done (plan shown, or every step applied and checked); 1 refused (governance, a missing option or card), a step failed or its check did not pass; 2 an unknown command
- **Permissions**: `admin/node-deploy`

### node approve

Approves an account request through the sign-in service's own code, on the operator's words.

```text
harness node approve <node> <email>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--host VALUE` | the node's public address | yes |  |
| `--ssh-key VALUE` | the key's file name in ~/.ssh | yes |  |
| `--said VALUE` | the operator's words for this decision | yes |  |
| `--role VALUE` | viewer or admin |  | viewer |
| `--work VALUE` | the work roles, comma-separated |  |  |
| `--default VALUE` | the default work role |  |  |

- **Effect**: decides the request on the node
- **Preconditions**: ~/.ssh/&lt;key&gt;; the operator's words
- **Records**: node-account:&lt;node&gt;:approve
- **Exit codes**: 0 done (plan shown, or every step applied and checked); 1 refused (governance, a missing option or card), a step failed or its check did not pass; 2 an unknown command
- **Permissions**: `admin/node-deploy`

### node apps-check

Checks the node's apps stack: its images, services, health and isolation, and one test value sent through it and deleted, with nothing left behind.

```text
harness node apps-check <node>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--host VALUE` | the node's public address | yes |  |
| `--ssh-key VALUE` | the key's file name in ~/.ssh | yes |  |

- **Effect**: writes one test value in the apps daemon and deletes it
- **Preconditions**: ~/.ssh/&lt;key&gt;
- **Records**: none
- **Exit codes**: 0 every check passes; 1 a check failed or refused; 2 an unknown command
- **Permissions**: `admin/node-deploy`

### node apps-rollback

Lists the apps stack's kept versions; with --to, plans a rollback to a kept version, and with --apply makes it.

```text
harness node apps-rollback <node>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--host VALUE` | the node's public address | yes |  |
| `--ssh-key VALUE` | the key's file name in ~/.ssh | yes |  |
| `--to VALUE` | a kept version (12 hex characters) |  |  |
| `--card VALUE` | the urn of the operator's ruled card (or relayed chat words) for this change; required with --apply |  |  |
| `--apply` | make the change; without it the command only shows the plan |  |  |

- **Effect**: read only without --apply; --apply re-tags the images and restarts the stack
- **Preconditions**: ~/.ssh/&lt;key&gt;; the version is kept and not running; the operator's card for --apply
- **Records**: node-apps-rollback:&lt;node&gt;
- **Exit codes**: 0 done (plan shown, or every step applied and checked); 1 refused (governance, a missing option or card), a step failed or its check did not pass; 2 an unknown command
- **Permissions**: `admin/node-deploy`

### node certify

Gives the node its certificate from the root node's node CA: the node makes its key in its own trust vault and sends only its certificate request, the root node signs it, and the node checks the certificate before it keeps it, with the trust gate program in its bin folder, which nothing calls yet.

```text
harness node certify <node>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--host VALUE` | the node's public address | yes |  |
| `--ssh-key VALUE` | the key's file name in ~/.ssh | yes |  |
| `--renew` | renew a valid certificate from 31 days before it ends, or an expired one |  |  |
| `--card VALUE` | the urn of the operator's ruled card (or relayed chat words) for this change; required with --apply |  |  |
| `--apply` | make the change; without it the command only shows the plan |  |  |

- **Effect**: the plan runs the node's own check and reads only; --apply takes the node's apply lock and refuses a node with a valid certificate (without --renew) or another pinned root before any key is made; then the node makes its key in memory and keeps it in its trust vault (its own age key, made there; no container mounts it), the root node signs the request for one year, and the node checks the chain, its name, the key and the revocation list before it keeps the files (mode 644; the root pinned at the first certification) and the trust gate program (mode 755; nothing calls it yet); its own check must then say SIGNED, and the root node keeps a copy of the certificate; nothing restarts
- **Preconditions**: ~/.ssh/&lt;key&gt;; the machine's node.env names the node; sops and age-keygen on the node (node vault-init); OpenSSL 3 on the node; the root node's root and node CA key (pki init); the operator's card for --apply
- **Records**: node-certify:&lt;node&gt; (the certificate, its details and the node's check before and after, never a key)
- **Exit codes**: 0 done (plan shown, or every step applied and checked); 1 refused (governance, a missing option or card), a step failed or its check did not pass; 2 an unknown command
- **Permissions**: `admin/node-trust`

### node cloud

The node's machine as its cloud provider sees it: status, firewalls, actions and graphs.

```text
harness node cloud <node>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--host VALUE` | the node's public address |  |  |
| `--what VALUE` | all, server, actions or metrics |  | all |
| `--start VALUE` | the window's start (UTC) |  |  |
| `--end VALUE` | the window's end (UTC) |  |  |
| `--step VALUE` | the graph step in seconds |  | 60 |
| `--key VALUE` | the provider token's name in the harness's environment file on the root node |  | HETZNER_API_KEY |

- **Effect**: read only (GET)
- **Preconditions**: the provider token is set in the harness's environment file on the root node
- **Records**: none
- **Exit codes**: 0 done; 1 refused (governance, a missing key or option) or the target did not answer; 2 an unknown command
- **Permissions**: `admin/node-deploy`

### node deploy

Deploys a node: stage 1 (base, Docker, release, stores and the apps), stage 3 with --harness, stage 2 with --signin; shows the plan, and with --apply runs the steps still to do.

```text
harness node deploy <node>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--host VALUE` | the node's public address | yes |  |
| `--ssh-key VALUE` | the key's file name in ~/.ssh | yes |  |
| `--card VALUE` | the urn of the operator's ruled card (or relayed chat words) for this change; required with --apply |  |  |
| `--apply` | make the change; without it the command only shows the plan |  |  |
| `--harness` | stage 3: the harness services |  |  |
| `--prefix VALUE` | the node's prefix (with --harness) |  |  |
| `--said VALUE` | the operator's words (with --harness) |  |  |
| `--seed-scope VALUE` | the seed scope (with --harness) |  | &lt;the deployment's seed scope&gt; |
| `--signin` | stage 2: the node's own sign-in |  |  |
| `--signin-host VALUE` | the sign-in's public host (with --signin) |  |  |
| `--admin-email VALUE` | the operator's Google address (with --signin) |  |  |
| `--syboard-host VALUE` | with --signin: Syboard's own host, the node's Syboard page behind the sign-in for the operator alone |  |  |
| `--unchanged VALUE` | hosts that must stay unchanged (with --signin) |  | &lt;the root node's own domain&gt; |
| `--refresh-keys` | send the node's keys again |  |  |
| `--phase VALUE` | one part of the node's lifecycle: prerequisites (part 1's reads, read only), environment, release, stores, apps, harness or signin |  |  |
| `--commits VALUE` | a JSON file of the release's commits to build (the release the operator's card showed), never the trees' HEAD |  |  |
| `--run VALUE` | the lifecycle run that owns the node's apply lock (it takes its own lock over after a crash) |  |  |
| `--unlock` | free the node's apply lock when no apply holds it any more (with --card) |  |  |
| `--json` | print the result, and any refusal or failure with its kind, as JSON |  |  |

- **Effect**: the plan and --phase prerequisites read only; --apply takes the node's apply lock, runs each due step of the phase (or of every phase), then its check, and frees the lock
- **Preconditions**: ~/.ssh/&lt;key&gt;; the operator's card for --apply and --unlock; with --harness, the node's prefix and the operator's words; a machine whose node.env names another node is refused; the node's kernel starts (the harness phase's kernel-up) only with its Anthropic key in its vault, asked on a terminal just before the start, then the optional Fireworks key; without a terminal the start is refused until the Anthropic key is in the vault (enter it with harness provider key &lt;node&gt; anthropic, then deploy again)
- **Records**: node-deploy:&lt;node&gt;:&lt;step&gt;, one per step; node-deploy:&lt;node&gt;:unlock
- **Exit codes**: 0 done (plan shown, or every step applied and checked); 1 refused (governance, a missing option or card), a step failed or its check did not pass; 2 an unknown command; with --json a refusal or a failure prints {error, kind: refused, unreachable, failed or usage}; --phase prerequisites exits 1 when a prerequisite is missing
- **Permissions**: `admin/node-deploy`

### node edge-log

The published host's sign-in log, nginx access log or server block lines, with values masked.

```text
harness node edge-log <node>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--host VALUE` | the published host | yes |  |
| `--what VALUE` | signin, nginx or block |  | signin |
| `--grep VALUE` | a pattern to keep |  |  |
| `--lines VALUE` | the most lines shown |  | 80 |

- **Effect**: read only
- **Preconditions**: the host is published
- **Records**: none
- **Exit codes**: 0 done; 1 refused (governance, a missing key or option) or the target did not answer; 2 an unknown command
- **Permissions**: `admin/node-publish`

### node journal

The machine's own log over a window: its boot time, its boots and the lines.

```text
harness node journal <node>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--host VALUE` | the node's public address | yes |  |
| `--ssh-key VALUE` | the key's file name in ~/.ssh | yes |  |
| `--since VALUE` | the window's start (UTC) | yes |  |
| `--until VALUE` | the window's end (UTC) | yes |  |
| `--grep VALUE` | a pattern to keep |  |  |
| `--lines VALUE` | the most lines shown |  | 200 |

- **Effect**: read only
- **Preconditions**: ~/.ssh/&lt;key&gt;
- **Records**: none
- **Exit codes**: 0 done; 1 refused (governance, a missing key or option) or the target did not answer; 2 an unknown command
- **Permissions**: `admin/node-deploy`

### node logs

One container's newest log lines, with values that look like secrets masked.

```text
harness node logs <node> <container>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--host VALUE` | the node's public address | yes |  |
| `--ssh-key VALUE` | the key's file name in ~/.ssh | yes |  |
| `--grep VALUE` | a pattern to keep |  |  |
| `--lines VALUE` | the most lines shown |  | 200 |

- **Effect**: read only
- **Preconditions**: ~/.ssh/&lt;key&gt;
- **Records**: none
- **Exit codes**: 0 done; 1 refused (governance, a missing key or option) or the target did not answer; 2 an unknown command
- **Permissions**: `admin/node-deploy`

### node publish

Publishes a registered node's view at https://&lt;host&gt;/ behind the root node's sign-in.

```text
harness node publish <node>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--host VALUE` | the public host name | yes |  |
| `--auth-port VALUE` | the sign-in service's port | yes |  |
| `--keys VALUE` | the prefix of the Turnstile key names (or give --site-key and --secret-key) |  |  |
| `--site-key VALUE` | the Turnstile site key's name |  |  |
| `--secret-key VALUE` | the Turnstile secret key's name |  |  |
| `--untouched VALUE` | hosts that must stay unchanged, comma-separated |  |  |
| `--card VALUE` | the urn of the operator's ruled card (or relayed chat words) for this change; required with --apply |  |  |
| `--apply` | make the change; without it the command only shows the plan |  |  |

- **Effect**: the plan; with --apply the edge change, its checks
- **Preconditions**: the node is registered and its view answers
- **Records**: node-publish:&lt;node&gt;:&lt;host&gt;
- **Exit codes**: 0 done (plan shown, or every step applied and checked); 1 refused (governance, a missing option or card), a step failed or its check did not pass; 2 an unknown command
- **Permissions**: `admin/node-publish`

### node refuse

Refuses an account request through the sign-in service's own code, on the operator's words.

```text
harness node refuse <node> <email>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--host VALUE` | the node's public address | yes |  |
| `--ssh-key VALUE` | the key's file name in ~/.ssh | yes |  |
| `--said VALUE` | the operator's words for this decision | yes |  |

- **Effect**: decides the request on the node
- **Preconditions**: ~/.ssh/&lt;key&gt;; the operator's words
- **Records**: node-account:&lt;node&gt;:refuse
- **Exit codes**: 0 done (plan shown, or every step applied and checked); 1 refused (governance, a missing option or card), a step failed or its check did not pass; 2 an unknown command
- **Permissions**: `admin/node-deploy`

### node register

Gives the node its unique id and prefix in the node registry.

```text
harness node register <node>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--prefix VALUE` | the node's NATS and index prefix | yes |  |
| `--said VALUE` | the operator's words for this registration | yes |  |

- **Effect**: writes the node's registration
- **Preconditions**: the kernel answers; the operator's words name the node
- **Records**: the node registry (the kernel's node_register)
- **Exit codes**: 0 done (plan shown, or every step applied and checked); 1 refused (governance, a missing option or card), a step failed or its check did not pass; 2 an unknown command
- **Permissions**: `admin/node-register`

### node revoke

Puts the node's certificate on a new revocation list signed by the node CA, so the root refuses the node at once; with --host and --ssh-key the list goes to that node's trust folder too.

```text
harness node revoke <node>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--host VALUE` | the node's public address, to send it the list |  |  |
| `--ssh-key VALUE` | the key's file name in ~/.ssh, with --host |  |  |
| `--card VALUE` | the urn of the operator's ruled card (or relayed chat words) for this change; required with --apply |  |  |
| `--apply` | make the change; without it the command only shows the plan |  |  |

- **Effect**: the plan reads only; --apply writes the root node's new revocation list (issued later than the one before) and, with --host and --ssh-key, sends it to the node, which keeps it only when its node CA signed it and it is newer; other nodes get it with their next certification
- **Preconditions**: the root node's root and its copy of the node's certificate (node certify); the operator's card for --apply
- **Records**: node-revoke:&lt;node&gt; (the serial, the list's serials and issue time, whether the node kept it)
- **Exit codes**: 0 done (plan shown, or every step applied and checked); 1 refused (governance, a missing option or card), a step failed or its check did not pass; 2 an unknown command
- **Permissions**: `admin/node-trust`

### node show

The registered nodes.

```text
harness node show [<node>]
```

- **Effect**: read only
- **Preconditions**: the kernel answers
- **Records**: none
- **Exit codes**: 0 done; 1 refused (governance, a missing key or option) or the target did not answer; 2 an unknown command

### node signups

The node's account requests.

```text
harness node signups <node>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--host VALUE` | the node's public address | yes |  |
| `--ssh-key VALUE` | the key's file name in ~/.ssh | yes |  |

- **Effect**: read only
- **Preconditions**: ~/.ssh/&lt;key&gt;
- **Records**: none
- **Exit codes**: 0 done; 1 refused (governance, a missing key or option) or the target did not answer; 2 an unknown command
- **Permissions**: `admin/node-deploy`

### node status

The node as it runs: every container with its image, state and ports, the Compose projects, memory, disk and load.

```text
harness node status <node>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--host VALUE` | the node's public address | yes |  |
| `--ssh-key VALUE` | the key's file name in ~/.ssh | yes |  |

- **Effect**: read only
- **Preconditions**: ~/.ssh/&lt;key&gt;
- **Records**: none
- **Exit codes**: 0 done; 1 refused (governance, a missing key or option) or the target did not answer; 2 an unknown command
- **Permissions**: `admin/node-deploy`

### node trust

The node's own check of its certificate, read only: SIGNED, NOT SIGNED, EXPIRED or REVOKED with why, its serial, end date and fingerprint, and the pinned root's, beside the root node's copy.

```text
harness node trust <node>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--host VALUE` | the node's public address | yes |  |
| `--ssh-key VALUE` | the key's file name in ~/.ssh | yes |  |

- **Effect**: read only (the node's trust check runs on the node and writes nothing)
- **Preconditions**: ~/.ssh/&lt;key&gt;; the machine's node.env names the node
- **Records**: none
- **Exit codes**: 0 SIGNED; 1 NOT SIGNED, EXPIRED or REVOKED, refused (governance, a missing key or option) or the node did not answer; 2 an unknown command
- **Permissions**: `admin/node-trust`

### node vault-init

Makes a vault for keys, once: a node's vault for its model providers' keys (SOPS and age-keygen sent when missing, the node's own age key, its .sops.yaml and an empty vault file), or with --local the root node's own vault for the root's keys.

```text
harness node vault-init [<node>]
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--host VALUE` | the node's public address (not with --local) |  |  |
| `--ssh-key VALUE` | the key's file name in ~/.ssh (not with --local) |  |  |
| `--local` | the root node's own vault under ~/.syboard, with the macOS tools and age itself; no node, --host or --ssh-key |  |  |
| `--card VALUE` | the urn of the operator's ruled card (or relayed chat words) for this change; required with --apply |  |  |
| `--apply` | make the change; without it the command only shows the plan |  |  |

- **Effect**: the plan reads only; --apply sends sops v3.13.3 and age-keygen v1.3.2 from the root node's approved downloads when they are missing (each checked by its SHA-256 on the node), makes the vault's age key (mode 600, never copied off the node), its .sops.yaml and an empty providers vault file (mode 600); with --local the same on the root node under ~/.syboard (the folder and its bin, vault and trust folders mode 700); refused when the vault has its age key already
- **Preconditions**: a node: --host and --ssh-key, ~/.ssh/&lt;key&gt;, and the machine's node.env names the node; --local: the root node (macOS on arm64); the operator's card for --apply
- **Records**: node-vault-init:&lt;node&gt;, or node-vault-init:local (the age public key and the tools sent)
- **Exit codes**: 0 done (plan shown, or every step applied and checked); 1 refused (governance, a missing option or card), a step failed or its check did not pass; 2 an unknown command
- **Permissions**: `admin/gateway-settings`

### node verify

Checks a node against its checklist: every module's present, running and working checks, read only; one line and one record per module.

```text
harness node verify <node>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--host VALUE` | the node's public address | yes |  |
| `--ssh-key VALUE` | the key's file name in ~/.ssh | yes |  |
| `--module VALUE` | verify one module only (its record alone; the last full run stays the node's summary) |  |  |
| `--phase VALUE` | verify the modules one part of the lifecycle checks: stores, apps, harness, signin or verification (all) |  |  |
| `--checklist-rev VALUE` | the checklist revision to read (a lifecycle run pins the one it started on), else the newest Live |  |  |
| `--json` | print the result, and a refusal with its kind, as JSON |  |  |

- **Effect**: read only on the node (one survey script and the apps stack's read-only checks) and one public GET of its host through Cloudflare; prints the node's card, then writes its records on the root node
- **Preconditions**: the checklist has a Live revision in Elasticsearch; ~/.ssh/&lt;key&gt;; the machine's node.env names the node
- **Records**: node-verify:&lt;node&gt; and node-verify:&lt;node&gt;:&lt;module&gt; (none when the machine is not the node)
- **Exit codes**: 0 every row passes; 1 a row failed or could not be checked, the node did not answer, the machine is not the node, or a record was not written; 2 a bad --host, --ssh-key or node id, or a module not on the checklist
- **Permissions**: `admin/node-deploy`

### node view-up

Starts a registered node's view on the root node, alone, with no provider key in its environment.

```text
harness node view-up <node>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--port VALUE` | the view's port | yes |  |
| `--daemon VALUE` | the apps daemon's address |  | &lt;the apps daemon's local address&gt; |
| `--recreate` | recreate the view's container |  |  |
| `--card VALUE` | the urn of the operator's ruled card | yes |  |

- **Effect**: writes the view's environment file for the node once, in the harness's folder on the root node, and starts the view's container on the root node
- **Preconditions**: the node is registered; the operator's card
- **Records**: node-view:&lt;node&gt;
- **Exit codes**: 0 done (plan shown, or every step applied and checked); 1 refused (governance, a missing option or card), a step failed or its check did not pass; 2 an unknown command
- **Permissions**: `admin/node-view`

### pki init

The Syboard root's ceremony on the root node, once: the root key only in two passphrase-encrypted age backups, and the node CA and the request certificate with their keys in the root node's vault; the operator runs it.

```text
harness pki init
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--backup VALUE` | a file for the root key's backup, in a folder that exists, not existing yet; given exactly twice (two offline backups) | yes |  |

- **Effect**: makes the root key in memory; age asks a passphrase twice on the terminal (nothing shown) and encrypts the key into the first backup, the second is a byte copy (both mode 600); makes the node CA (5 years) and the request certificate (1 year) with their keys in the root node's vault, then writes the three certificates and an empty revocation list signed by the node CA to ~/.syboard/trust, root.pem last; the root key is kept nowhere else; a step that fails removes what the run wrote
- **Preconditions**: the root node's vault and age (node vault-init --local); no root yet; exactly two backups, each new in a folder that exists; a terminal for age's passphrase prompt
- **Records**: pki:root (the certificates and their fingerprints, never a key)
- **Exit codes**: 0 done; 1 refused (governance, a second run, the backups, no vault or no terminal) or a step failed (the run's files removed); 2 an unknown command
- **Permissions**: `admin/node-trust`

### pki show

The root node's PKI: each certificate's subject, serial, SHA-256 fingerprint, validity and state, the revocation list, the vault's keys by name and the folders' modes.

```text
harness pki show
```

- **Effect**: read only
- **Preconditions**: none (it says when there is no vault or no root yet)
- **Records**: none
- **Exit codes**: 0 done; 1 refused (governance, a missing key or option) or the target did not answer; 2 an unknown command
- **Permissions**: `admin/node-trust`

### process decide

Relays the operator's chat words for the run's waiting card through the kernel's orch_decide; on the apply card that covers the harness it relays only abandon.

```text
harness process decide <node> <option>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--said VALUE` | the operator's words, verbatim | yes |  |

- **Effect**: publishes the operator's ruling on the run's decision subject for the card's visit
- **Preconditions**: one card waits; the option is one of its options
- **Records**: the kernel's card record, ruled with the operator's words
- **Exit codes**: 0 done; 1 refused (governance, a missing key or option) or the target did not answer; 2 an unknown command
- **Permissions**: `admin/node-deploy`

### process repost

Posts the waiting card again for the same visit (a post that failed or a ruling that was lost).

```text
harness process repost <node>
```

- **Effect**: posts the card again through the kernel's orch_card
- **Preconditions**: a card waits
- **Records**: the kernel's card record for the new card
- **Exit codes**: 0 done; 1 refused (governance, a missing key or option) or the target did not answer; 2 an unknown command
- **Permissions**: `admin/node-deploy`

### process run

Runs the node's lifecycle by its state machines on the build engine under the prefix noderun: start, resume, retry, none or new, decided from the run's files; node_verification assesses the node on its own, read only.

```text
harness process run <node_lifecycle|node_verification> <node>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--host VALUE` | the node's public address | yes |  |
| `--ssh-key VALUE` | the key's file name in ~/.ssh | yes |  |
| `--name VALUE` | the node's public name (part 5 runs only with it) |  |  |
| `--harness` | the run covers the harness (part 6) |  |  |
| `--prefix VALUE` | the node's prefix (with --harness) |  |  |
| `--said VALUE` | the operator's words (with --harness) |  |  |
| `--seed-scope VALUE` | the seed scope (with --harness) |  |  |
| `--signin` | the run covers the sign-in (part 7) |  |  |
| `--signin-host VALUE` | the sign-in's host (with --signin) |  |  |
| `--admin-email VALUE` | the operator's Google address (with --signin) |  |  |
| `--syboard-host VALUE` | with --signin: Syboard's own host, passed to node deploy (a node that serves Syboard needs it) |  |  |
| `--unchanged VALUE` | hosts that must stay unchanged |  | &lt;the root node's own domain&gt; |
| `--refresh-keys` | send the node's keys again |  |  |
| `--card VALUE` | the operator's card for a new run where one is needed (a repair, or after three identical engine failures) |  |  |

- **Effect**: runs the parts until each instance has ended or waits at the operator's card, then exits 0; every change on the node goes through node deploy or cloudflare host under the operator's card
- **Preconditions**: the root node's NATS and kernel answer; ~/.ssh/&lt;key&gt;; no other runner holds the node (one runner per node)
- **Records**: node-phase:&lt;node&gt;:&lt;release&gt;:&lt;phase&gt; per part, node-run:&lt;node&gt;:&lt;run&gt;; the run's files in the runner's folder
- **Exit codes**: 0 the run went as far as it can (ended, or waits at a card); 1 refused (governance, the lock, a new run that needs the operator's card)
- **Permissions**: `admin/node-deploy`

### process status

The node's runs on the root node: the open run, its parts and states, the waiting card with its urn and since when, a card that was not posted, a part whose end was not handed to the macro, and the history.

```text
harness process status
```

- **Effect**: reads the runner's files only
- **Preconditions**: none
- **Records**: none
- **Exit codes**: 0 done; 1 refused (governance, a missing key or option) or the target did not answer; 2 an unknown command
- **Permissions**: `admin/node-deploy`

### provider add

Puts a provider on the node's gateway, or brings a served one in line with the registry: its key named env.&lt;VARIABLE&gt;, the registry's models, a 500 s timeout, allowed on the node's virtual key; the gateway is recreated under the vault and checked.

```text
harness provider add <node> <provider>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--host VALUE` | the node's public address | yes |  |
| `--ssh-key VALUE` | the key's file name in ~/.ssh | yes |  |
| `--card VALUE` | the urn of the operator's ruled card (or relayed chat words) for this change; required with --apply |  |  |
| `--apply` | make the change; without it the command only shows the plan |  |  |

- **Effect**: the plan reads only; --apply keeps a dated copy of the gateway's config (mode 600), writes the new one, recreates the gateway under sops exec-env, then makes one call through the gateway to the new model and one to a model it served before; any failure puts the old config back and recreates the gateway again
- **Preconditions**: ~/.ssh/&lt;key&gt;; the machine's node.env names the node; the provider's key and the Anthropic key in the node's vault (provider key; nothing starts without the Anthropic key); the operator's card for --apply
- **Records**: provider-add:&lt;node&gt;:&lt;provider&gt; (the changes, the kept copy, each check's model, time and tokens)
- **Exit codes**: 0 done (plan shown, or every step applied and checked); 1 refused (governance, a missing option or card), a step failed or its check did not pass; 2 an unknown command
- **Permissions**: `admin/gateway-settings`

### provider key

Reads a provider's API key, or a key service's (Tavily), on standard input (asked without echo on a terminal, or one line on a pipe), drops the spaces, quotes and NAME= around it, checks it with one direct call and keeps it in the node's vault; it is never printed.

```text
harness provider key <node> <provider>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--host VALUE` | the node's public address | yes |  |
| `--ssh-key VALUE` | the key's file name in ~/.ssh | yes |  |

- **Effect**: one small direct call to the provider with the key (about 80 tokens; Tavily: its usage read, no credit); nothing typed, or a value with a space, a quote, a control character or a character outside ASCII inside it, is refused before any call; a refused key is not kept, and the refusal names the length that reached the check, never a character of it; a kept key replaces the earlier one in the vault, and the gateway serves a provider's after provider add (a new provider) or provider reload; the gateway never gets a key service's: the node's kernel reads it from the vault for each call
- **Preconditions**: ~/.ssh/&lt;key&gt;; the machine's node.env names the node; the node's vault (node vault-init); the provider is in the registry and not coming up
- **Records**: provider-key:&lt;node&gt;:&lt;provider&gt; (the key's variable name and the check's result, never the key)
- **Exit codes**: 0 the key checked and kept; 1 refused (governance, no vault, a provider not in the registry or coming up, the provider refused the key) or the node did not answer; 2 an unknown command
- **Permissions**: `admin/gateway-settings`

### provider list

The providers and models the node's gateway serves beside the registry's list, and which keys its vault holds, the key services' (Tavily) included, by name only.

```text
harness provider list <node>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--host VALUE` | the node's public address | yes |  |
| `--ssh-key VALUE` | the key's file name in ~/.ssh | yes |  |

- **Effect**: read only (the gateway's config and the vault's key names, never a key)
- **Preconditions**: ~/.ssh/&lt;key&gt;; the machine's node.env names the node; the registry record has a Live revision in the root node's Elasticsearch
- **Records**: none
- **Exit codes**: 0 done; 1 refused (governance, a missing key or option) or the target did not answer; 2 an unknown command
- **Permissions**: `admin/gateway-settings`

### provider reload

Recreates the node's gateway under the vault, so every provider it serves takes the vault's key (a replaced key, or the move from environment files), then checks it through the gateway.

```text
harness provider reload <node>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--host VALUE` | the node's public address | yes |  |
| `--ssh-key VALUE` | the key's file name in ~/.ssh | yes |  |
| `--card VALUE` | the urn of the operator's ruled card (or relayed chat words) for this change; required with --apply |  |  |
| `--apply` | make the change; without it the command only shows the plan |  |  |

- **Effect**: the plan reads only; --apply recreates the gateway under sops exec-env, then makes one call through it to one model of each provider it serves (a Haiku model where there is one); refused before any change when a served provider's key is not in the vault; a recreate that fails leaves the running gateway as it was
- **Preconditions**: ~/.ssh/&lt;key&gt;; the machine's node.env names the node; the vault holds the key of every provider the gateway serves; the operator's card for --apply
- **Records**: provider-reload:&lt;node&gt; (each check's model, time and tokens)
- **Exit codes**: 0 done (plan shown, or every step applied and checked); 1 refused (governance, a missing option or card), a step failed or its check did not pass; 2 an unknown command
- **Permissions**: `admin/gateway-settings`

### provider remove

Takes an optional provider off the node's gateway and its key out of the vault; Anthropic, the default, is refused.

```text
harness provider remove <node> <provider>
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--host VALUE` | the node's public address | yes |  |
| `--ssh-key VALUE` | the key's file name in ~/.ssh | yes |  |
| `--card VALUE` | the urn of the operator's ruled card (or relayed chat words) for this change; required with --apply |  |  |
| `--apply` | make the change; without it the command only shows the plan |  |  |

- **Effect**: the plan reads only; --apply keeps a dated copy of the config, writes the new one, recreates the gateway under sops exec-env and checks a model it still serves (the old config back on failure), then removes the key from the vault
- **Preconditions**: ~/.ssh/&lt;key&gt;; the machine's node.env names the node; the operator's card for --apply
- **Records**: provider-remove:&lt;node&gt;:&lt;provider&gt;
- **Exit codes**: 0 done (plan shown, or every step applied and checked); 1 refused (governance, a missing option or card), a step failed or its check did not pass; 2 an unknown command
- **Permissions**: `admin/gateway-settings`

### reference

Prints the harness's command reference, generated from its own command table: each command's usage, options, preconditions, effect, records, permission and exit codes (--json prints it as JSON).

```text
harness reference
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--json` | print it as JSON |  |  |

- **Effect**: read only; no call
- **Preconditions**: none
- **Records**: none
- **Exit codes**: 0

### service deploy

Deploys the orchestrator and lane workers of the harness's own node from its registration; it takes no node argument.

```text
harness service deploy orchestrator
```

| Option | Description | Required | Default |
|---|---|---|---|
| `--card VALUE` | the urn of the operator's ruled card | yes |  |

- **Effect**: rebuilds the orchestrator and checks that it and its lane workers answer
- **Preconditions**: the node is registered; the operator's card
- **Records**: one service record
- **Exit codes**: 0 done (plan shown, or every step applied and checked); 1 refused (governance, a missing option or card), a step failed or its check did not pass; 2 an unknown command
- **Permissions**: `admin/service-deploy`, `admin/node-rebuild`


## The kernel's contracts, each a request on NATS

| Contract | What it does | Governance |
|---|---|---|
| `kernel.agent_define` | {"agent", "key", "title", "kind", "skills", "note", "changed_by"} -&gt; the first revision of a node agent's two-layer settings record, written by the harness's deploy, with Opus 5.5 in both layers; an agent that has one keeps it (its models change through settings_put, the node view's model settings). | checked by the node's governance on admin/agent-deploy |
| `kernel.asdlc_check` | {"check", "text", "input"} -&gt; {"problems", "document"}: runs the named lifecycle check (spec, revision, validator review, backlog, spec and backlog, final cut, advice, backlog review, brief or dossier) on the last JSON object of an agent's answer against the job's input; no JSON object is a problem. | no governance check before the call |
| `kernel.asdlc_prompt` | {"name"} -&gt; {"text", "sha256", "source"}: the prompt or answer form of that name in the agents' software lifecycle (spec draft, revision, backlog, final cut, validator, Tech Lead or PM advice, backlog review, or a schema part), with its SHA-256 and where its text comes from. | no governance check before the call |
| `kernel.ba_tool` | {"tool", "args"} -&gt; {"text"}: the read-only tools of the node's business-analyst (BA) agent; its tools that write or start runs are not offered. | no governance check before the call |
| `kernel.build_area` | {"project", "slug", "task", "attempt", "role", "guidance"?, "grant"?} -&gt; the role's work area and the facts block for its first turn: the task's folder (the files the task may change, its dependencies, its token cap and the operator's approval to build it, its guidance and its spec with the spec's revision) and the branch's worktree. | checked by the node's governance on admin/kernel-write/build |
| `kernel.build_cap` | Raises a task's token cap on the operator's words: the new cap is kept with its history, and the lane worker reads it for the next builder and checker sessions; refused without the operator's words, and at or below the tokens the task has used. | checked by the node's governance on admin/kernel-write/build |
| `kernel.build_commit` | Commits the files the task may change from the builder's copy to the branch's worktree, on task/&lt;task&gt;. | checked by the node's governance on admin/kernel-write/build |
| `kernel.build_hold` | {"slug", "task", "attempt", "state", "why"} -&gt; {"held": true}: keeps the state at which a build attempt was held or stopped, and why, in the task's folder; the lane worker reads it for the held outcome and, after the operator's reopen or revive, for the next attempt's guidance. | checked by the node's governance on admin/kernel-write/build |
| `kernel.build_progress` | Read only, and nothing lands in the task's audit: what a stopped task holds, for the progress check before any cap raise: the builder copy's status and changes against main, the size of its download folders, the branch's commits, the task folder's files, the audit's last commands and the counted tokens of every attempt. | no governance check before the call |
| `kernel.build_read` | {"slug", "task", "file"} -&gt; {"exists", "json"}: reads one JSON file of the task's folder (its task file, an attempt's report, verdict or hold, a release step's result); json is null when the file is missing or not JSON, and a name with ".." or a character outside [A-Za-z0-9_./-] is refused. | no governance check before the call |
| `kernel.build_submit` | {"slug", "task", "attempt", "state", "criteria"} -&gt; {"submitted"} or {"refused"}: refuses while the project's live tree has uncommitted changes, the builder's report lacks an entry for a criterion of the spec, or the attempt is not at its report state; else it keeps the report as the attempt's. | checked by the node's governance on admin/kernel-write/build |
| `kernel.build_tool` | {"slug", "task", "role", "tool", "args", "grant"?} -&gt; {"result"}: runs a build agent's read_file, write_file, edit_file, grep, glob or bash in the task's area; DevOps only reads, the checker's file edits stay in its check folder, and bash runs confined, audited and offline unless granted. | no governance check before the call |
| `kernel.build_verdict` | {"slug", "task", "attempt", "state", "ruling", "criteria"} -&gt; {"ruled", "failing"} or {"refused"}: refuses without the checker's findings, a pass unless the findings rule every criterion of the spec a pass, and a ruling from the wrong state; else it keeps the verdict and findings for the attempt. | checked by the node's governance on admin/kernel-write/build |
| `kernel.check_plan` | {"text", "input_ref", "tests"} -&gt; {"plan", "problems"}: reads the build plan in an agent's answer and checks it against the job's backlog, released tasks and test runs: each ticket covered once, at most 5 files a task, known dependencies with no cycle, each unchanged test passed on main. | no governance check before the call |
| `kernel.context_items` | {"dossier", "records", "messages"} -&gt; {"items"}: the business-analyst (BA) agent's context, built from the discovery dossier and the project's records (a record the dossier cites comes section by section, any other by its first line). | no governance check before the call |
| `kernel.deployment_put` | One deployment record for each agent or service and revision: what was deployed, its settings and skills, its probe and the operator's card. | checked by the node's governance on admin/agent-deploy |
| `kernel.devops_results` | {"slug", "task", "attempt"} -&gt; {"results"}: every release work state recorded so far for the task's attempt, each with ok, what it did or why it failed, and its time; the build driver lists these results to the DevOps agent on each turn. | no governance check before the call |
| `kernel.devops_step` | {"project", "slug", "task", "attempt", "step"} -&gt; {"ok", "note"}: one work state of a task's release, recorded per task, attempt and state; a state already recorded ok runs nothing. | checked by the node's governance on admin/kernel-write/build |
| `kernel.gov_add_admin` | {"name", "said", "principal"} -&gt; the inode of an admin function the harness gained after the node's governance was made (gov_init runs once, and govern refuses an object with no inode). Only a name on the harness's own list of admin functions, owned by the operator like the others (group node-admins, mode 0750); it runs for a node admin (the node's governance allows the caller on admin/governance) on the operator's words, which the audit keeps. | checked by the node's governance on admin/governance, inside the contract (the kernel's gate table has no entry for it) |
| `kernel.gov_add_agent` | {"agent", "kind", "settings", "skills", "card", "principal"} -&gt; the agent on this node: its principal in the group agents, the inodes of its objects (the agent itself, its sessions, its settings record and its skills) and its policy (supervised, at most dry_run for its tools). It runs only for a node admin (the node's governance allows the caller on admin/governance) and on a card the operator ruled whose text names the agent, by its name or by the role its profile declares. | checked by the node's governance on admin/governance, inside the contract (the kernel's gate table has no entry for it) |
| `kernel.gov_init` | {"card", "principal"} -&gt; the node's governance on a blank sheet: the node and the operator own everything, the operator's assistant is a node admin, and no agent is on the node. It runs once, only for the operator or the operator's assistant, on a card the operator ruled. | no governance check before the call: it refuses any caller but the operator and the operator's assistant, and a node that has its governance already |
| `kernel.gov_show` | {"audit"?} -&gt; {"node", "principals", "inodes", "audit"}: the node's governance, read only: its principals, each inode's path, type, owner, group and mode, and its newest audit records, 20 unless "audit" gives another count. | no governance check before the call |
| `kernel.govern` | May `principal` (an id) do `op` on the node's object `obj`, at execution `mode` for an agent? Strict: an unknown answer refuses. -&gt; {"allowed", "reason", "principal", "object", "op", "mode", "audit_id"}; every call leaves an audit record. | no governance check before the call |
| `kernel.intake` | {"op": "ingest", "text", "message_id", "project", "sender", "at"} -&gt; {"ids"}; {"op": "ingest_card", "message_id", "project", "message"} -&gt; {"ids"}; {"op": "listed", "project"} -&gt; {"sentences": [{source_id, text}]}: the intake of a project's messages and cards, on the node's index. | checked by the node's governance on admin/kernel-write/intake for the ops ingest, ingest_card and ingest_card_id |
| `kernel.interviewer_tool` | {"tool", "args", "person", "channel"} -&gt; {"text"} (or {"problems"} for check): the node's Interviewer. read_form gives a schema's fields and their questions, read_draft the person's open draft in the channel, check holds an answer to the extraction schema of the person's draft, and take_turn runs one interview turn with the approved facts and next field. When the draft is complete its card is recorded and nothing is posted, so nothing is approved, created or provisioned. | no governance check before the call |
| `kernel.machine` | {"role"} -&gt; the state machine as the runner drives it: state names, each state's moves, the step prompt, the instructions, the role's skills and the hints, every skill read from Elasticsearch with its revision. | no governance check before the call |
| `kernel.machine_inventory` | {"names", "as_of", "hidden"} -&gt; {"text"}: what this machine holds. With names, where each is found (Docker images, crates with their versions, Python packages per environment, cached models, programs with their versions); without, a summary. The toolchains, free disk and the places searched always. as_of (an ISO time) holds the view to that moment, leaving out what was added after it and every untagged image; hidden names images pulled after it, whose pull time Docker does not record. | no governance check before the call |
| `kernel.models_key` | {"provider", "secret", "changed_by"} -&gt; {"provider", "kept", "check", "gateway", "recorded"}: never the key. | checked by the node's governance on admin/gateway-settings |
| `kernel.models_remove` | {"provider", "changed_by"} -&gt; the provider taken off the gateway and its key out of the vault: {"provider", "changes", "checks", "recorded"}. | checked by the node's governance on admin/gateway-settings |
| `kernel.models_state` | -&gt; {"node", "registry", "vault", "providers": [{id, name, default, required, coming_up, coming_soon_models, key_in_vault, key_saved, models: [{id, name, served}]}], "services": [{id, name, purpose, link, required_for, key_in_vault, key_saved, usable}], "offered": [{id, name, label, provider, context?, max_output?}], "default"}. A service is usable when its key is in the vault or in the kernel's environment (a node before its move to the vault). offered is the model lists of the node view's agent settings, from the same read as the served flags; default is the model the lists show selected for an agent that has none saved. | no governance check before the call |
| `kernel.node_register` | The kernel's node_register contract: writes a node's registration in the node registry. | checked by the node's governance on admin/node-register |
| `kernel.node_show` | The kernel's node_show contract: the registered nodes. | no governance check before the call |
| `kernel.orch_card` | Posts the node orchestrator's card in the operator's channel with options that run nothing on their own, and keeps which card answers which instance; the kernel's card watcher publishes the operator's ruling on the prefix's decision subject. A fake request keeps the card in the fake cards index and posts nothing. | checked by the node's governance on admin/kernel-write/build |
| `kernel.orch_decide` | {"prefix", "workflow", "instance", "node", "visit", "decision", "why", "said", "principal", "fake"} -&gt; the operator's ruling relayed on the operator's words: a ruling given in the chat goes out on the prefix's decision subject (JetStream keeps it), with the operator's words as the decision's why, and the waiting card record is marked ruled with them. | checked by the node's governance on admin/kernel-write/build |
| `kernel.orch_report` | A plain report of the node orchestrator in the operator's channel: a released task, a job delivered too often, or the node's card from node verification. A fake request keeps it in the fake cards index and posts nothing. | checked by the node's governance on admin/kernel-write/build |
| `kernel.pm_job` | {"tool", "args", "session", "project", "instance", "slug"} -&gt; {"result"}: one call of the node project-manager (PM) agent's job tools (its records, the job's code check, its supervisor's records, the reviews, the selection and the registration). | no governance check before the call |
| `kernel.pm_tool` | {"tool", "args"} -&gt; {"text"}: the node project-manager (PM) agent's read-only tools; its write tools are not offered, and the caller never sets a tool's root or runner. | no governance check before the call |
| `kernel.project_view` | The kernel's project_view contract, read only: a workspace's projects (op list), one project's page (detail), the process models (processes), a project's design (architecture), its board (builder), one ticket (ticket) and the harness's agents (agents). | no governance check before the call |
| `kernel.researcher_tool` | {"tool", "args", "session", "question"} -&gt; {"text"}: the node Researcher's tools: its six tools on one run per session (the two layers share it), its downloads and clones in the node's own research folder, at most 8 Tavily searches a question; "instructions" answers with the Researcher's instructions and their last commit, and "check" runs the quote check of an answer against what the tools returned in the session. | no governance check before the call |
| `kernel.run_test` | {"module", "as_of"?} -&gt; {"text", "result", "root"}: runs one named module of the root node's tests with unittest, on main or, with as_of, on the repository as it was at its commit; the result is passed, failed or error with the line that shows why, and a run past 600 s is an error. | no governance check before the call |
| `kernel.search_records` | {"query", "as_of"?} -&gt; {"text", "as_of"?}: searches the root node's records (earlier research, build catalog, ontologies, projects, how-tos, skills, processes, issues) for up to 10 hits, one line each: record, title, excerpt. With as_of, later records drop out and how-tos read as of that day. | no governance check before the call |
| `kernel.service_record` | One deployment record for each agent or service and revision: what was deployed, its settings and skills, its probe and the operator's card. | checked by the node's governance on admin/service-deploy |
| `kernel.settings_put` | {"key", "outer_model", "inner_model", "changed_by"} -&gt; {"key", "rev", ...}: the model drop-downs of the node's view. It writes a new revision of a node agent's settings record, only for the node's agents and only with models the node's gateway serves and the registry lists; the record's choices become those models, with their context window and largest output, which the agent host reads for its limits. | checked by the node's governance on admin/kernel-write/settings |
| `kernel.tavily_extract` | {"urls" (1..20 http(s) addresses), "extract_depth" basic\|advanced, "format" text\|markdown} -&gt; Tavily's answer (results with raw_content, failed_results with their error), or {"error"}. | no governance check before the call |
| `kernel.tavily_search` | {"query", "search_depth" basic\|advanced, "max_results" 1..20} -&gt; Tavily's answer (its results), or {"error"}. | no governance check before the call |

## The install steps of node deploy and cloudflare host

| Step | What it does | Command | Stage, position | How it runs |
|---|---|---|---|---|
| `step.host.connector` | Checks that the node runs this tunnel's connector. The apply sends the tunnel's token over SSH into a root-only file and keeps the pinned cloudflared container running, metrics on loopback, remaking it only when it is stopped or its tunnel, arguments or token changed; the token is never printed. | `cloudflare host` | host, 3 | its check, then Python on the root node; checked before and after, recorded, resumable |
| `step.host.record` | Checks that the host name has a DNS record, a CNAME to the node's tunnel. The apply waits for the tunnel's active connector, creates that proxied CNAME if missing, never updating or deleting a record, then checks that no existing record changed and the name answers through Cloudflare as routed. | `cloudflare host` | host, 4 | its check, then Python on the root node; checked before and after, recorded, resumable |
| `step.host.route` | Checks that the host name has a rule on the node's tunnel. If not, adds a status route for it (HTTP 503 by default) before the catch-all, adding a 404 catch-all when the tunnel has none; every other rule and setting is kept, and a rule the name already has is never rewritten. | `cloudflare host` | host, 2 | its check, then Python on the root node; checked before and after, recorded, resumable |
| `step.host.tunnel` | Checks that the node's own Cloudflare tunnel exists. Before any change the apply stops if the host name's DNS record points elsewhere or the node is not ready (SSH, its node id, Docker, secrets folder, no other tunnel's connector); then it creates the tunnel, managed from Cloudflare, if missing. | `cloudflare host` | host, 1 | its check, then Python on the root node; checked before and after, recorded, resumable |
| `step.stage1.apps-assets` | Checks that the apps stack's build inputs on the node are marked verified for the release's input manifest. If not, fetches each listed input from its own source on the node, checked by SHA-256, checks a pinned source tree by its git tree and vendors the locked dependencies in a pinned build image. | `node deploy` | stage1, 10 | a shell check, then its shell script on the node; checked before and after, recorded, resumable |
| `step.stage1.apps-build` | Checks that the apps stack's four images are built for the node's processor from the release's version. If not, assembles a build folder from the release, the verified inputs and the node's Compose settings, tags the running version's images for a rollback, then builds and tags the four. | `node deploy` | stage1, 11 | a shell check, then its shell script on the node; checked before and after, recorded, resumable |
| `step.stage1.apps-up` | Checks that the apps stack's four services run on its current images, the daemon's health is ok and each of its three internal services gives a non-empty answer to a test request inside the stack. If not, starts the stack, recreates any service left on another image and waits for these to pass. | `node deploy` | stage1, 12 | a shell check, then its shell script on the node; checked before and after, recorded, resumable |
| `step.stage1.base` | Checks that the unattended-upgrades package is installed and enabled in APT. If not, updates and upgrades the system packages (keeping existing configuration files), installs ca-certificates, curl, unattended-upgrades and jq, turns on daily automatic upgrades and reports a pending reboot. | `node deploy` | stage1, 1 | a shell check, then its shell script on the node; checked before and after, recorded, resumable |
| `step.stage1.docker` | Checks that Docker Engine and its Compose plugin answer. If not, adds Docker's signed APT repository for the machine's Debian release, installs Docker Engine, containerd and the Buildx and Compose plugins, and starts Docker now and at boot. | `node deploy` | stage1, 3 | a shell check, then its shell script on the node; checked before and after, recorded, resumable |
| `step.stage1.folders` | Checks that the node folder holds its releases and stores folders and a secrets folder of mode 700. If not, makes them and, once, a random password for the stores in a root-only file in the secrets folder. | `node deploy` | stage1, 4 | a shell check, then its shell script on the node; checked before and after, recorded, resumable |
| `step.stage1.init` | Checks that Elasticsearch holds indices, PostgreSQL's AGE extension answers a Cypher query on its graph, and NATS reports JetStream with its store under /data. If not, runs the kernel's schema bootstrap, adds the AGE extension and creates the graph when it is missing. | `node deploy` | stage1, 7 | a shell check, then its shell script on the node; checked before and after, recorded, resumable |
| `step.stage1.keys` | Checks the gateway's and kernel's key files and the apps daemon's two secrets by mode, and by digest once keys are read. If not, sends each service only its own keys from the root node (none to the first two on a vault node), makes the daemon's other secret if missing and restarts it on a new key. | `node deploy` | stage1, 9 | its check, then Python on the root node; checked before and after, recorded, resumable |
| `step.stage1.listeners` | Checks that nothing but SSH listens on a TCP port outside loopback. The step has nothing to change: when the check fails, the step is reported as failed. | `node deploy` | stage1, 8 | a shell check on the node only: when it fails the step has nothing to change; checked before and after, recorded, resumable |
| `step.stage1.release` | Checks that the release's folder on the node holds its manifest and the current link points to it. If not, builds the release archive on the root node from its pinned parts, sends it, checks its SHA-256 on the node, unpacks it, makes its mountpoints and switches the current link. | `node deploy` | stage1, 5 | its check, then Python on the root node; checked before and after, recorded, resumable |
| `step.stage1.stores` | Checks that the stores' Compose file exists, their four containers run and Elasticsearch's cluster health is yellow or green. If not, copies the Compose file from the release, writes the node's id beside it, starts Elasticsearch, PostgreSQL with AGE, NATS and Redis and records each image's digest. | `node deploy` | stage1, 6 | a shell check, then its shell script on the node; checked before and after, recorded, resumable |
| `step.stage1.sysctl` | Checks that vm.max_map_count is at least 262144, vm.swappiness at most 1, and the node's own sysctl file sets the map count. If not, writes that file with both values (keeping a higher map count) and reloads the kernel settings. | `node deploy` | stage1, 2 | a shell check, then its shell script on the node; checked before and after, recorded, resumable |
| `step.stage2.auth-up` | Checks that PostgreSQL, Redis and Authentik's server and worker run steadily on this release and Authentik holds the stage's setup (blueprint, provider, Google source, groups, the operator as admin, the sign-in service's token). If not, starts them and sets the token until it does. | `node deploy` | stage2, 6 | a shell check, then its shell script on the node; checked before and after, recorded, resumable |
| `step.stage2.edge-up` | Checks that nginx runs steadily and, asked locally for the host, redirects to the sign-in landing page, serves the sign-in pages with the widget's site key, refuses Authentik's user and source APIs (403) and serves its sign-in flow. If not, starts nginx, reloads its configuration and waits. | `node deploy` | stage2, 8 | a shell check, then its shell script on the node; checked before and after, recorded, resumable |
| `step.stage2.signin-build` | Checks that the release's sign-in image and the pinned PostgreSQL, Redis, Authentik and nginx images are on the node. If not, builds the sign-in image on the node and pulls the other four by digest. | `node deploy` | stage2, 5 | a shell check, then its shell script on the node; checked before and after, recorded, resumable |
| `step.stage2.signin-files` | Renders the node's sign-in files (Authentik blueprints, nginx configuration, sign-in pages with the widget's site key, service settings, Compose files) and passes when the node's match and none of an earlier name is left. If not, writes them in place, removes the old ones and makes the data folders. | `node deploy` | stage2, 4 | a shell check, then its shell script on the node; checked before and after, recorded, resumable |
| `step.stage2.signin-keys` | Checks that the sign-in's root-only env files hold every value it needs and the given admin address, with no inputs file left. If not, makes each missing random secret on the node once, then merges in the Google client's ID and secret and the widget secrets sent from the root node over SSH. | `node deploy` | stage2, 3 | a shell check, then Python on the root node sends the step's inputs to the node over SSH, then its shell script on the node; checked before and after, recorded, resumable |
| `step.stage2.signin-route` | Checks that the sign-in host answers through Cloudflare with a redirect to the sign-in landing page. If not, moves the host's route on the node's tunnel from its status route to the node's nginx; every other rule, setting and DNS record stays, and each name given as unchanged answers as before. | `node deploy` | stage2, 9 | its check, then Python on the root node; checked before and after, recorded, resumable |
| `step.stage2.signin-syboard-route` | Only for a node with a Syboard host: checks that it answers through Cloudflare with a redirect to the sign-in landing page. If not, moves its route on the node's tunnel from its status route to the node's nginx; every other rule, setting and DNS record stays, and the sign-in host answers as before. | `node deploy` | stage2, 10 | its check, then Python on the root node; checked before and after, recorded, resumable |
| `step.stage2.signin-syboard-widget` | Only for a node with a Syboard host: checks through Cloudflare for the one Turnstile widget whose only domain is that host, and makes it in managed mode when there is none, never changing an existing one. Its site key goes into the Syboard sign-in pages, its secret only to the node. | `node deploy` | stage2, 2 | its check, then Python on the root node; checked before and after, recorded, resumable |
| `step.stage2.signin-up` | Checks that the sign-in service runs steadily on this release, its landing page carries the host's widget site key, and /auth/me answers 401 without a session, for the Syboard site too when there is one. If not, starts the service and waits for the landing page. | `node deploy` | stage2, 7 | a shell check, then its shell script on the node; checked before and after, recorded, resumable |
| `step.stage2.signin-widget` | Checks through Cloudflare for the one Turnstile widget whose only domain is the sign-in host, and makes it in managed mode when there is none, never changing an existing one. Its site key goes into the sign-in pages and its secret, from memory only, to the node. | `node deploy` | stage2, 1 | its check, then Python on the root node; checked before and after, recorded, resumable |
| `step.stage3.certify` | Checks that the node's own trust check says SIGNED. If not, and the node pins no other root, it makes its key in its trust vault and sends a request, the root node signs it with the node CA, and the node checks and keeps the certificate; its check must then say SIGNED. | `node deploy` | stage3, 6 | its check, then Python on the root node; checked before and after, recorded, resumable |
| `step.stage3.governance` | Checks, inside the harness image, that the node's governance holds the operator, the operator's assistant and the harness's agents, and the node's own registry lists it under its prefix. If not, makes the governance on the operator's card, adds the agents and registers the node. | `node deploy` | stage3, 5 | a shell check, then its shell script on the node; checked before and after, recorded, resumable |
| `step.stage3.harness-build` | Checks that the release's kernel and harness images and the pinned model gateway and memcached images are on the node. If not, builds the two images on the node for its processor and pulls the other two by digest. | `node deploy` | stage3, 3 | a shell check, then its shell script on the node; checked before and after, recorded, resumable |
| `step.stage3.harness-files` | Checks the node's harness files: the Compose file as the release has it, an env file of the node's values, the gateway's virtual key and configuration, two Python links and a one-commit git copy of the release. If not, makes the folders and that key on the node and writes the rest. | `node deploy` | stage3, 1 | a shell check, then its shell script on the node; checked before and after, recorded, resumable |
| `step.stage3.harness-up` | Checks that the agents' host, the Syboard view, apps-view, the orchestrator and the job bridge run steadily on this release, three of them on NATS and both views healthy. If not, starts the agents' host first, then the rest, and removes other releases' git copies. | `node deploy` | stage3, 8 | a shell check, then its shell script on the node; checked before and after, recorded, resumable |
| `step.stage3.kernel-up` | Checks that the kernel, model gateway and memcached run steadily on this release, the kernel is on NATS, the gateway answers holding the vault's keys and the harness's stream exists. If not, makes a missing vault, needs the Anthropic key in it, starts the three under the vault and makes the stream. | `node deploy` | stage3, 4 | a shell check, then Python on the root node, then its shell script on the node; checked before and after, recorded, resumable |
| `step.stage3.register-root` | Checks that the root node's registry lists the node under its prefix. If not, registers the node there with its prefix and the operator's words, through the harness's governed node register command. | `node deploy` | stage3, 7 | its check, then Python on the root node; checked before and after, recorded, resumable |
| `step.stage3.seed` | Checks the node's seed marker for this release, card and scope. If not, copies the records the node needs from the root node's Elasticsearch, read only, into the node's, create only, refusing the whole copy if a document holds a key-shaped string; then checks all arrived and writes the marker. | `node deploy` | stage3, 2 | its check, then Python on the root node; checked before and after, recorded, resumable |

## The checks of node verify

| Check | What it checks | Level | Modules |
|---|---|---|---|
| `check.age_cypher` | Apache AGE answers a Cypher RETURN 1 on the node's graph with 1; the query runs through psql inside the store's container. | working | `store-age` |
| `check.apps_current` | The apps stack's build marker exists, does not record a rollback and, when the current release's id carries an apps version, names that version; each of the stack's containers runs the current build of its image. | present | `apps` |
| `check.apps_health` | The apps stack's daemon answers its health endpoint with ok true, names exactly its three internal services, and reports one setting at the value the harness expects; unknown when the stack's read does not answer. | running | `apps` |
| `check.apps_images` | Each of the apps stack's four images is built for the node's processor: its architecture equals the machine's; unknown when the stack's read does not answer. | present | `apps` |
| `check.apps_internal` | From inside the apps stack's daemon container, each of its three internal services answers its health endpoint, and no answer says ok false; unknown when the stack's read does not answer. | working | `apps` |
| `check.apps_isolated` | Inside each of the apps stack's three internal services, a name lookup of an outside host and TCP connections to two public addresses on the HTTPS port all fail, so none has a route out; unknown when the stack's read does not answer. | working | `apps` |
| `check.apps_log_clean` | The apps stack daemon's log holds no line with any of the test values that node apps-check sends, so no earlier one is left; unknown when the stack's read does not answer. | working | `apps` |
| `check.apps_services` | Compose lists the apps stack's four services as running, and its test-only service does not run; unknown when the stack's read does not answer. | running | `apps` |
| `check.apps_unlock` | The apps stack's daemon reports that no unlock key is set. It is meant only for right after a deploy, since the key is chosen later on the apps-view page, and no module of the checklist runs it. | - | - |
| `check.authentik_ready` | Authentik's readiness endpoint (/-/health/ready/) on the node answers with a 2xx status, which it gives once it reaches its database. | working | `store-authentik` |
| `check.containers_exist` | The containers the module covers exist on the node, running or not: as many as the module lists, matched by Compose project and service or by container name. | present | `store-elasticsearch`, `store-age`, `store-nats`, `store-redis`, `store-authentik`, `signin`, `signin-syboard`, `edge`, `tunnel`, `harness-kernel`, `gateway`, `memcached`, `agents-host`, `orchestrator`, `job-bridge`, `syboard-view`, `apps-view`, `apps` |
| `check.containers_healthy` | Every container of the module that has a Docker health check reports healthy, so a starting or unhealthy one fails; a container without a health check does not fail it. | running | `store-elasticsearch`, `store-age`, `store-nats`, `store-redis`, `store-authentik` |
| `check.containers_stable` | The module's containers all exist and run, keep the same state, start time and restart count over the settle window (8 seconds by default), and have not restarted since the node's last recorded verify. | running | `store-elasticsearch`, `store-age`, `store-nats`, `store-redis`, `store-authentik`, `signin`, `signin-syboard`, `edge`, `tunnel`, `harness-kernel`, `gateway`, `memcached`, `agents-host`, `orchestrator`, `job-bridge`, `syboard-view`, `apps-view`, `apps` |
| `check.coverage` | Every container on the node, running or not, belongs to a module of the checklist, and the containers no module covers are listed. It is judged over every module, so only a full verify shows it. | present | `unlisted` |
| `check.disk_space` | The filesystems that hold the node's folder and Docker's data are each under 90% full, below Elasticsearch's 95% flood stage; unknown when df does not answer. | running | `machine` |
| `check.docker_answers` | The Docker daemon on the node answers with its server version within 10 seconds. | present | `machine` |
| `check.edge_root` | Nginx on the node answers / for the node's published host name with a 302 redirect to the sign-in landing page (/auth/landing). | working | `edge` |
| `check.es_health` | Elasticsearch answers its cluster health with green or yellow and lists at least one index. | working | `store-elasticsearch` |
| `check.gateway_answers` | The node's gateway answers a GET on 127.0.0.1 with an HTTP status, whatever it is; no answer at all fails. | running | `gateway` |
| `check.nats_connected` | Each service the module covers holds a NATS connection under its expected client name, read from NATS's list of connections; unknown when that list does not answer. | running | `harness-kernel`, `agents-host`, `orchestrator`, `job-bridge` |
| `check.nats_jetstream` | NATS's monitoring endpoint reports JetStream on, with its store directory in the container's /data folder. | working | `store-nats` |
| `check.only_ssh_public` | Every listening TCP socket on the machine other than SSH on port 22 is bound to a loopback address. | running | `machine` |
| `check.page_is_current` | The apps-view serves the same page, by SHA-256, as the page file in the node's current release; unknown when the release holds no such page. | present | `apps-view` |
| `check.page_paths` | Each of the ten paths the harness lists for the apps-view page (the page itself, two data files and seven API reads) answers 200 from the view on the node; a path that was not read fails. The page's live event stream is not read. | working | `apps-view` |
| `check.public_answers` | From the root node, one GET of the node's published host over HTTPS, with no credentials, answers through Cloudflare with a 302 to the sign-in landing page; unknown when the GET is not made or gets no answer at all. | working | `tunnel` |
| `check.redis_ping` | Redis answers PING with PONG, asked through redis-cli inside its container. | working | `store-redis` |
| `check.release_current` | The node's current link points to releases/ followed by a release id (lowercase letters, digits and dashes); a missing link or any other target fails. Only the link's target is read; whether that folder exists is not checked. | present | `release` |
| `check.secrets_root_only` | Every secret the checklist expects is in the node's secrets folder, and every entry there is owned by root with no group or other permission; only names, modes and owners are read, never a value. | present | `secrets` |
| `check.seed_marker` | The node's seed marker, written once the seed is on the node, holds exactly three fields (the release, the operator's card and the scope); only their count is checked, not their values. | present | `seed` |
| `check.signin_landing` | The sign-in landing page (/auth/landing) answers through nginx for the node's published host name and carries Cloudflare Turnstile's human check. | working | `signin` |
| `check.signin_me` | The sign-in service's /auth/me answers 401 to a request with no session, through nginx for the node's published host name. | working | `signin` |
| `check.syboard_view` | The Syboard view answers its /healthz with 200 on the node. | running | `syboard-view` |
| `check.tunnel_labeled` | The Cloudflare tunnel's connector container exists and carries a tunnel_id label naming its tunnel. | present | `tunnel` |
| `check.tunnel_ready` | The Cloudflare tunnel connector's /ready endpoint answers 200, which it gives once it holds a connection to Cloudflare's edge. | running | `tunnel` |
| `check.view_healthz` | The apps-view's /healthz answers JSON with ok true and the stack daemon's status as 200, so the view reaches the daemon. | running | `apps-view` |

## The jobs the node's job bridge serves

| Job | What it does | Subject |
|---|---|---|
| `job.factory_build_task.s_build` | Runs the builder agent's session for the task's attempt, one paid session at a time, within the lower of its token cap and budget less what its sessions have used; the outcome is submitted when the attempt's report exists, a resume after a crash (up to 3 sessions), or held with the reason. | `<prefix>.factory.jobs.factory_build_task.s_build.<lane>` |
| `job.factory_build_task.sp_accept` | Waits until every dependency of the task is released, reading the release records again on each event of the build board; then a task with a visible change (its spec names a test) goes to the test step, and every other task to the release. | `<prefix>.factory.jobs.factory_build_task.sp_accept.<lane>` |
| `job.factory_build_task.sp_check` | It first answers that a checker pulls the task; on its next visit it runs the checker agent's session within what is left of the task's cap and budget, then reads the verdict: pass (straight to the release with no dependency and no visible change), retry below attempt 3, or failed or held. | `<prefix>.factory.jobs.factory_build_task.sp_check.<lane>` |
| `job.factory_build_task.sp_devops` | Releases the task in three visits: DevOps takes the release; the DevOps agent's session, within its release cap (250,000 tokens unless set), ends deployed and verified, or held or stopped; then released, with the release event its dependents wait for on the build board. | `<prefix>.factory.jobs.factory_build_task.sp_devops.<lane>` |
| `job.factory_build_task.sp_queue` | Clears the task for its build: after the operator's reopen or revive, a new attempt whose guidance carries the operator's words and the previous report and hold; after a checker's retry, a new attempt guided by the checker's why and fix; otherwise the same attempt. | `<prefix>.factory.jobs.factory_build_task.sp_queue.<lane>` |
| `job.factory_build_task.sp_release` | Posts a report in the operator's channel, through the kernel, that the task is released, and accepts the task; a report that fails to post never fails a release that is already live. | `<prefix>.factory.jobs.factory_build_task.sp_release.<lane>` |
| `job.factory_build_task.sp_stopped` | Handles a stopped task: the operator's stop decision retires it, a retired task stays retired, and any other stopped task is put to the operator. | `<prefix>.factory.jobs.factory_build_task.sp_stopped.<lane>` |
| `job.factory_build_task.sp_test` | Answers test gap, saying that the node has no test stage, so releasing a task with a visible change before it is tested is the operator's decision. | `<prefix>.factory.jobs.factory_build_task.sp_test.<lane>` |

## The processes of a node's lifecycle

A node's lifecycle is one macro process, `process.node_lifecycle`, that runs eight parts in order, skipping the parts a run does not carry. Each part is an instance of one of three part processes. A runner drives every process as a state machine: its service tasks call the harness's functions, its user tasks wait for the operator's decision card, its receive tasks wait for a part's process to end, and a step that fails runs again until a breaker reports it and holds the run.

### A node from a bare machine, or a new release, to a verified node

`process.node_lifecycle`. The node's lifecycle as parts, each a state machine run by its own process, from the prerequisites to the verified node.

- **Trigger**: process run
- **Outcomes**: `node_ready`, `node_abandoned`
- **Actors**: the runner (code); the operator (decision cards); the parts' sub-agents, named for a later release (today the runner runs each part and hands its end to the part's wait)
- **Rule**: One open run per node: its id is &lt;node&gt;--&lt;UTC stamp&gt;, refused when its folder exists; one runner per node holds the node's lock while it works; a second process run for the node resumes the open run instead of starting one.
- **Covers**: the prerequisites and the environment with the core libraries; the release; the stores; the keys and the apps; the public name; the harness; the sign-in; the verification and the node's card
- **Not covered**: the server's creation at the provider (by hand); accounts (node signups, approve, refuse: on demand); a release rollback (node apps-rollback stays a command of its own)

| Part | Phase | Process | Command | Steps | Modules verified |
|---|---|---|---|---|---|
| 1. Prerequisites and environment: the machine ready | `environment` | `process.node_apply` | `node deploy` | reads the prerequisites (node deploy --phase prerequisites), read only, before any step; then base, sysctl, docker, folders | - |
| 2. Release: the pinned release shipped | `release` | `process.node_apply` | `node deploy` | release | - |
| 3. Stores: Elasticsearch, AGE, NATS and Redis up | `stores` | `process.node_apply_verify` | `node deploy` | stores, init, listeners | `machine`, `release`, `store-elasticsearch`, `store-age`, `store-nats`, `store-redis` |
| 4. Apps: the keys and the apps stack up | `apps` | `process.node_apply_verify` | `node deploy` | keys, apps-assets, apps-build, apps-up | `apps` |
| 5. Public name: the tunnel, its route, the DNS record | `public_name` | `process.node_apply` | `cloudflare host` `--name` (when the node has no public name or a new one) | tunnel, route, connector, record | - |
| 6. Harness: kernel, governance, seed, agents, views | `harness` | `process.node_apply_verify` | `node deploy` `--harness` | harness-files, seed, harness-build, kernel-up, governance, certify, register-root, harness-up | `harness-kernel`, `gateway`, `memcached`, `agents-host`, `orchestrator`, `job-bridge`, `syboard-view`, `apps-view`, `seed` |
| 7. Sign-in: Authentik, the sign-in, the edge, the route | `signin` | `process.node_apply_verify` | `node deploy` `--signin` | signin-widget, signin-syboard-widget (with --syboard-host), signin-keys, signin-files, signin-build, auth-up, signin-up, edge-up, signin-route, signin-syboard-route (with --syboard-host) | `store-authentik`, `signin`, `edge`, `tunnel`, `secrets` |
| 8. Verification: every module checked, the node's card | `verification` | `process.node_verification` | `node verify` | - | it verifies every module of the pinned checklist |

| State | Type | What happens | Calls |
|---|---|---|---|
| `e0` | startEvent | A node's run starts: a bare machine or a new release | `cli.process-run` |
| `environment_starting` | serviceTask | Start the environment part | `cli.process-run` |
| `environment` | receiveTask | Prerequisites and environment: the machine ready | - |
| `release_starting` | serviceTask | Start the release part | `cli.process-run` |
| `release` | receiveTask | Release: the pinned release shipped | - |
| `stores_starting` | serviceTask | Start the stores part | `cli.process-run` |
| `stores` | receiveTask | Stores: Elasticsearch, AGE, NATS and Redis up | - |
| `apps_starting` | serviceTask | Start the apps part | `cli.process-run` |
| `apps` | receiveTask | Apps: the keys and the apps stack up | - |
| `public_name_starting` | serviceTask | Start the public name part | `cli.process-run` |
| `public_name` | receiveTask | Public name: the tunnel, its route, the DNS record | - |
| `harness_starting` | serviceTask | Start the harness part | `cli.process-run` |
| `harness` | receiveTask | Harness: kernel, governance, seed, agents, views | - |
| `signin_starting` | serviceTask | Start the sign-in part | `cli.process-run` |
| `signin` | receiveTask | Sign-in: Authentik, the sign-in, the edge, the route | - |
| `verification_starting` | serviceTask | Start the verification part | `cli.process-run` |
| `verification` | receiveTask | Verification: every module checked, the node's card | - |
| `held` | userTask | The operator's card: a part stopped; retry it or abandon | - |
| `g_retry` | exclusiveGateway | Which part runs again? | - |
| `d_report` | serviceTask | Report the failure: one issue per signature | `cli.issue-report` |
| `d_record` | serviceTask | Record the node's run: release, parts, cards | `kernel.service_record` |
| `d_abandon` | serviceTask | Record the node's run as abandoned | `kernel.service_record` |
| `node_ready` | endEvent | The node runs the release, verified | - |
| `node_abandoned` | endEvent | The node's run is abandoned | - |

| From | To | On | When |
|---|---|---|---|
| `e0` | `environment_starting` | - | - |
| `environment_starting` | `d_report` | breaker | `(repeats >= 3 or fails >= 6) and outcome in ('stopped',)` |
| `environment_starting` | `environment` | started | - |
| `environment_starting` | `environment_starting` | again | `outcome in ('stopped',)` |
| `environment_starting` | `held` | refused | - |
| `environment` | `release_starting` | done | - |
| `environment` | `release_starting` | nothing_due | - |
| `environment` | `d_abandon` | abandoned | - |
| `environment` | `held` | stopped | - |
| `release_starting` | `d_report` | breaker | `(repeats >= 3 or fails >= 6) and outcome in ('stopped',)` |
| `release_starting` | `release` | started | - |
| `release_starting` | `release_starting` | again | `outcome in ('stopped',)` |
| `release_starting` | `held` | refused | - |
| `release` | `stores_starting` | done | - |
| `release` | `stores_starting` | nothing_due | - |
| `release` | `d_abandon` | abandoned | - |
| `release` | `held` | stopped | - |
| `stores_starting` | `d_report` | breaker | `(repeats >= 3 or fails >= 6) and outcome in ('stopped',)` |
| `stores_starting` | `stores` | started | - |
| `stores_starting` | `stores_starting` | again | `outcome in ('stopped',)` |
| `stores_starting` | `held` | refused | - |
| `stores` | `apps_starting` | done | - |
| `stores` | `apps_starting` | nothing_due | - |
| `stores` | `d_abandon` | abandoned | - |
| `stores` | `environment_starting` | rerun part 1 | `outcome == 'rerun' and held_phase == 'environment'` |
| `stores` | `release_starting` | rerun part 2 | `outcome == 'rerun' and held_phase == 'release'` |
| `stores` | `held` | stopped | - |
| `apps_starting` | `d_report` | breaker | `(repeats >= 3 or fails >= 6) and outcome in ('stopped',)` |
| `apps_starting` | `apps` | started | - |
| `apps_starting` | `apps_starting` | again | `outcome in ('stopped',)` |
| `apps_starting` | `held` | refused | - |
| `apps` | `public_name_starting` | done | - |
| `apps` | `public_name_starting` | nothing_due | - |
| `apps` | `d_abandon` | abandoned | - |
| `apps` | `environment_starting` | rerun part 1 | `outcome == 'rerun' and held_phase == 'environment'` |
| `apps` | `release_starting` | rerun part 2 | `outcome == 'rerun' and held_phase == 'release'` |
| `apps` | `stores_starting` | rerun part 3 | `outcome == 'rerun' and held_phase == 'stores'` |
| `apps` | `held` | stopped | - |
| `public_name_starting` | `d_report` | breaker | `(repeats >= 3 or fails >= 6) and outcome in ('stopped',)` |
| `public_name_starting` | `public_name` | started | - |
| `public_name_starting` | `harness_starting` | skipped | - |
| `public_name_starting` | `public_name_starting` | again | `outcome in ('stopped',)` |
| `public_name_starting` | `held` | refused | - |
| `public_name` | `harness_starting` | done | - |
| `public_name` | `harness_starting` | nothing_due | - |
| `public_name` | `d_abandon` | abandoned | - |
| `public_name` | `held` | stopped | - |
| `harness_starting` | `d_report` | breaker | `(repeats >= 3 or fails >= 6) and outcome in ('stopped',)` |
| `harness_starting` | `harness` | started | - |
| `harness_starting` | `signin_starting` | skipped | - |
| `harness_starting` | `harness_starting` | again | `outcome in ('stopped',)` |
| `harness_starting` | `held` | refused | - |
| `harness` | `signin_starting` | done | - |
| `harness` | `signin_starting` | nothing_due | - |
| `harness` | `d_abandon` | abandoned | - |
| `harness` | `environment_starting` | rerun part 1 | `outcome == 'rerun' and held_phase == 'environment'` |
| `harness` | `release_starting` | rerun part 2 | `outcome == 'rerun' and held_phase == 'release'` |
| `harness` | `stores_starting` | rerun part 3 | `outcome == 'rerun' and held_phase == 'stores'` |
| `harness` | `apps_starting` | rerun part 4 | `outcome == 'rerun' and held_phase == 'apps'` |
| `harness` | `public_name_starting` | rerun part 5 | `outcome == 'rerun' and held_phase == 'public_name'` |
| `harness` | `held` | stopped | - |
| `signin_starting` | `d_report` | breaker | `(repeats >= 3 or fails >= 6) and outcome in ('stopped',)` |
| `signin_starting` | `signin` | started | - |
| `signin_starting` | `verification_starting` | skipped | - |
| `signin_starting` | `signin_starting` | again | `outcome in ('stopped',)` |
| `signin_starting` | `held` | refused | - |
| `signin` | `verification_starting` | done | - |
| `signin` | `verification_starting` | nothing_due | - |
| `signin` | `d_abandon` | abandoned | - |
| `signin` | `environment_starting` | rerun part 1 | `outcome == 'rerun' and held_phase == 'environment'` |
| `signin` | `release_starting` | rerun part 2 | `outcome == 'rerun' and held_phase == 'release'` |
| `signin` | `stores_starting` | rerun part 3 | `outcome == 'rerun' and held_phase == 'stores'` |
| `signin` | `apps_starting` | rerun part 4 | `outcome == 'rerun' and held_phase == 'apps'` |
| `signin` | `public_name_starting` | rerun part 5 | `outcome == 'rerun' and held_phase == 'public_name'` |
| `signin` | `harness_starting` | rerun part 6 | `outcome == 'rerun' and held_phase == 'harness'` |
| `signin` | `held` | stopped | - |
| `verification_starting` | `d_report` | breaker | `(repeats >= 3 or fails >= 6) and outcome in ('stopped',)` |
| `verification_starting` | `verification` | started | - |
| `verification_starting` | `verification_starting` | again | `outcome in ('stopped',)` |
| `verification_starting` | `held` | refused | - |
| `verification` | `d_record` | done | - |
| `verification` | `d_abandon` | abandoned | - |
| `verification` | `environment_starting` | rerun part 1 | `outcome == 'rerun' and held_phase == 'environment'` |
| `verification` | `release_starting` | rerun part 2 | `outcome == 'rerun' and held_phase == 'release'` |
| `verification` | `stores_starting` | rerun part 3 | `outcome == 'rerun' and held_phase == 'stores'` |
| `verification` | `apps_starting` | rerun part 4 | `outcome == 'rerun' and held_phase == 'apps'` |
| `verification` | `public_name_starting` | rerun part 5 | `outcome == 'rerun' and held_phase == 'public_name'` |
| `verification` | `harness_starting` | rerun part 6 | `outcome == 'rerun' and held_phase == 'harness'` |
| `verification` | `signin_starting` | rerun part 7 | `outcome == 'rerun' and held_phase == 'signin'` |
| `verification` | `held` | stopped | - |
| `d_report` | `held` | - | - |
| `held` | `g_retry` | retry | - |
| `held` | `d_abandon` | abandon | - |
| `g_retry` | `environment_starting` | environment | `held_phase == 'environment'` |
| `g_retry` | `release_starting` | release | `held_phase == 'release'` |
| `g_retry` | `stores_starting` | stores | `held_phase == 'stores'` |
| `g_retry` | `apps_starting` | apps | `held_phase == 'apps'` |
| `g_retry` | `public_name_starting` | public_name | `held_phase == 'public_name'` |
| `g_retry` | `harness_starting` | harness | `held_phase == 'harness'` |
| `g_retry` | `signin_starting` | signin | `held_phase == 'signin'` |
| `g_retry` | `verification_starting` | verification | `held_phase == 'verification'` |
| `g_retry` | `d_record` | the record | `held_phase == 'record'` |
| `g_retry` | `held` | - | - |
| `d_record` | `d_report` | breaker | `(repeats >= 3 or fails >= 6) and outcome in ('failed', 'stopped')` |
| `d_record` | `node_ready` | recorded | - |
| `d_record` | `d_record` | again | `outcome in ('failed', 'stopped')` |
| `d_record` | `held` | - | - |
| `d_abandon` | `node_abandoned` | - | - |

### A part that applies its due steps

`process.node_apply`. Brings one part of the node to the pinned release: reads the plan (in part 1 every prerequisite first), applies what is due under the operator's card, and records it.

- **Trigger**: the node lifecycle's start of the part
- **Outcomes**: `done`, `nothing_due`, `abandoned`
- **Actors**: the runner (code); the operator (decision cards)
- **Rule**: One instance per part run: &lt;node&gt;--&lt;UTC stamp&gt;--&lt;phase&gt;--&lt;visit&gt;, started only by the macro's &lt;phase&gt;_starting (parts 1 prerequisites and environment, 2 release and 5 public name); its end, or its failure in the engine as stopped, is handed to the macro's wait for the part by the runner.
- **Covers**: node deploy --phase prerequisites, environment and release; cloudflare host (the public name)
- **Not covered**: any step of another part; a rollback (node apps-rollback stays a command of its own)

| State | Type | What happens | Calls |
|---|---|---|---|
| `e0` | startEvent | The part starts for the node's run | - |
| `d_read` | serviceTask | Read the part's plan: the steps still due | `cli.node-deploy`, `cli.cloudflare-host` |
| `d_authorize` | userTask | The operator's card: apply the part's due steps | - |
| `d_deploy` | serviceTask | Apply the due steps, each checked before and after | `cli.node-deploy`, `cli.cloudflare-host` |
| `d_report` | serviceTask | Report the failure: one issue per signature | `cli.issue-report` |
| `d_held` | userTask | Held: the operator's card, retry the step or abandon | - |
| `g_retry` | exclusiveGateway | Which step is retried? | - |
| `d_record` | serviceTask | Record the part's result for this release | `kernel.service_record` |
| `d_abandon` | serviceTask | Record the part as abandoned | `kernel.service_record` |
| `done` | endEvent | Applied, every step checked | - |
| `nothing_due` | endEvent | Nothing was due | - |
| `abandoned` | endEvent | Abandoned on the operator's card | - |

| From | To | On | When |
|---|---|---|---|
| `e0` | `d_read` | - | - |
| `d_read` | `d_report` | breaker | `(repeats >= 3 or fails >= 6) and outcome in ('failed', 'stopped')` |
| `d_read` | `d_authorize` | due | - |
| `d_read` | `d_deploy` | authorized | - |
| `d_read` | `d_record` | nothing_due | - |
| `d_read` | `d_read` | again | `outcome in ('failed', 'stopped')` |
| `d_read` | `d_held` | refused | - |
| `d_authorize` | `d_deploy` | apply | - |
| `d_authorize` | `d_abandon` | abandon | - |
| `d_deploy` | `d_report` | breaker | `(repeats >= 3 or fails >= 6) and outcome in ('failed', 'stopped')` |
| `d_deploy` | `d_record` | applied | - |
| `d_deploy` | `d_deploy` | again | `outcome in ('failed', 'stopped')` |
| `d_deploy` | `d_held` | refused | - |
| `d_report` | `d_held` | - | - |
| `d_held` | `g_retry` | retry | - |
| `d_held` | `d_abandon` | abandon | - |
| `g_retry` | `d_read` | held at d_read | `held_from == 'd_read'` |
| `g_retry` | `d_deploy` | held at d_deploy | `held_from == 'd_deploy'` |
| `g_retry` | `d_record` | held at d_record | `held_from == 'd_record'` |
| `g_retry` | `d_held` | - | - |
| `d_record` | `d_report` | breaker | `(repeats >= 3 or fails >= 6) and outcome in ('failed', 'stopped')` |
| `d_record` | `done` | done | - |
| `d_record` | `nothing_due` | nothing_due | - |
| `d_record` | `d_record` | again | `outcome in ('failed', 'stopped')` |
| `d_record` | `d_held` | - | - |
| `d_abandon` | `abandoned` | - | - |

### A part that applies its due steps and verifies its modules

`process.node_apply_verify`. Brings one part of the node to the pinned release: reads the plan, applies what is due under the operator's card, verifies the part's modules, and records it.

- **Trigger**: the node lifecycle's start of the part
- **Outcomes**: `done`, `nothing_due`, `abandoned`, `rerun`
- **Actors**: the runner (code); the operator (decision cards)
- **Rule**: One instance per part run: &lt;node&gt;--&lt;UTC stamp&gt;--&lt;phase&gt;--&lt;visit&gt;, started only by the macro's &lt;phase&gt;_starting (parts 3 stores, 4 apps, 6 harness and 7 sign-in); its end, or its failure in the engine as stopped, is handed to the macro's wait for the part by the runner.
- **Covers**: node deploy --phase stores, apps, harness, signin; node verify --phase of the same part
- **Not covered**: any step of another part; a rollback (node apps-rollback stays a command of its own)

| State | Type | What happens | Calls |
|---|---|---|---|
| `e0` | startEvent | The part starts for the node's run | - |
| `d_read` | serviceTask | Read the part's plan: the steps still due | `cli.node-deploy` |
| `d_authorize` | userTask | The operator's card: apply the part's due steps | - |
| `d_deploy` | serviceTask | Apply the due steps, each checked before and after | `cli.node-deploy` |
| `d_verify` | serviceTask | Verify the part's modules: present, running, working | `cli.node-verify` |
| `d_report` | serviceTask | Report the failure: one issue per signature | `cli.issue-report` |
| `d_held` | userTask | Held: the operator's card, retry the step or abandon | - |
| `g_retry` | exclusiveGateway | Which step is retried? | - |
| `d_record` | serviceTask | Record the part's result for this release | `kernel.service_record` |
| `d_abandon` | serviceTask | Record the part as abandoned | `kernel.service_record` |
| `done` | endEvent | Applied and verified | - |
| `nothing_due` | endEvent | Nothing was due, and the modules verify | - |
| `abandoned` | endEvent | Abandoned on the operator's card | - |
| `rerun` | endEvent | The operator's card: rerun an earlier part | - |

| From | To | On | When |
|---|---|---|---|
| `e0` | `d_read` | - | - |
| `d_read` | `d_report` | breaker | `(repeats >= 3 or fails >= 6) and outcome in ('failed', 'stopped')` |
| `d_read` | `d_authorize` | due | - |
| `d_read` | `d_deploy` | authorized | - |
| `d_read` | `d_verify` | nothing_due | - |
| `d_read` | `d_read` | again | `outcome in ('failed', 'stopped')` |
| `d_read` | `d_held` | refused | - |
| `d_authorize` | `d_deploy` | apply | - |
| `d_authorize` | `d_abandon` | abandon | - |
| `d_deploy` | `d_report` | breaker | `(repeats >= 3 or fails >= 6) and outcome in ('failed', 'stopped')` |
| `d_deploy` | `d_verify` | applied | - |
| `d_deploy` | `d_deploy` | again | `outcome in ('failed', 'stopped')` |
| `d_deploy` | `d_held` | refused | - |
| `d_verify` | `d_report` | breaker | `(repeats >= 3 or fails >= 6) and outcome in ('fail', 'stopped')` |
| `d_verify` | `d_record` | pass | - |
| `d_verify` | `d_verify` | again | `outcome in ('fail', 'stopped')` |
| `d_verify` | `d_held` | refused | - |
| `d_report` | `d_held` | - | - |
| `d_held` | `g_retry` | retry | - |
| `d_held` | `d_abandon` | abandon | - |
| `d_held` | `rerun` | rerun | offered only when an earlier part fixes the failed module |
| `g_retry` | `d_read` | held at d_read | `held_from == 'd_read'` |
| `g_retry` | `d_deploy` | held at d_deploy | `held_from == 'd_deploy'` |
| `g_retry` | `d_verify` | held at d_verify | `held_from == 'd_verify'` |
| `g_retry` | `d_record` | held at d_record | `held_from == 'd_record'` |
| `g_retry` | `d_held` | - | - |
| `d_record` | `d_report` | breaker | `(repeats >= 3 or fails >= 6) and outcome in ('failed', 'stopped')` |
| `d_record` | `done` | done | - |
| `d_record` | `nothing_due` | nothing_due | - |
| `d_record` | `d_record` | again | `outcome in ('failed', 'stopped')` |
| `d_record` | `d_held` | - | - |
| `d_abandon` | `abandoned` | - | - |

### The node verified: every module checked, the node's card

`process.node_verification`. Verifies every module of the node at its three levels (present, running, working) and keeps the node's card current.

- **Trigger**: process run node_verification on its own, or part 8 of a node's lifecycle
- **Outcomes**: `done`, `abandoned`, `rerun`
- **Actors**: the runner (code); the operator (decision cards)
- **Rule**: One instance per run of the verification: &lt;run&gt;--verification--&lt;visit&gt; inside a node's run, or &lt;node&gt;--&lt;UTC stamp&gt;--verification on its own.
- **Covers**: node verify of every module of the pinned checklist; the node's card
- **Not covered**: any change on the node; accounts

| State | Type | What happens | Calls |
|---|---|---|---|
| `e0` | startEvent | The verification starts | - |
| `d_verify` | serviceTask | Verify every module: present, running, working | `cli.node-verify`, `kernel.orch_report` |
| `d_card` | serviceTask | Post the node's card: one row per module | `kernel.orch_report` |
| `d_report` | serviceTask | Report the failure: one issue per signature | `cli.issue-report` |
| `d_held` | userTask | Held: the operator's card, retry the step or abandon | - |
| `g_retry` | exclusiveGateway | Which step is retried? | - |
| `d_record` | serviceTask | Record the verification's result | `kernel.service_record` |
| `d_abandon` | serviceTask | Record the verification as abandoned | `kernel.service_record` |
| `done` | endEvent | Every module verified, the node's card posted | - |
| `abandoned` | endEvent | Abandoned on the operator's card | - |
| `rerun` | endEvent | The operator's card: rerun an earlier part | - |

| From | To | On | When |
|---|---|---|---|
| `e0` | `d_verify` | - | - |
| `d_verify` | `d_report` | breaker | `(repeats >= 3 or fails >= 6) and outcome in ('fail', 'stopped')` |
| `d_verify` | `d_card` | pass | - |
| `d_verify` | `d_verify` | again | `outcome in ('fail', 'stopped')` |
| `d_verify` | `d_held` | refused | - |
| `d_card` | `d_report` | breaker | `(repeats >= 3 or fails >= 6) and outcome in ('failed', 'stopped')` |
| `d_card` | `d_record` | posted | - |
| `d_card` | `d_card` | again | `outcome in ('failed', 'stopped')` |
| `d_card` | `d_held` | - | - |
| `d_report` | `d_held` | - | - |
| `d_held` | `g_retry` | retry | - |
| `d_held` | `d_abandon` | abandon | - |
| `d_held` | `rerun` | rerun | offered only inside a node's run, for an earlier part the run carries |
| `g_retry` | `d_verify` | held at d_verify | `held_from == 'd_verify'` |
| `g_retry` | `d_card` | held at d_card | `held_from == 'd_card'` |
| `g_retry` | `d_record` | held at d_record | `held_from == 'd_record'` |
| `g_retry` | `d_held` | - | - |
| `d_record` | `d_report` | breaker | `(repeats >= 3 or fails >= 6) and outcome in ('failed', 'stopped')` |
| `d_record` | `done` | done | - |
| `d_record` | `d_record` | again | `outcome in ('failed', 'stopped')` |
| `d_record` | `d_held` | - | - |
| `d_abandon` | `abandoned` | - | - |
