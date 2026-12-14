# Clip Nudge

A sample Luc that is not one of Lumeri's own. It brings one Panel: a list of
the clips on the timeline, each with two buttons that move it a second earlier
or later.

It is here to be copied. Everything it may do is in `manifest.json`:

| It declares | Which lets it |
| --- | --- |
| protocol `lumeri.panel/v2` | show a Panel of its own in the editor |
| permission `ui.mount` | be shown at all |
| permission `project.read`, API `project.view` | read the timeline |
| permission `project.write`, API `timeline.edit` | change the timeline |
| editable: `timeline_clip` / `clip.placement` / `timeline` | move a clip, and nothing else |

The Host holds it to that. Its page runs in a sandboxed frame with no network;
the only way out is `lumeri.call(...)`, and a call the manifest does not
declare never leaves the frame. `timeline.edit` can also delete or split, but
this Luc's boundary covers placement only, so those are refused
(`E_LUC_EDIT_BOUNDARY`). The full list of what a Luc may declare is
`docs/luc/permissions.md`.

## Put it on your machine

    python scripts/luc_cli.py pack examples/luc-panel/clip-nudge clip-nudge.luc
    python scripts/luc_cli.py permissions clip-nudge.luc     # what it asks for
    mkdir -p ~/.lumeri/lucs && cp clip-nudge.luc ~/.lumeri/lucs/

Start Lumeri again. The Panel shows itself the first time; after that it is
where you put it. It has a line in `~/.lumeri/config.toml`:

    [luc]
    "com.example.clip-nudge" = true

Set it to `false` to switch the Luc off, or take the file out of
`~/.lumeri/lucs` to remove it. A changed Luc needs a new `identity.version`.
