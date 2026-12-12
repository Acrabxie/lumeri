//! `get_timeline` as a program a layer brings to `lumeri.timeline-inspector`.
//!
//! Lumeri starts it in its code sandbox for one call of `timeline.inspect` and
//! speaks `lumeri.tool.program/v1` with it, one JSON line each way
//! (docs/luc/tool-programs.md). It reads the call, asks the Runtime for the
//! timeline, and answers with it, as Lumeri's own tool does. It can reach
//! nothing else: no file, no network, no environment.

use std::io::{self, BufRead, Write};

use serde_json::{Value, json};

fn send(out: &mut impl Write, value: &Value) -> io::Result<()> {
    serde_json::to_writer(&mut *out, value)?;
    out.write_all(b"\n")?;
    out.flush()
}

/// The next line from the Runtime, or `Null` when there is none or it is not JSON:
/// the program then ends, and the Runtime's own tool answers the call.
fn receive(lines: &mut impl Iterator<Item = io::Result<String>>) -> Value {
    match lines.next() {
        Some(Ok(line)) => serde_json::from_str(&line).unwrap_or(Value::Null),
        _ => Value::Null,
    }
}

/// What to answer a call: the host call to make, or the refusal.
fn first_answer(call: &Value) -> Option<Value> {
    if call["v"] != 1 || call["kind"] != "call" {
        return None;
    }
    let no_arguments = call["arguments"].as_object().is_some_and(|arguments| arguments.is_empty());
    Some(if call["tool"] == "get_timeline" && no_arguments {
        json!({"v": 1, "kind": "host", "method": "read_timeline", "args": {}})
    } else {
        json!({"v": 1, "kind": "refused", "code": "arguments_invalid",
               "message": "get_timeline takes no arguments"})
    })
}

/// The answer once the Runtime has said what the timeline is.
fn last_answer(reply: &Value) -> Option<Value> {
    if reply["v"] != 1 || reply["kind"] != "host_result" {
        return None;
    }
    Some(if reply["ok"] == true {
        json!({"v": 1, "kind": "result", "model": reply["value"]})
    } else {
        json!({"v": 1, "kind": "refused", "code": reply["error"]["code"], "message": reply["error"]["message"]})
    })
}

fn main() -> io::Result<()> {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines();
    let mut out = io::stdout().lock();
    let Some(answer) = first_answer(&receive(&mut lines)) else { return Ok(()) };
    let asked = answer["kind"] == "host";
    send(&mut out, &answer)?;
    if asked {
        if let Some(answer) = last_answer(&receive(&mut lines)) {
            send(&mut out, &answer)?;
        }
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn it_asks_for_the_timeline_and_answers_with_it() {
        let call = json!({"v": 1, "kind": "call", "tool": "get_timeline", "arguments": {}});
        assert_eq!(first_answer(&call).unwrap()["method"], "read_timeline");
        let timeline = json!({"project_revision": 2, "timeline": {}, "can_undo": false, "can_redo": false});
        let reply = json!({"v": 1, "kind": "host_result", "ok": true, "value": timeline});
        assert_eq!(last_answer(&reply).unwrap(), json!({"v": 1, "kind": "result", "model": timeline}));
    }

    #[test]
    fn it_passes_on_what_the_runtime_refused_and_refuses_arguments() {
        let reply = json!({"v": 1, "kind": "host_result", "ok": false,
                           "error": {"code": "E_LUC_API_PERMISSION", "message": "no"}});
        assert_eq!(last_answer(&reply).unwrap()["code"], "E_LUC_API_PERMISSION");
        let call = json!({"v": 1, "kind": "call", "tool": "get_timeline", "arguments": {"x": 1}});
        assert_eq!(first_answer(&call).unwrap()["code"], "arguments_invalid");
        assert!(first_answer(&json!("garbled")).is_none());
    }
}
