# Documentary editor

A sample Luc that stands in for Lumeri's agent (`lumeri.agent/v1`). It is one
text file, `AGENT.md`: the instructions the creator's turns are answered under
while this Luc is switched on. Lumeri keeps the loop, the tools, the model the
account chose, the budget and a short frame of rules written before this text.

It asks for one permission, `agent.replace`, which is granted only to a Luc
Lumeri has reviewed. To try it:

1. Pack it: `python scripts/luc_cli.py pack examples/luc-agent/documentary-editor documentary-editor.luc`
2. Ask what it declares: `python scripts/luc_cli.py permissions documentary-editor.luc`.
   Without a review it answers `E_LUC_REVIEW_REQUIRED`.
3. Send the packed file to Lumeri for review. What comes back is a receipt for
   that exact file; changed bytes need a review of their own.
4. Put both in `~/.lumeri/lucs`: `documentary-editor.luc` and, beside it,
   `documentary-editor.luc.review`. The next start uses it.

To go back to Lumeri's own agent, set its line in the `[luc]` table of
`~/.lumeri/config.toml` to `false`, or take the file out of the folder.

The whole list of what a Luc may declare is `docs/luc/permissions.md`; this
kind of Luc is `docs/luc/agent.md`.
