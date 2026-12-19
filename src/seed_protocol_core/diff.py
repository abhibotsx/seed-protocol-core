"""SeedDiff — compare two SEED files structurally.

Pure JSON diff. No engines, no networking.
"""

from __future__ import annotations

from typing import Any


class SeedDiff:
    """Compute and format the difference between two SEED dicts."""

    def __init__(
        self,
        left_data: dict[str, Any],
        right_data: dict[str, Any],
        left_name: str = "A",
        right_name: str = "B",
    ) -> None:
        self.left = left_data
        self.right = right_data
        self.left_name = left_name
        self.right_name = right_name
        self._changes: list[dict[str, Any]] = []
        self._compute()

    def _compute(self) -> None:
        self._changes = []
        self._diff(self.left, self.right, path="")

    def _diff(self, a: Any, b: Any, path: str) -> None:
        if type(a) is not type(b):
            self._changes.append({
                "path": path or "(root)",
                "type": "type_changed",
                "left": _summarize(a),
                "right": _summarize(b),
            })
            return

        if isinstance(a, dict):
            for key in sorted(set(a) | set(b)):
                child = f"{path}.{key}" if path else key
                if key not in a:
                    self._changes.append({
                        "path": child,
                        "type": "added",
                        "right": _summarize(b[key]),
                    })
                elif key not in b:
                    self._changes.append({
                        "path": child,
                        "type": "removed",
                        "left": _summarize(a[key]),
                    })
                else:
                    self._diff(a[key], b[key], child)
            return

        if isinstance(a, list):
            if a != b:
                only_left = [x for x in a if x not in b]
                only_right = [x for x in b if x not in a]
                if only_left or only_right:
                    change: dict[str, Any] = {
                        "path": path,
                        "type": "list_changed",
                    }
                    if only_left:
                        change["removed_items"] = only_left
                    if only_right:
                        change["added_items"] = only_right
                    self._changes.append(change)
            return

        if a != b:
            self._changes.append({
                "path": path or "(root)",
                "type": "value_changed",
                "left": a,
                "right": b,
            })

    @property
    def changes(self) -> list[dict[str, Any]]:
        return list(self._changes)

    @property
    def has_changes(self) -> bool:
        return len(self._changes) > 0

    @property
    def summary(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        for c in self._changes:
            counts[c["type"]] = counts.get(c["type"], 0) + 1
        return counts

    def to_dict(self) -> dict[str, Any]:
        return {
            "left_name": self.left_name,
            "right_name": self.right_name,
            "changes": self._changes,
            "summary": self.summary,
        }

    def format_text(self) -> str:
        if not self._changes:
            return f"Identical: {self.left_name} == {self.right_name}"

        lines = [
            f"Diff: {self.left_name} <-> {self.right_name}",
            f"  {len(self._changes)} difference(s)",
            "",
        ]
        for c in self._changes:
            path = c["path"]
            t = c["type"]
            if t == "added":
                lines.append(f"  + {path}: {c['right']}")
            elif t == "removed":
                lines.append(f"  - {path}: {c['left']}")
            elif t == "value_changed":
                lines.append(f"  ~ {path}: {c['left']} -> {c['right']}")
            elif t == "type_changed":
                lines.append(f"  ! {path} (type): {c['left']} -> {c['right']}")
            elif t == "list_changed":
                for item in c.get("removed_items", []):
                    lines.append(f"  - {path}[]: {_summarize(item)}")
                for item in c.get("added_items", []):
                    lines.append(f"  + {path}[]: {_summarize(item)}")
        return "\n".join(lines)


def _summarize(value: Any, max_len: int = 80) -> str:
    """Compact one-line summary of any JSON value."""
    if isinstance(value, dict):
        keys = list(value.keys())
        if len(keys) <= 3:
            return "{" + ", ".join(keys) + "}"
        return "{" + ", ".join(keys[:3]) + f", ... +{len(keys) - 3} more}}"
    if isinstance(value, list):
        if len(value) <= 3:
            return "[" + ", ".join(str(x) for x in value) + "]"
        return f"[{len(value)} items]"
    s = str(value)
    if len(s) > max_len:
        return s[:max_len - 3] + "..."
    return s
