# Luc

**Making a Luc?** Start with [developer-guide.md](developer-guide.md).

**Read first (2026-10-06).** The current documents are
[agent-protocol.md](agent-protocol.md) (how a Luc reaches the agent, in which
language and within which bounds), [packaged-tools.md](packaged-tools.md)
(tools as packages, the registry, `[luc]` in the config file),
[workspace-panel-skill.md](workspace-panel-skill.md) (the editor, Panels and
Skills), [permissions.md](permissions.md) (what any Luc may declare, how a Luc
that is not Lumeri's own is put on a machine, how a layer is put on a Luc, and
what stays Lumeri's own),
[agent.md](agent.md) (a Luc that Lumeri has reviewed standing in for Lumeri's
agent), [agent-layers.md](agent-layers.md) (Lumeri changing its own Lucs with a
layer of its own) and [distribution.md](distribution.md); how Lumeri ships its
own Lucs (the Official channel) is described in the 1.1 source. The list of
Official Lucs is
`official_luc/REGISTRY`; complete Lucs from outside that list are
`examples/luc-panel/clip-nudge` and `examples/luc-agent/documentary-editor`. Everything below this note is the history of earlier
candidates, kept as written: where it says the agent path is not wired, or
names `AgentLoopV3`, `ToolRouter` or `CANONICAL-STATUS.md` (not in this tree),
it describes those earlier snapshots and not the Runtime 1.1 source.

Status of the 2026-10-01 isolated integration candidate: **NOT READY for installed
Lumeri product acceptance**. Runtime 1.1 lifecycle, Host-confirmed CAS apply,
workspace preview, and CLI protocol 3 are implemented and locally verified.
Legacy Agent integration, the native online product entry, protected real
account/model authority, signing, and real-model/cloud GUI acceptance remain
open.
The earlier version narratives below are historical/prototype descriptions,
not proof that those paths are present in this frozen source candidate.

Luc lets the existing Lumeri Agent request bounded, host-rendered human input
without turning that input surface into a Project editor. Packages declare the
interaction contract; trusted host code owns discovery, rendering, validation,
task continuity, and every Project access boundary.

The v0.2/v0.3 and earlier Foundation/Distribution acceptance records below
describe their named historical snapshots; they are not evidence that this
fresh source candidate is Runtime-ready, installed, or live.

## v0.3: controlled confirmed LumenFrame edit

Luc v0.3 keeps the v0.2 proposal path intact and adds one deliberately narrow
application path for a user-confirmed layout proposal. It is available only
when both `LUMERI_LUC_V02=1` and `LUMERI_LUC_V03=1` are enabled for a local
Video Session. The Agent still uses the ordinary `ToolRouter`, discovery, and
session event path; no Luc-specific Agent, keyword route, forced tool choice,
or new interaction protocol is introduced.

For a request that explicitly asks to apply the adjustment, the existing
`luc_invoke` tool can request `application_mode=confirm_apply`. The panel first
collects a browser-local draft, then shows a separate **Confirm and apply**
screen. Only that confirmation creates an immutable `proposal_id`. The Agent
can then call the normal, host-gated `luc_apply_confirmed_layout` capability
with that reference alone. The host checks the original Session and logical
task, Project, target snapshot and revision, confirmation state, values, and
the supported-target boundary while holding the Project write lock. It commits
one established LumenFrame `set_transform` operation with its existing durable
history journal, so normal undo and redo continue to work.

The first supported target is an unlocked, top-level, static LumenFrame text
layer with a centred anchor and a positive uniform scale. Input position is
normalised to the full canvas with a top-left origin; it maps deterministically
to LumenFrame pixels from the canvas centre. Scale is multiplied by the
target's source uniform scale. Only position and uniform scale are applied;
emphasis remains proposal information. Timeline clips, nested layers,
animated/expression-bound transforms, non-centred anchors, and any unsupported
property fail explicitly rather than receiving an invented mapping.

The UI never writes Project files. While the human drags or changes sliders it
updates only local draft state. The one controlled write uses the existing
`lumenframe.json` document, its `lumenframe-history.json` undo/redo journal,
and the normal workspace preview refresh event. Session-wide read-only is an
explicit session policy; enabling Luc does not silently block unrelated legal
Agent capabilities. Luc proposal values still have no write path, and the only
Luc write is the explicit host-gated layout apply. v0.3 retains the no-fixed-
total-step rule: there is no fixed Agent total-step cap or hidden cumulative
timeout; a human wait suspends the task without model polling.

The v0.2 and v0.3 acceptance documents retain evidence for their named earlier
source and installed snapshots. They are not evidence for the current source
candidate; artifact, installed, and Runtime states remain separate.

The primitive foundation is documented in
[interaction-primitives.md](interaction-primitives.md). It adds generic
scalar and quad2d proposal collection while keeping layout-adjust's governed
Project edit as the only Luc write path. The Core freeze line is in
[core-contract.md](core-contract.md), and the adapter-first migration map is
in [migration.md](migration.md).

The current Host API declarations, permission resolution, editable boundaries,
and enforcement points are documented in
[host-api-editable-boundary.md](host-api-editable-boundary.md). A capability
with `editable: "none"` cannot write Project content; that capability-local
boundary does not make the whole Agent session read-only. An independent,
explicit session policy may still restrict all writes for that session.

## v0.2: real Lumeri Video integration

Luc v0.2 connects the existing `AgentLoopV3`, model configuration,
`ToolRouter`, session event stream, Project readers, and Video workspace. It
does not create a Luc-specific Agent and does not route by prompt keywords or a
forced tool choice. When the `LUMERI_LUC_V02=1` feature is enabled for a local
Video runtime, the ordinary Agent receives three optional system capabilities:

- `luc_discover` searches the trusted bundled interaction inventory.
- `luc_describe` loads one capability's schema, target types, and usage notes.
- `luc_invoke` binds the capability to an existing timeline text clip or
  LumenFrame text layer and waits for the human result.

The model can choose those tools after a natural-language request, or ignore
them when direct interaction is unnecessary. The only bundled v0.2 package is
`layout-adjust.luc`; arbitrary package installation and third-party JavaScript
are outside this milestone. Source-App acceptance used the existing `title0`
LumenFrame text layer. Installed-App acceptance used the existing `title2`
layer because it was the visible title at the selected frame. Both are
first-class readable Project objects; no demonstration-only Project type was
added.

The session bridge persists interaction records in the existing Session
directory and emits the following explicit states:

```text
executing -> waiting_interaction -> resuming -> completed
                                    |          |
                                    +-------> stopped / failed
```

`luc_invoke` awaits an in-process future while the Agent turn runs in the
existing background task. The HTTP request that submitted the user turn has
already returned, and no model request remains open during the human wait.
Dragging and slider changes remain browser-local; only submit or cancel creates
a structured tool result. The Agent loop does not poll the model while waiting.

The browser restores the same pending or settled record after a frontend
disconnect by reading the Session snapshot. A backend restart cannot restore
the suspended coroutine, so every persisted non-terminal record is failed
closed as `E_LUC_BACKEND_RESTART`. This is intentionally reported as frontend
reconnect support, not process-restart recovery.

### Capability-local read-only boundary

In proposal-only mode, `layout.adjust` does not have an effective
`canvas.transform.apply` API, so Luc cannot write the Project. That does not
make the entire Agent session read-only or suppress unrelated authorized
capabilities. A session-wide `project_read_only` rule is a separate explicit
session policy; enabling Luc or loading a read-only Luc capability does not set
it. The Host rechecks API grants, editable scope, confirmation, target and
revision at the governed apply boundary.

The returned result says `project_write_applied: false`. Agent prompt guidance
also requires the final reply to distinguish “received your proposal” from
“changed the Project,” but correctness does not rely on that prose boundary.

### Resumption and idempotency

Each interaction records its Session, logical task, run, original
`tool_call_id`, Project and revision, target identity, and a digest of the
target snapshot. Host submission validates the output schema, finite/ranged
values, current Project revision, target existence, target digest, interaction
state, and submission ID. A retry with the same submission ID and payload
returns the stored response. Reusing the ID with different data conflicts; a
different or late result after settlement is rejected. Stop cancels the live
Agent continuation and fences later submissions. Cancel resolves the original
tool call as a valid human outcome without fabricating a proposal or reopening
the panel.

Luc v0.2 adds no `maxSteps`, `maxIterations`, or equivalent fixed total-step
limit. Its Session runner disables the legacy cumulative tool-time ceiling.
Individual provider requests may still time out or retry, but a request timeout
does not end the logical task, and human waiting has no fixed deadline.

Installed acceptance used notarized Lumeri Video `1.0.6` build `37` with the
managed Runtime `1.0.43` on `:7788`; artifact, install, Runtime, and real-model
App behavior are recorded separately from human acceptance and publication.

## v0.1 protocol prototype and canonical package contract

Luc is a protocol host above the Agent's execution primitives. Protocols
describe execution semantics; capabilities are named callable things; trusted
protocol adapters translate declarations into the host's finite primitives.
The current adapter implements `lumeri.interaction/v1` using the host-rendered
`layout-adjust` surface. Unknown protocols fail closed until host code installs
an adapter. Packages cannot import adapters or run scripts.

The unified package format is `lumeri.luc.distribution/v1`: a package directory
contains a canonical `manifest.json` and its package files. Luc and Extension
are roles of the same `.luc` envelope. Foundation RC packages using the older
`luc.json` contract are migration inputs; `python scripts/luc_cli.py migrate <package-directory>` performs a one-way conversion and rejects ambiguous dual-manifest directories.

The bundled example is `lumeri_runtime/luc_packages/layout-adjust.luc`.
An identical authoring example is under `examples/luc/layout-adjust.luc`.
Its canonical manifest includes:

```json
{
  "format": "lumeri.luc.distribution/v1",
  "kind": "luc",
  "identity": {"id": "layout-adjust", "version": "0.1.0"},
  "compatibility": {"runtime": "*"},
  "readme": "README.md",
  "host": {
    "protocols": ["lumeri.interaction/v1"],
    "apis": {
      "required": ["project.read", "canvas.inspect", "canvas.preview", "interaction.mount", "interaction.update"],
      "optional": ["canvas.transform.apply"]
    },
    "permissions": ["ui.mount", "project.read", "project.write"],
    "editable": {
      "target_types": ["lumenframe_text_layer"],
      "properties": ["transform.position", "transform.scale"],
      "areas": ["canvas"]
    },
    "capabilities": [{
      "id": "layout.adjust",
      "protocol": "lumeri.interaction/v1",
      "description": "Ask the human to visually adjust title position and scale",
      "surface": "layout-adjust",
      "input_schema": {"type": "object"},
      "output_schema": {"type": "object"}
    }]
  }
}
```

This is an excerpt; the packer derives the canonical `files` hash/mode index and
`integrity.source_hash` from the actual tree. The checked-in package manifest is
the complete example. Package versions and protocol versions are independent.
Luc's explicit format keeps it separate from the legacy `.lus` interaction
profile with the same protocol spelling.

### Kernel and routing

`LucHost` loads bounded resources, registers trusted adapters, validates a whole
package before registration, and provides discovery/description. Its callable
inventory is registered in the existing product `CapabilityRegistry`. Luc does
not replace the legacy `lumeri.ToolRouter`, which is not the new Runtime's Agent.
Discovery returns at most eight concise matches by default; schemas and README
are loaded only when described. This result limit is not an Agent step limit.

`LucWorkerMixin` routes invocation through `WorkerApplication.execute_capability`.
The gate records the **mount** execution. The relay then waits outside the
Worker's mutation lock. Human completion is a separate durable
`turn_guidance_applied` event with `source=luc_interaction`. It is not a Project
edit. Another Session can execute while the interaction waits. Stop and close
cancel the relay. Reconnecting replaces its previous connection. Result values
must match the host output schema and account/session/connection/command.

### Product route and deterministic prototype

The product Agent path is the existing `AgentLoopV3` through the normal
`ToolRouter`, Session and Gateway. The product does not expose a
`/luc/agent` route or use a Luc-specific Agent. The scripted
`luc_agent.py` (1.1 source) is a deterministic test helper and is excluded
from the signed Runtime worker source bundle.

The lower-level discovery, description, invocation and result routes do not
create a second Agent. Human waiting belongs to the existing resumable Session
task: it does not keep a model HTTP request open, poll the model, or impose a
fixed human-wait deadline. The normal Agent resumes after the interaction result
is validated by the Host.

For deterministic protocol and UI regression tests, the local scripted demo
can be started with:

```console
python -m lumeri_runtime.luc_demo --port 8791
```

That demo uses a temporary Project and scripted model. It does not call a paid
provider, alter an installed Runtime, or prove real-model behavior. Product
acceptance must follow the existing Agent and ToolRouter path.

### Official Luc extraction track (2026-10-01)

This source candidate adds a separate Official Luc extraction path to the
unified Runtime 1.1 `AgentTurn` toolbox. Its first package wraps the existing
read-only Video `get_timeline` AgentTool and is loaded through the canonical
`.luc` Local Registry and Resolver. The earlier Luc Foundation and prototype
sections above document that earlier source path; they do not prove that the
older AgentLoopV3/ToolRouter is the current Runtime 1.1 Agent entry.

The Official Luc inventory, Core boundary and migration matrix, which list
the current extraction scope and remaining Runtime/protocol blockers, are kept
in the 1.1 source. This source-only work does not
complete the Luc Source RC or establish artifact, installed, or live acceptance.
