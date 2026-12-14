# Luc Host API and Editable Boundary

This describes the Luc Host API declaration and editable-boundary contract in
the isolated source candidate. A Luc manifest is data; the Host owns
implementations, grants, Project access, preview, and mutation.

## Declarations and resolution

Every package declares Host APIs, permissions, and editable scope separately:

```json
{
  "apis": {"required": ["interaction.mount", "interaction.update"], "optional": ["canvas.preview"]},
  "permissions": ["ui.mount", "project.read"],
  "editable": "none"
}
```

`apis` names semantic Host interfaces. `permissions` names the authority each
interface needs. `editable` bounds writable targets, properties, and Project
areas. A package cannot create a Host API by inventing a manifest string.

Unknown, unavailable, unpermitted, or ungranted required APIs fail activation.
Optional APIs that cannot be granted remain unavailable and are reported by
discovery and `luc describe`. Runtime calls to undeclared or non-effective APIs
fail again at the Host boundary.

`luc_host_api.py` (1.1 source) owns API identifiers, versions, implementation
bindings, permissions, input/output schemas, and supported edit scopes:

| API | Permission | Host binding | Scope |
| --- | --- | --- | --- |
| `project.read` | `project.read` | `host.project.snapshot.read` | Existing Project snapshot |
| `canvas.inspect` | `project.read` | `host.canvas.target.inspect` | Supported target and revision |
| `canvas.preview` | `project.read` | `host.luqu.operation.preview` | Validated preview operation |
| `interaction.mount` | `ui.mount` | `host.session.interaction.mount` | Session-owned UI |
| `interaction.update` | `ui.mount` | `host.session.interaction.update` | Structured human result |
| `canvas.transform.apply` | `project.write` | `host.luqu.operation.apply` | LumenFrame `lumenframe_text_layer` target position and scale |
| `timeline.edit` | `project.write` | `host.timeline.patch` | The Worker's governed timeline patch: `timeline_clip` and `timeline_track` in `timeline`, properties `clip.presence`, `clip.placement`, `clip.source_range`, `clip.effects`, `clip.transition`, `track.presence`, `timeline.history` |
| `library.place` | `project.write` | `host.timeline.patch.insert_asset` | One library asset inserted after the last clip of a track, through the same governed patch: `timeline_clip` in `timeline`, properties `clip.placement`, `clip.presence` |
| `library.roughcut` | `project.write` | `host.media.roughcut.start` | 1.0's roughcut of one video or sound, written as notes beside it: `library_asset` in `library`, property `asset.notes` |
| `library.roughcut.review` | `project.write` | `host.media.roughcut.review` | One decision about a roughcut, written as a note: `library_asset` in `library`, property `asset.notes` |

## Bundled capability scopes

`layout.adjust` requests Project read, canvas inspect/preview, and interaction
mount/update APIs. Its transform apply API is optional so proposal-only mode
works without write authority. Its editable scope is only
`lumenframe_text_layer`, `transform.position`, `transform.scale`, in `canvas`.
`emphasis` remains proposal information and is not mapped to a Project field.

`lumeri.timeline-editor` (2026-10-04) binds the eleven native timeline edit
Tools. It requires `project.read` and `timeline.edit` and declares the
`timeline` area with exactly the targets and properties those Tools change.
Each Tool's binding names its own share (moving a clip is `clip.placement`;
undo and redo are `timeline.history`, the creator-visible stack, never
`history.internals`). A package or creator layer whose boundary omits what a
Tool changes is refused at load; the Worker's patch keeps the Project revision
check, idempotency and creator approval for every edit.

`scalar.collect`, `quad2d.collect`, and `visual.treatment` use
`editable: "none"`. They return structured human intent without Project write
authority. `quad2d.collect` has no perspective-apply API.

Discovery and description expose requested APIs separately from effective
APIs, unavailable optional APIs, requested and granted permissions, declared
and effective edit scope, and capability effect. The CLI prints this Host
response as JSON; it does not infer effective authority from package text.

## Write enforcement and protected Host state

Broad `project.write` permission is not permission to edit every Project field.
The Host rejects unknown targets, unsupported properties/areas, protected
state, and effects whose apply fields exceed the package declaration. The
source Host checks effective API and permission, exact effect and field set, a
Host-issued exact-proposal confirmation credential, and the supplied
target/revision. Confirmation minting fails closed unless the embedding Host
supplies an authenticated human-confirmation callback. This source copy does
not bind that callback to the application UI, lock a Project, or execute a
governed LumenFrame operation; it claims no Project mutation or history
behavior.

Luc can never edit `project.identity`, `project.cloud_identity`, `account.state`,
`session.credentials`, `runtime.configuration`, or `history.internals`.
Confirmation does not widen a package's scope.

`editable: "none"` is capability-local: it does not make the whole Agent
session read-only or block unrelated authorized capabilities. A separate
explicit session policy may impose that broader restriction; enabling Luc
alone does not set it. Source tests cover this policy distinction; no real app
write path is included in the current closeout candidate.

The source candidate has no signed Runtime worker bundle or installed app
acceptance. Product requests must continue through the existing `AgentLoopV3`
and `ToolRouter`; an active Luc integration staging owns the missing Legacy
registration and has not been merged into this isolated candidate.
