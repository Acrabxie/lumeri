# Luc Core contract and current execution boundary

Luc Core owns package validation, protocol registration, capability discovery
and description, primitive schemas, and Host API/editable-scope policy. Luc
packages describe semantic human input and return structured values; they
cannot import Host adapters, grant permissions, run JavaScript, or write a
Project.

The transport-neutral interaction lifecycle and InteractionBinding are
declared in luc_contract.py (1.1 source). In Runtime 1.1 the path that runs
them is in the source (2026-10-06): the Video agent is handed `luc_discover`,
`luc_describe`, `luc_invoke` and `use_skill` (official_luc.py (1.1 source)),
and luc_interactions.py (1.1 source) carries an invoked interaction through
mount, the creator's wait, result, cancel, reconnect and restart invalidation
on the same agent turn. What the agent reads, in which language and within
which bounds is [agent-protocol.md](agent-protocol.md). Runtime11LucAdapter
(luc_runtime_adapter.py (1.1 source)) publishes the ephemeral preview events
on the Worker Session event store. The 1.0 Agent/ToolRouter path is a separate
lane and is not described here.

## Result and confirmation boundary

layout.adjust emits a canonical transform2d proposal for a static center-anchor
LumenFrame text target: x/y are absolute pixel offsets from the composition
center, and scale is an absolute ratio mapped to the existing uniform_scale
edit field. That field maps to equal LumenFrame scale_x and scale_y values.
Rotation remains unchanged; emphasis is proposal-only. Target identity uses the
existing Host alias lumenframe_text_layer, which resolves to a LumenFrame
type=text object. Animated transforms, non-center anchors, and non-uniform
scale must be rejected until an integrated Host inspector can validate them.

LucHost can mint an exact-proposal credential only when an embedding Host
supplies an authenticated human-confirmation callback. The Runtime supplies
it: `LucInteractions` authorizes a confirmation only from the private
Native-to-Worker creator route, and nothing the agent can submit stands in for
it (`E_LUC_CONFIRMATION_REQUIRED`). The pure LumenFrame operation mapper builds
the existing set_transform operation; it does not itself authorize or execute
a Project mutation.

## Luc to governed project operation

The intended boundary is:

    Luc interaction result
        -> structured human intent
        -> Host permission and target validation
        -> existing governed LumenFrame operation
        -> Project transaction, preview, save, undo, and redo

The Runtime validates the structured result, and a confirmed `layout.adjust`
proposal for a permitted static text layer is applied once through the
existing composition mutation gate and read back
(`test_runtime_luc_interactions.py` (1.1 source); the apply test needs the installed
render engine). Luc does not add a second Project store or history.
Runtime-owned Project history/Undo/Redo for these edits remains an external
blocker.

These are source facts. Every test of the agent path scripts the model: no
real-model run of this path has been observed, and source tests do not imply
a signed artifact or an installed acceptance. `CANONICAL-STATUS.md`, which
older documents here point to, is not in this tree.
