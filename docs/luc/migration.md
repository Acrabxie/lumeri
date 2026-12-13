# Adapter-first Luc migration

Existing Lumeri capability systems remain authoritative. Migration wraps an
existing implementation with a Luc adapter so discovery, permissions,
lifecycle, and evidence become protocol-shaped without creating a second
executor.

| Native surface | Status | Evidence and next gate |
| --- | --- | --- |
| Tool capability registry and governed dispatcher | `NEEDS_PERMISSION_MAPPING` | `adapt_tool_capability` preserves the real `ToolCapability.dispatcher`; its `agent/http/mcp` exposure metadata is not a Luc Host permission grant, and no native Tool protocol is registered in `LucHost`. |
| `.lus` distilled skills and skill metadata | `NEEDS_PROTOCOL_WORK` | Metadata and triggers are readable, but there is no bounded Luc invocation/lifecycle contract or Registry-visible runtime adapter. |
| Microtune/panel bridge | `NEEDS_PROTOCOL_WORK` | Existing show/update/dismiss lifecycle and reconnect behavior need an explicit Luc session/permission mapping; host-reserved panels must remain protected. |
| Point-library/craft descriptors | `NEEDS_PERMISSION_MAPPING` | The `.lup` registry and native dispatcher remain authoritative; map builtin/ops effects and Host grants before exposing any executable Luc capability. |
| Multi-step workflows | `NOT_READY` | Workflow Luc-ification is pending until transaction, idempotency, rollback and partial-failure semantics are defined. Keep it behind ToolRouter; do not invent a placeholder protocol. |

`NativeCapabilityAdapter` stores a reference to the original dispatcher; it
does not copy its implementation. The current Tool adapter seam is tested
against a real read-only native capability and preserves the exact dispatcher.
That proves descriptor adaptation only: native Tool/Skill/Panel/Point Library
protocols are not currently registered in `LucHost` or surfaced as executable
Local Registry capabilities. The Host currently accepts only
`lumeri.interaction/v1`; adding other families needs their protocol handlers,
permission/effect mapping, and governed Worker dispatch before Registry
registration can be claimed.

The first completed proof is a descriptor-level native Tool adapter. Generic
Skill/Panel/Point Library descriptor helpers are not promoted into completed
adapters. Full migration is deliberately incremental: each candidate must
retain its existing governed path, declare its lifecycle and permissions, and
provide a focused source-level acceptance test before its UI or dispatcher is
exposed through Luc.

Workflow Luc-ification pending.

## Runtime compatibility status

`luc_contract.py` (1.1 source) now declares shared task/interaction states,
interaction identity binding, submission identifiers, and preview-event
semantics. That is a canonical contract, not evidence that either production
adapter consumes it. The current local-main source has no Legacy ToolRouter
interaction adapter, and the Runtime 1.1 worktree has no Luc adapter. The older
Integration candidate's worker path expects `ControlRelay.begin` and
`wait_command`, which are not methods on the current Runtime relay. Runtime 1.1
currently exposes session transcript/SSE events and a separate Project CAS
mutation API, but no Luc draft/confirmation, replay-idempotency, reconnect, or
Agent-continuation bridge. Runtime 1.1 therefore is **not ready** to consume
these semantics.
