"""Pytest helpers to load numeric-prefixed lab modules cleanly."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

REPO_ROOT = Path(__file__).resolve().parent.parent


def load_lab_module(relative_path: str) -> ModuleType:
    file_path = REPO_ROOT / relative_path
    mod_name = relative_path.replace("/", "_").replace(".py", "")
    spec = importlib.util.spec_from_file_location(mod_name, file_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = module
    spec.loader.exec_module(module)
    return module
