# Quanta

English | [简体中文](README.zh-CN.md)

> **Frozen (December 2026).** Lumeri Quanta is frozen: no new features, and the
> `.qua` format stays at version 4. What Quanta set out to do (content that plays
> over time, waits for the viewer and branches) can now be done in plain HTML, so a
> separate format no longer earns its place. The specification and samples stay
> here under CC0, and the code stays here under the repository's license.

Lumeri Quanta is the next-gen PPT: a presentation that plays, waits for the
viewer, branches and remembers what they chose. A Quanta work is one `.qua` file.

| Path | What it is | License |
|---|---|---|
| [`format/SPEC.md`](format/SPEC.md) | The `.qua` file format, version 4 | CC0 1.0 |
| [`format/examples/`](format/examples/) | Four sample files that pass Lumeri's checker | CC0 1.0 |

You can build a reader, writer, player or converter for `.qua` from the
specification alone. Quanta's layout engine is already in
[`lumeri/quanta/`](../lumeri/quanta/) and the canvas renderer, LumenFrame, in
[`lumenframe/`](../lumenframe/). With the freeze, the v4 reader, players and editor
will not be added to this repository.

## License

Everything in [`format/`](format/) is dedicated to the public domain under
[CC0 1.0](format/LICENSE). Use it in any product, under any license, without asking
and without attribution.

Everything else in this repository, including Quanta's code, is under the
repository's [MITNC-1.0 license](../LICENSE).

Product page: [quanta.lumeri.io](https://quanta.lumeri.io/)
