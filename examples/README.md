# Examples

Sample Lucs that the Luc reference in [docs/luc](../docs/luc/README.md) points
to. Every name, author and data file here is made up (`com.example.*`).

| Example | What it shows |
| --- | --- |
| [luc-panel/clip-nudge](luc-panel/clip-nudge) | A Panel of its own that lists the timeline's clips and moves one |
| [luc-agent/documentary-editor](luc-agent/documentary-editor) | A Luc that stands in for Lumeri's agent with its own instructions |
| [luc-cloud/example.library](luc-cloud/example.library) | A point library on the common `.luc` envelope |
| [luc-cloud/example.skill-workflow](luc-cloud/example.skill-workflow) | A Skill and a Workflow packed as one Luc |
| [luc-tool-program](luc-tool-program) | A compiled tool program (Rust, one dependency) for the timeline inspector |

Like the reference itself, these come from the Lumeri Video 1.1 source. The
engine in this repository is still the 1.0 line, so the commands the READMEs
use (`scripts/luc_cli.py`, `scripts/build_tool_program.sh`) and the tests they
name are in that source and not here.
