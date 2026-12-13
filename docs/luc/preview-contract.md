# Luc preview event contract

This source candidate now has a canonical preview producer at
luc_preview.py (1.1 source). A preview is an ephemeral UI projection: it
does not call a Project mutation API, change Project revision, or create edit
history.

Each validated event contains the preview and interaction IDs, Project and
target IDs, the base Project revision, an action, and a canonical primitive
payload. The create action starts a preview; replace updates the current
preview for the same Project/target; clear removes it after a normal close;
invalidate removes it when the target becomes stale. A duplicate draft payload
is idempotent and does not append another event. The producer changes its local
active state only after the event callback accepts the append.

Runtime11LucAdapter uses the current Runtime ToolContext, reads the session
revision through WorkerApplication.session, and appends
luc_interaction_preview to the existing WorkerApplication.record_agent_event
path. The Session event stream is served by
GET /sessions/{session_id}/events. Preview publication is fenced to the same
Runtime Session, Project, target, and base revision.

The main-workspace browser consumer is not in this candidate. A concurrently
owned Luc integration staging tree contains the relevant static/v3 UI work;
this closeout leaves it untouched. The producer and contract test prove a
source-level Runtime event append only. They do not prove that a browser
receives, renders, clears, or restores a preview after reconnect.
