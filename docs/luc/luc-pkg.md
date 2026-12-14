# Unified Luc Package Manager (`luc` / `iface:luc.pkg/v1`)

`lumeri_runtime/luc_pkg` and the standalone `bin/luc` (`luc`) CLI unify Lumeri environment management, Extension layer stacking, Base-preserving package authoring, reproducible `luc-env.json` recipes, and Luc Hub workflows under `lumeri.luc.cli` (`iface:luc.pkg/v1`).

## Entrypoints and Module Layout

- CLI wrapper: `bin/luc` -> `lumeri_runtime.luc_pkg.cli:main` (also exposed as `luc` in `pyproject.toml` and symlinked on `PATH`).
- Core environment and configuration: `paths.py`, `config_mgr.py`, `env.py`, `stack.py`, `recipe.py`, and the surgical `_local_profile_layers` boot hook in `official_luc.py` (1.1 source).
- Authoring workflow: `scaffold.py`, `diff_builder.py`, `author.py`.
- Hub and terminal UX: `auth_store.py`, `hub_client.py`, `output.py`, `cli.py`.
- Hub HTTP API additions (`iface:luc.hub-http/v1`): `GET /api/v1/lucs/<handle>/<name>`, `GET /api/v1/lucs/<handle>/<name>/<version>`, and `GET /api/v1/lucs/<handle>/<name>/<version>/download` in `hub_site.py` (1.1 source).

## Environment Resolution, `config.toml` Authority, and Safety Boundaries

1. **Path precedence (`paths.resolve_paths`)**: explicit flags (`--home`, `--data-root`, `--registry`, `--config`, `--hub`) override `LUMERI_*` environment variables, which override `[luc] cli.*` defaults in `~/.lumeri/config.toml` and Desktop App 1.1 data-root discovery, falling back to `<home>/data/products/<product>` and `<home>/lucs/`.
2. **Global CLI flags (`--json`, `--no-color`, `--home`, `--hub`, `--token`, `--platform`) and version**: accepted before or after any subcommand; `--version`, `-v`, or `luc version` prints `luc 1.0.0`, `--json` returns `{ok: true|false}` envelopes, `NO_COLOR=1` / `[luc] cli.color = "never"` strips ANSI escape sequences, and unknown verbs emit `Did you mean ...?` suggestions (`E_LUC_CLI_ARGS`, exit 2).
3. **Config-driven Luc state (`config_mgr.py`)**: `~/.lumeri/config.toml` `[luc]` stores CLI defaults (`cli.hub`, `cli.product`, `cli.platform`, `cli.color`, `cli.data_root`, `cli.registry`), per-package enabled switches, ordered layer stacks (`layers."<base>" = [...]`), and per-Base safe mode (`safe_mode."<base>" = "on"`). Surgical TOML updates preserve unrelated tables, comments, and read-only Lumeri keys (`runtime.url`, `cli.trusted_folders`, `model.active_profile`) under the 64 KiB cap; manual edits reconcile bidirectionally into `LocalRegistry` and `LayerProfileStore` via `luc config sync|apply`, `luc config edit`, CLI reads, and worker boot.
4. **Reserved and interface gates**: `install`, `build-ext`, `publish`, `apply_layer_stack`, and `reconcile_config_to_environment` enforce `RESERVED_NAMESPACE` (`lumeri.*`), `reserved_reason`, `layer_may_patch` (for `lumeri.workspace`), `interface_reason` (`lumeri-only` rejection), reviewed permissions (`REVIEWED_PERMISSIONS`), and hash-pinned `ReauthorizationRequired` consent checks (`--authorized-hash`).
5. **Recoverable uninstall**: `uninstall` refuses Official modules/Lucs cleanly (`OfficialUninstallError`), cleans orphaned layer profiles when a parent Base is already absent, removes corresponding `[luc]` entries, and moves user `.luc` and `.luc.review` files into `<home>/lucs-removed/<UTC-ts>/`.

## Core CLI Workflows

- **Environment (`npm`-style aliases supported)**: `luc list` (`ls`), `luc info|view|show|inspect <target>`, `luc install|i|add [targets...] [-S|--save]`, bare `luc install` (applies `./luc-env.json`), `luc uninstall|rm|remove|un|r <ids...> [-S|--save]`, `luc update|up`, `luc outdated`, `luc enable|disable <id>`, `luc doctor` (`status`), `luc reset <id>`.
- **Configuration**: `luc config` (`c`) subcommands `list|ls`, `get`, `set` (`<key> <val>` or `<key>=<val>`), `delete|unset|rm`, `path`, `edit`, `sync|apply`; plus top-level shortcuts `luc get <key>` and `luc set <key> [value]`.
- **Layering**: `luc layers|tree [base_id]`, `luc attach|use <base_id> <ext>`, `luc move|reorder <base_id> <ext>`, `luc detach <base_id> <ext>`, `luc activate <base_id>`, `luc rollback|redo <base_id>`, `luc safe-mode <base_id> on|off`.
- **Authoring**: `luc init <dir> --kind <template>`, `luc checkout|fork <base_id> <dir>`, `luc diff <dir>`, `luc build-ext <dir> [--apply]`, `luc rebase <ext>`.
- **Validation**: `luc pack <dir>`, `luc verify <target>`, `luc conform <target>`, `luc permissions [target]`.
- **Recipes**: `luc env init|export|diff|apply|status`.
- **Luc Hub**: `luc login [--token <tok> | --dev-account <name>]`, `luc logout`, `luc whoami`, `luc search|s|find [query]`, `luc publish <path>`.

Credentials persist in `hub-auth.json` (`0600`, `--dev-account` restricted to loopback origins) and remote installs enforce HTTPS-or-loopback, no redirects, `<=64 MiB` download cap, SHA-256 verification, and `hub-installed.json` provenance tracking.
