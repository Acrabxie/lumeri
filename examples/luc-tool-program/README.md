# A tool program

`get_timeline` as a program a layer brings to Lumeri's timeline inspector
(`lumeri.timeline-inspector`, capability `timeline.inspect`). Lumeri runs it
in its code sandbox for each call and speaks `lumeri.tool.program/v1` with it
([docs/luc/tool-programs.md](../../docs/luc/tool-programs.md)): it asks the
Runtime for the timeline and answers with it, as Lumeri's own tool does.

```sh
scripts/build_tool_program.sh
```

builds it (Rust, one dependency, `serde_json`) to the place
`tests/test_luc_tool_program.py` looks for it, which then lays it on the
inspector and has a real Worker's agent call it.
