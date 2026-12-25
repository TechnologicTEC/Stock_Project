"""A pytest plugin that plants one fault in memory: hook_faults.py names it in HOOK_FAULT, and the module it is in is loaded with that
text changed. No file is changed. It imports nothing of the project, so that it is in place before anything of the lab is loaded.

HOOK_FAULT is a file of JSON: [[the module's path from the working copy's top, the text, what is put in its place], ...].
A text that is not in its module exactly once stops the run: a fault that was never planted would read as one nobody caught."""
from __future__ import annotations

import json
import os
from importlib.machinery import SourceFileLoader
from pathlib import Path

_WANTED: dict[str, list] = {}
if os.environ.get("HOOK_FAULT"):
    for _module, _old, _new in json.loads(Path(os.environ["HOOK_FAULT"]).read_text(encoding="utf-8")):
        _WANTED.setdefault(str(Path.cwd() / _module).lower(), []).append((_old, _new))
_PLANTED: set[str] = set()
_as_it_was = SourceFileLoader.get_code


def _get_code(self, fullname):
    path = str(Path(self.get_filename(fullname))).lower()
    if path not in _WANTED:
        return _as_it_was(self, fullname)
    text = Path(self.path).read_text(encoding="utf-8")
    for old, new in _WANTED[path]:
        if text.count(old) != 1:
            raise RuntimeError(f"HOOK_FAULT: the text is {text.count(old)} times in {self.path}, not once: {old[:80]!r}")
        text = text.replace(old, new)
    _PLANTED.add(path)
    return compile(text, self.path, "exec", dont_inherit=True)


SourceFileLoader.get_code = _get_code


def pytest_sessionfinish(session, exitstatus):
    left = set(_WANTED) - _PLANTED
    if left:
        raise RuntimeError(f"HOOK_FAULT: never loaded, so never planted: {', '.join(sorted(left))}")
