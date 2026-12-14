# A module program

Acrab, 2026-12-05: Lumeri's Lucs come in two classes. A class-1 module a
creator replaces or layers with no review. A class-2 module (`reviewed`) a
creator only reads, or replaces whole, and the replacement needs Lumeri's
review. No layer lies on a class-2 module, reviewed or not
([interfaces.md](interfaces.md), rule 6).

A module program is that whole replacement. A Luc brings a program that
answers for one class-2 module in place of Lumeri's own code. It runs only
while Lumeri's review of the Luc's exact bytes grants `module.replace`, and
Lumeri's own code answers again whenever the program breaks.

A module takes a program only where its call site asks for one (its seam).
The seams wired today:

| Module | What the program answers for |
| --- | --- |
| `lumeri.timeline.document` | The timeline's editing: the timeline each edit leaves. |
| `lumeri.project.document` | A new Project's starting document: the timeline it starts with. |

The agent core's class-2 modules are replaced the same way, by programs of
their own protocols: the agent's instructions and policy
([agent.md](agent.md)), its loop ([agent-loop.md](agent-loop.md)), and the six
parts of its turn, the toolbox and `use_skill` among them
([agent-parts.md](agent-parts.md)).

Every other class-2 module is still held by Lumeri's own declaration (end
state `official-only`) until its seam is built and proven: the media,
Project and Session stores, the Project's files, the Lumenframe 2 renderer,
the Quanta v4 player, and the LF2 boundary, Quanta, point library, document
tool and composition documents.

## The Luc

A capability of protocol `lumeri.module.program/v1` names the program and the
module it replaces:

```json
{
  "id": "module-program.magnetic", "protocol": "lumeri.module.program/v1",
  "surface": "module-program", "name": "magnetic-timeline",
  "module": "lumeri.timeline.document",
  "title": {"en": "Magnetic timeline", "zh-CN": "磁吸时间线"},
  "description": "Edits close their own gaps.",
  "executable": "bin/timeline", "platforms": ["darwin-arm64"]
}
```

- `module` is one of the seams above. Any other module is refused when the
  Luc loads.
- The Luc asks for `module.replace`, which Lumeri's review of its exact bytes
  grants. Without the review it is refused (`E_LUC_REVIEW_REQUIRED`).
- A Luc brings one program per module (`E_LUC_MODULE_CONFLICT`). With two Lucs
  bringing one for the same module, neither runs and the original answers.
- `executable` and `platforms` are as for an agent loop
  ([agent-loop.md](agent-loop.md)): a file of the Luc, at most 16 MiB,
  written under the data folder by its hash and checked every time it starts.
  On another system, or one without a sandbox, the original answers.
- The Official Lucs `official_luc/timeline-document` and
  `official_luc/project-document` stay as the originals' declarations. Each is
  what a reviewed Luc replaces, and the original answers whenever no reviewed
  Luc does.

## How it runs

The program runs in the agent loop's sandbox (no network, no files, no
environment), one process per call, and is asked once, as a tool program is
([tool-programs.md](tool-programs.md)). It answers within 10 seconds, on one
line.

### The timeline's editing

The editor's `POST /sessions/{id}/timeline/patch` and the agent's timeline
tools both make one edit a patch. The patch is checked by the original's
rules first (`validate_patch`). A patch the original refuses is refused the
same way (`timeline_patch_invalid`) and reaches no program.

The program is then asked for the edit, named by the patch's `op`:

```json
{"v": 1, "kind": "call", "tool": "trim_clip", "arguments": {
  "timeline": {"fps": 30, "width": 1920, "height": 1080, "tracks": [], "clips": [], "markers": [], "duration": 0.0},
  "patch": {"op": "trim_clip", "clip_id": "clip_a", "source_in": 0.0, "source_out": 2.0, "ripple": false}}}
```

It answers with the timeline the edit leaves:

```json
{"v": 1, "kind": "result", "model": {"fps": 30, "width": 1920, "height": 1080,
  "tracks": [], "clips": [], "markers": [], "duration": 0.0}}
```

or refuses the edit as the original would, saying why in at most 2000
characters:

```json
{"v": 1, "kind": "refused", "code": "timeline_patch_invalid", "message": "clip_a is locked"}
```

A refusal is the edit's own error: the creator hears it, nothing changes, and
it is not a break.

The timeline it answers with is held to the timeline Lumeri stores:

- plain JSON (no NaN or infinity) with its tracks, clips, markers and
  duration;
- each track, clip and marker in the form Lumeri stores it (a clip may keep
  fields beyond the ones Lumeri reads, as a stored clip does), within the
  timeline's bounds, each id used once, each clip on one of its tracks;
- tracks, clips and markers in the order Lumeri keeps them;
- the duration where its last clip ends;
- the settings as they were, except those `set_timeline_format` sets, which
  are the patch's.

What is stored is Lumeri's form of it (a whole number of seconds is kept as a
float). The rest of the document stays as it was.

The history stays Lumeri's. The Runtime pushes the timeline before the edit
onto undo itself, and `undo` and `redo` are never asked of a program: they
restore what the history kept. Recovering an edit after a crash reads its
intent from the patch, and never asks the program again.

A timeline too large to send on one line (4 MiB) is the original's to edit,
and that is not a break.

### A new Project's starting document

