from __future__ import annotations

import argparse
import importlib
import importlib.abc
import importlib.machinery
import importlib.util
import runpy
import sys

import lumeri_script
import lumeri_script.runtime  # noqa: F401
from lumeri.legacy_names import LEGACY_IMPORT_NAMES


class _LegacyImportAliasLoader(importlib.abc.Loader):
    """Return the canonical module object for legacy dotted imports."""

    def __init__(self, canonical_name: str) -> None:
        self.canonical_name = canonical_name
        self._saved_attrs: tuple[object, object, object] | None = None

    def create_module(self, spec: importlib.machinery.ModuleSpec):  # type: ignore[override]
        module = importlib.import_module(self.canonical_name)
        self._saved_attrs = (
            getattr(module, "__spec__", None),
            getattr(module, "__loader__", None),
            getattr(module, "__package__", None),
        )
        return module

    def exec_module(self, module) -> None:
        if self._saved_attrs is not None:
            module.__spec__, module.__loader__, module.__package__ = self._saved_attrs


class _LegacyImportAliasFinder(importlib.abc.MetaPathFinder):
    """Redirect legacy dotted script imports (e.g. ``lumerai.runtime``) to canonical modules."""

    def find_spec(self, fullname: str, path=None, target=None):  # type: ignore[override]
        for old_root, new_root in LEGACY_IMPORT_NAMES.items():
            prefix = f"{old_root}."
            if fullname.startswith(prefix):
                canonical_name = new_root + fullname[len(old_root) :]
                canonical_spec = importlib.util.find_spec(canonical_name)
                if canonical_spec is None:
                    return None
                return importlib.machinery.ModuleSpec(
                    fullname,
                    _LegacyImportAliasLoader(canonical_name),
                    is_package=canonical_spec.submodule_search_locations is not None,
                )
        return None


def _install_legacy_import_aliases() -> None:
    if not any(isinstance(finder, _LegacyImportAliasFinder) for finder in sys.meta_path):
        sys.meta_path.insert(0, _LegacyImportAliasFinder())
    for old_root, new_root in LEGACY_IMPORT_NAMES.items():
        root_module = importlib.import_module(new_root)
        sys.modules.setdefault(old_root, root_module)
        prefix = f"{new_root}."
        for mod_name, mod_obj in list(sys.modules.items()):
            if mod_name.startswith(prefix):
                sys.modules.setdefault(old_root + mod_name[len(new_root) :], mod_obj)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("script_path")
    args = parser.parse_args(argv)

    patch_output = sys.stdout
    sys.stdout = sys.stderr
    lumeri_script.configure_runtime(patch_output=patch_output, script_path=args.script_path)
    # Scripts written before the rename import the runtime or its submodules by their old name.
    _install_legacy_import_aliases()
    runpy.run_path(args.script_path, run_name="__main__")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
