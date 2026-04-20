#!/usr/bin/env python3
"""
Domain List Community Web Browser - MVP

A Flask web app for browsing and searching v2fly/domain-list-community geosite data.
"""

import os
import re
import sys
from pathlib import Path
from dataclasses import dataclass, field

# Add parent directory to path so we can import domainlist.py
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from domainlist import parse_geosite_file, find_data_dir

from flask import Flask, render_template, request, abort

# ─── Description Generator ──────────────────────────────────────────────────

def generate_description(name: str, parsed: dict) -> str:
    """Auto-generate a description for a geosite file using 3-layer cascade."""

    # Layer 1: Extract from first meaningful comment
    for comment in parsed["comments"]:
        text = comment.lstrip("# ").strip()
        if len(text) > 15 and not text.startswith(("http", "Reference", "DISCLAIMER", "---", "===", "dead", "Dead")):
            # Clean up common prefixes
            text = re.sub(
                r"^(This (file|list) (contains|includes) (domains of |all )?(the )?)",
                "", text, flags=re.IGNORECASE
            )
            text = re.sub(
                r"^(List of (all )?(the )?(domains )?(that |being |which |are )?)",
                "", text, flags=re.IGNORECASE
            )
            if text:
                return text[0].upper() + text[1:]

    # Layer 2: Derive from include list
    if parsed["includes"]:
        readable = [
            inc.replace("category-", "").replace("geolocation-", "geo:")
            for inc in parsed["includes"][:5]
        ]
        suffix = f" + {len(parsed['includes']) - 5} more" if len(parsed["includes"]) > 5 else ""
        return f"Aggregates {', '.join(readable)}{suffix}"

    # Layer 3: Derive from filename
    slug = name
    for prefix in ("category-", "geolocation-"):
        if slug.startswith(prefix):
            slug = slug[len(prefix):]
            break

    # Handle region suffixes
    slug = re.sub(r"-!(\w+)$", lambda m: f" (excluding {m.group(1).upper()})", slug)
    slug = re.sub(r"-(\w{2})$", lambda m: f" ({m.group(1).upper()})", slug)
    result = slug.replace("-", " ").strip()
    return result[0].upper() + result[1:] if result else name


# ─── Data Index ──────────────────────────────────────────────────────────────

@dataclass
class DataIndex:
    """In-memory index of all geosite data, built at startup."""
    data_dir: Path
    files: dict = field(default_factory=dict)           # name → parsed dict
    categories: list = field(default_factory=list)       # sorted category info dicts
    reverse_index: dict = field(default_factory=dict)    # name → list of files that include it
    descriptions: dict = field(default_factory=dict)     # name → description string
    stats: dict = field(default_factory=dict)

    def __post_init__(self):
        self._load()

    def _load(self):
        """Load and index all geosite files."""
        all_paths = sorted(f for f in self.data_dir.iterdir() if f.is_file())

        total_domains = 0
        total_includes = 0

        # Pass 1: Parse all files
        for fp in all_paths:
            name = fp.name
            parsed = parse_geosite_file(fp)
            entry_count = len(parsed["domains"]) + len(parsed["full"]) + len(parsed["regexp"])
            parsed["entry_count"] = entry_count
            parsed["name"] = name
            self.files[name] = parsed
            total_domains += entry_count
            total_includes += len(parsed["includes"])

        # Pass 2: Build reverse index
        for name, parsed in self.files.items():
            for inc in parsed["includes"]:
                self.reverse_index.setdefault(inc, []).append(name)

        # Pass 3: Generate descriptions
        for name, parsed in self.files.items():
            self.descriptions[name] = generate_description(name, parsed)

        # Pass 4: Build categories list
        for name, parsed in self.files.items():
            if name.startswith("category-") or name.startswith("geolocation-"):
                self.categories.append({
                    "name": name,
                    "description": self.descriptions[name],
                    "includes_count": len(parsed["includes"]),
                    "entry_count": parsed["entry_count"],
                })
        self.categories.sort(key=lambda c: c["name"])

        self.stats = {
            "total_files": len(self.files),
            "total_domains": total_domains,
            "total_includes": total_includes,
            "total_categories": len(self.categories),
        }

    def search(self, query: str, limit: int = 50) -> dict:
        """Search across file names and domain content."""
        q = query.lower().strip()
        if not q:
            return {"file_matches": [], "content_matches": []}

        file_matches = []
        content_matches = []

        for name, parsed in self.files.items():
            # Filename match
            if q in name.lower():
                file_matches.append({
                    "name": name,
                    "description": self.descriptions[name],
                    "is_category": name.startswith("category-") or name.startswith("geolocation-"),
                })

            # Content match
            matched_lines = []
            for d in parsed["domains"] + parsed["full"]:
                if q in d.lower():
                    matched_lines.append(d)
            if matched_lines:
                content_matches.append({
                    "name": name,
                    "description": self.descriptions[name],
                    "matches": matched_lines[:5],
                    "total": len(matched_lines),
                })

        # Sort: categories first, then alphabetically
        file_matches.sort(key=lambda x: (not x["is_category"], x["name"]))
        content_matches.sort(key=lambda x: (-x["total"], x["name"]))

        return {
            "file_matches": file_matches[:limit],
            "content_matches": content_matches[:limit],
        }


# ─── Flask App ───────────────────────────────────────────────────────────────

app = Flask(__name__)

# Determine data directory
_data_dir = Path(__file__).resolve().parent.parent / "data"
if not _data_dir.is_dir():
    _data_dir = find_data_dir()

print(f"Loading geosite data from {_data_dir} ...")
idx = DataIndex(data_dir=_data_dir)
print(f"Loaded {idx.stats['total_files']} files, {idx.stats['total_domains']} domains, {idx.stats['total_categories']} categories")


@app.route("/")
def index():
    """Home page: category card grid."""
    return render_template(
        "index.html",
        categories=idx.categories,
        stats=idx.stats,
    )


@app.route("/geosite/<name>")
def geosite_detail(name: str):
    """Detail view for a single geosite file."""
    if name not in idx.files:
        abort(404)

    parsed = idx.files[name]
    included_by = sorted(idx.reverse_index.get(name, []))
    description = idx.descriptions[name]

    return render_template(
        "geosite.html",
        name=name,
        parsed=parsed,
        description=description,
        included_by=included_by,
        stats=idx.stats,
    )


@app.route("/search")
def search():
    """Search results page."""
    query = request.args.get("q", "").strip()
    results = idx.search(query) if query else {"file_matches": [], "content_matches": []}

    return render_template(
        "search.html",
        query=query,
        results=results,
        stats=idx.stats,
    )


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=8765)