Lumeri's own creates a Project with no document: until something is written,
the Project reads as the envelope's default (a 1920 x 1080, 30 fps timeline
with one video and one audio track, and empty Quanta, composition and
storyboard).

When the editor creates a Project (`POST /projects`), the program is asked
once, before the Project is held for writing:

```json
{"v": 1, "kind": "call", "tool": "starting_document", "arguments": {}}
```

It answers with the document the Project starts with, for example a vertical
timeline at 60 fps with a music track and two markers:

```json
{"v": 1, "kind": "result", "model": {"schema": "gemia.project", "version": 1,
  "timeline": {"fps": 60, "width": 1080, "height": 1920, "duration": 0.0,
    "tracks": ["...V1, A1, and an A2 music track ducking under A1..."],
    "clips": [], "markers": [{"id": "m_hook", "time": 0, "label": "Hook"}]},
  "quanta": "...Lumeri's own default...", "lumenframe": "...Lumeri's own default...",
  "shotlist": "...Lumeri's own default..."}}
```

The document is held to what Lumeri keeps:

- the envelope's keys and no others (no history: nothing has happened yet),
  its schema and its version;
- a timeline in the form Lumeri stores, with a format `set_timeline_format`
  accepts (fps 1 to 240, width and height whole numbers from 16 to 16384),
  tracks and markers as for an edit, and no clips and no duration, since a new
  Project has no footage;
- Quanta, the composition and the storyboard exactly Lumeri's own default.
  Their own modules hold what they may contain, and the Runtime cannot check
  them yet, so only the timeline is a program's.

There is no refusal to give. The Runtime writes Lumeri's form of the answer as
the Project's `document.json`, before its descriptor, at revision 0, so every
reader of the Project sees the same document from then on, whatever Luc is
switched on later. A Project an import creates takes its document from its
package and never asks.

## When the program breaks

A program that cannot be placed or has changed, does not start, ends, answers
late or with more than a line, answers with anything but a result or the
module's own refusal, or answers with a timeline that is not one Lumeri
stores, is a break. The original then answers the same edit at once.

For a new Project's start, the Project is created as Lumeri's own creates
it, with no document.

For the rest of that start the original answers every call of that module.
The Session whose edit broke hears `luc.module_fell_back` once (`module:
"lumeri.timeline.document"`, `gate: "run"`, with the code: `E_LUC_MODULE_START`,
`E_LUC_MODULE_EXIT`, `E_LUC_MODULE_PROTOCOL`, `E_LUC_MODULE_RESULT`,
`E_LUC_MODULE_DEADLINE`, `E_LUC_MODULE_CHANGED`, `E_LUC_SANDBOX`); no
Session exists when a Project is created, so a starting document's break is
heard by none. Three breaks of the same bytes leave the Luc off for the module
at later starts until `luc_cli.py modules reset <module>`. `luc_cli.py modules`
shows whether the original or a Luc answers.

## What it does not cover

- The program is that of the Luc set the start has loaded. Until the editor
  or the agent first asks for a Luc, the original answers.
- The edit runs while the Project is held for writing, so a slow program (up
  to its 10 seconds) holds other writes to that Project until it answers. A
  starting document is asked before the Project is held, so it holds nothing.
- A starting document's program is asked even when the create is then refused
  (a name that is empty or too long); nothing is written.
- The Runtime checks the timeline an edit leaves against the timeline Lumeri
  stores, not against the edit: a program may edit in ways the original does
  not, and a timeline that is well formed but not what the creator meant is
  the program's answer.
- Only a module whose seam is wired takes a program. The others above still
  answer with Lumeri's own code.

## Held by

`test_luc_module_program.py` (1.1 source): Lumeri's own answer gives the same bytes
for every edit; a program decides each edit and Lumeri keeps the history;
undo and redo are never asked; whole seconds are stored as Lumeri stores
them; nineteen timelines that are not one Lumeri stores are breaks; the
settings stay but those `set_timeline_format` sets; a refusal with the edit's
own error is the creator's error and no break, any other refusal is a break;
a patch the original refuses and a broken document reach no program; a
timeline too large for one line is the original's. The load gate refuses a
module program without the review, one for a module with no seam, one with
no module, two for one module in one Luc, and one that asks for another
permission. With programs compiled for the machine and run in the sandbox: a
program answers in place of the original; one that exits, does not speak
JSON, refuses otherwise or empties the timeline hands the same edit to the
original; one that does not answer in time is a break. On a real Worker, the
editor's edit is the program's and undo stays Lumeri's; the program's refusal
is the edit's error; a program that breaks is said once, counted once, and
the original answers from then on.

For a new Project's start, the same file: Lumeri's own create writes no
document and reads as the default; Lumeri's default is itself a starting
document a program may give; a program's vertical timeline is kept in
Lumeri's form with the rest of the envelope Lumeri's own; twenty-five
documents Lumeri does not keep, a refusal and a malformed answer are breaks.
The load gate refuses such a program without the review. With programs
compiled for the machine and run in the sandbox: a program gives the starting
document; one that exits or does not speak JSON leaves Lumeri's own start. On
a real Worker, through `POST /projects`, the editor's new Project starts with
the program's document at revision 0; a Project an import creates asks no
program; a program that breaks is counted once and every new Project for the
rest of the start is Lumeri's own.
