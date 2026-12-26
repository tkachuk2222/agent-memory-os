"""Bounded evidence map. Never execute the target project or export arbitrary names."""

import os
import re
import stat
from collections import Counter, deque
from datetime import datetime, timezone
from itertools import islice
from pathlib import Path


_MAX_ENTRIES = 12_000
_MAX_DEPTH = 8
_LOG_BYTES = 16_384
_HIDDEN = {".agents", ".claude", ".codex", ".github", ".cursor"}
_SKIP = {
    "node_modules", "vendor", "__pycache__", "build", "dist", "target",
    "coverage", "venv", "secrets", "credentials", "private",
}
_MANIFESTS = {
    "package.json", "pyproject.toml", "requirements.txt", "go.mod", "cargo.toml",
    "pom.xml", "build.gradle", "build.gradle.kts", "gemfile", "composer.json",
    "dockerfile", "compose.yaml", "docker-compose.yml", "makefile", "pubspec.yaml",
}
_CODE = {
    ".ts", ".tsx", ".js", ".jsx", ".mjs", ".py", ".go", ".rs", ".rb", ".java",
    ".kt", ".cs", ".cpp", ".c", ".php", ".swift", ".dart", ".vue", ".sql",
}
_GUIDES = {"agents.md", "agents.override.md", "claude.md", "skill.md", "copilot-instructions.md"}
_DOCS = {"readme.md", "vision.md", "roadmap.md", "pricing.md", "architecture.md", "changelog.md"}


def _kind(path: Path) -> int:
    """Return zero for links, Windows junctions and other reparse points."""
    info = path.lstat()
    if getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        return 0
    return stat.S_IFMT(info.st_mode)


def _history(root: Path) -> list[str]:
    # A reflog also records checkouts and resets. Dates here describe local
    # movements, never authorship. Avoid invoking Git with project-controlled config.
    logs = root / ".git" / "logs"
    head = logs / "HEAD"
    try:
        if _kind(logs.parent) != stat.S_IFDIR or _kind(logs) != stat.S_IFDIR:
            return []
        if _kind(head) != stat.S_IFREG:
            return []
        with head.open("rb") as stream:
            size = stream.seek(0, os.SEEK_END)
            stream.seek(max(0, size - _LOG_BYTES))
            lines = stream.read(_LOG_BYTES).split(b"\n")
    except OSError:
        return []

    recent = []
    for line in reversed(lines[1:] if size > _LOG_BYTES else lines):
        metadata, separator, _ = line.partition(b"\t")
        # Only a validated date and abbreviated object ID may leave this function.
        match = re.fullmatch(rb"[a-f0-9]{40,64} ([a-f0-9]{40}|[a-f0-9]{64}) .+ ([0-9]{1,10}) [+-][0-9]{4}", metadata)
        if separator and match:
            try:
                date = datetime.fromtimestamp(int(match[2]), timezone.utc).date()
            except (ValueError, OSError, OverflowError):
                continue
            recent.append(f"- {date} UTC · `{match[1][:12].decode('ascii')}`")
            if len(recent) == 5:
                break
    return recent


def _indicator(path: Path) -> str | None:
    """Return only labels from a closed vocabulary, even for hostile filenames."""
    name = path.name.lower()
    suffix = path.suffix.lower()
    if name in _GUIDES:
        return f"Agent guidance · {name}"
    if name in _MANIFESTS:
        return f"Build and dependencies · {name}"
    if name in _DOCS:
        return f"Documentation · {name}"
    if suffix in {".md", ".mdx", ".rst", ".adoc"}:
        folders = {part.lower() for part in path.parts[:-1]}
        if folders & {"adr", "adrs", "decisions"} or name.startswith("adr-"):
            return "Documentation · decision records"
        if folders & {"experiments", "research", "benchmarks"}:
            return "Documentation · research and experiments"
        return "Documentation · other"
    if path.parts[:2] == (".github", "workflows") and suffix in {".yaml", ".yml"}:
        return "Automation · GitHub Actions"
    if suffix in _CODE:
        return f"Source · {suffix}"
    return None


def render_inventory(root: Path) -> str:
    """Summarize likely evidence without copying source, arbitrary paths or Git prose."""
    if _kind(root) != stat.S_IFDIR:
        raise ValueError("Inventory requires a real project directory")
    counts: Counter[str] = Counter()
    queue = deque([Path()])
    remaining = _MAX_ENTRIES
    limited = False
    while queue and remaining:
        folder = queue.popleft()
        try:
            with os.scandir(root / folder) as entries:
                names = list(islice((entry.name for entry in entries), remaining + 1))
        except OSError:
            limited = True
            continue
        if len(names) > remaining:
            # Do not publish a filesystem-order-dependent sample of one directory.
            limited = True
            break
        remaining -= len(names)
        for name in sorted(names):
            key = name.lower()
            path = folder / name
            if key in _SKIP or (key.startswith(".") and key not in _HIDDEN):
                continue
            if path.as_posix().lower() == "docs/memory":
                continue
            if folder.name.lower() == "skills" and key.startswith("memory-"):
                continue
            try:
                kind = _kind(root / path)
            except OSError:
                limited = True
                continue
            if kind == stat.S_IFDIR:
                if len(path.parts) < _MAX_DEPTH:
                    queue.append(path)
                else:
                    limited = True
            elif kind == stat.S_IFREG and (label := _indicator(path)):
                counts[label] += 1

    lines = [
        "# Initial evidence map", "",
        "Use these filename counts to choose what to read. Verify behavior in the source and tests.",
        "This snapshot skips dependencies, generated memory, links and most hidden directories.",
        "Names are grouped by lowercase spelling. Counts include matching files outside version control.", "",
    ]
    if limited or queue:
        lines += ["**Partial scan.** A size, depth or access limit was reached.", ""]
    lines += [f"- {label} ({count})" for label, count in sorted(counts.items())] or [
        "No recognized project indicators found."
    ]
    lines += [
        "", "## Recent local Git history", "",
        "Up to five HEAD updates, newest first. A checkout or reset can also produce an entry.", "",
    ]
    lines += _history(root) or ["No readable local HEAD log. Check history separately if available."]
    return "\n".join(lines) + "\n"
