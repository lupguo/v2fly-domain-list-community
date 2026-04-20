#!/usr/bin/env python3
"""
domainlist - A CLI tool for querying v2fly/domain-list-community geosite data.

Usage:
    domainlist --domain x.ai           # Find which geosite file(s) contain this domain
    domainlist --geosite xai           # Show contents of a geosite file
    domainlist --geosite openai -r     # Show contents with includes resolved recursively
    domainlist --search claude         # Fuzzy search across all files
    domainlist --tree openai           # Show include dependency tree
    domainlist --stats                 # Show data directory statistics
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path
from functools import lru_cache

# ─── Colors ───────────────────────────────────────────────────────────────────

class C:
    """ANSI color codes, auto-disabled when not a tty."""
    _enabled = sys.stdout.isatty()

    @staticmethod
    def _w(code: str, text: str) -> str:
        return f"{code}{text}\033[0m" if C._enabled else text

    @staticmethod
    def gray(t):   return C._w("\033[90m", t)
    @staticmethod
    def red(t):    return C._w("\033[91m", t)
    @staticmethod
    def green(t):  return C._w("\033[92m", t)
    @staticmethod
    def yellow(t): return C._w("\033[93m", t)
    @staticmethod
    def blue(t):   return C._w("\033[94m", t)
    @staticmethod
    def cyan(t):   return C._w("\033[96m", t)
    @staticmethod
    def bold(t):   return C._w("\033[1m", t)
    @staticmethod
    def dim(t):    return C._w("\033[2m", t)


# ─── Data Directory ───────────────────────────────────────────────────────────

def find_data_dir() -> Path:
    """Locate the data/ directory relative to this script or via env var."""
    if env := os.environ.get("DOMAINLIST_DATA"):
        p = Path(env)
        if p.is_dir():
            return p
    # relative to script
    script_dir = Path(__file__).resolve().parent
    candidates = [
        script_dir / "data",
        script_dir.parent / "data",
        Path.cwd() / "data",
    ]
    for c in candidates:
        if c.is_dir():
            return c
    print(C.red("✗ Cannot find data/ directory."))
    print(C.dim("  Set DOMAINLIST_DATA env var or run from the repo root."))
    sys.exit(1)


# ─── Parsing ──────────────────────────────────────────────────────────────────

def parse_geosite_file(filepath: Path) -> dict:
    """
    Parse a geosite data file and return structured info.
    Returns: {
        "includes": ["twitter", "xai"],
        "domains": ["grok.com", ...],
        "full": ["exact.domain.com", ...],
        "regexp": ["pattern", ...],
        "comments": ["# comment", ...],
        "raw_lines": [...]
    }
    """
    result = {
        "includes": [],
        "domains": [],
        "full": [],
        "regexp": [],
        "comments": [],
        "raw_lines": [],
    }
    if not filepath.exists():
        return result

    for line in filepath.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        result["raw_lines"].append(stripped)

        if not stripped or stripped.startswith("#"):
            if stripped:
                result["comments"].append(stripped)
            continue

        # Remove inline attributes like @ads @cn
        clean = re.split(r"\s+@", stripped)[0].strip()

        if clean.startswith("include:"):
            result["includes"].append(clean[len("include:"):])
        elif clean.startswith("full:"):
            result["full"].append(clean[len("full:"):])
        elif clean.startswith("regexp:"):
            result["regexp"].append(clean[len("regexp:"):])
        else:
            result["domains"].append(clean)

    return result


@lru_cache(maxsize=None)
def resolve_includes(name: str, data_dir: Path, _chain: tuple = ()) -> list[str]:
    """Recursively resolve all domains from a geosite file, following includes."""
    if name in _chain:
        return []  # circular reference guard
    filepath = data_dir / name
    if not filepath.exists():
        return []

    info = parse_geosite_file(filepath)
    domains = list(info["domains"]) + list(info["full"])

    for inc in info["includes"]:
        domains.extend(resolve_includes(inc, data_dir, _chain + (name,)))

    return domains


# ─── Commands ─────────────────────────────────────────────────────────────────

def cmd_geosite(args, data_dir: Path):
    """Show the contents of a geosite file."""
    name = args.geosite.lower().strip()
    filepath = data_dir / name
    if not filepath.exists():
        print(C.red(f"✗ Geosite file not found: {name}"))
        # suggest similar
        all_files = sorted(f.name for f in data_dir.iterdir() if f.is_file())
        suggestions = [f for f in all_files if name in f or f in name][:8]
        if suggestions:
            print(C.dim("  Did you mean:"))
            for s in suggestions:
                print(f"    {C.cyan(s)}")
        sys.exit(1)

    info = parse_geosite_file(filepath)

    if args.json:
        if args.resolve:
            all_domains = resolve_includes(name, data_dir)
            print(json.dumps({"file": name, "domains": sorted(set(all_domains))}, indent=2))
        else:
            print(json.dumps({
                "file": name,
                "includes": info["includes"],
                "domains": info["domains"],
                "full": info["full"],
                "regexp": info["regexp"],
            }, indent=2))
        return

    # Pretty print
    print(C.bold(f"📄 geosite:{name}"))
    print(C.dim(f"   {filepath}"))
    print()

    if info["includes"]:
        print(C.yellow("  ┌─ Includes:"))
        for inc in info["includes"]:
            inc_path = data_dir / inc
            marker = C.green("✓") if inc_path.exists() else C.red("✗")
            print(f"  │  {marker} include:{C.cyan(inc)}")
        print(C.yellow("  └─"))
        print()

    if info["domains"]:
        print(C.green(f"  Domains ({len(info['domains'])}):"))
        for d in info["domains"]:
            print(f"    {d}")
        print()

    if info["full"]:
        print(C.blue(f"  Full match ({len(info['full'])}):"))
        for d in info["full"]:
            print(f"    full:{d}")
        print()

    if info["regexp"]:
        print(C.yellow(f"  Regexp ({len(info['regexp'])}):"))
        for r in info["regexp"]:
            print(f"    regexp:{r}")
        print()

    if args.resolve:
        all_domains = sorted(set(resolve_includes(name, data_dir)))
        print(C.bold(f"  ── Resolved ({len(all_domains)} domains total) ──"))
        for d in all_domains:
            print(f"    {d}")
        print()

    # Summary line
    total = len(info["domains"]) + len(info["full"]) + len(info["regexp"])
    parts = []
    if info["includes"]:
        parts.append(f"{len(info['includes'])} includes")
    if info["domains"]:
        parts.append(f"{len(info['domains'])} domains")
    if info["full"]:
        parts.append(f"{len(info['full'])} full")
    if info["regexp"]:
        parts.append(f"{len(info['regexp'])} regexp")
    print(C.dim(f"  Total: {' / '.join(parts)}"))


def cmd_domain(args, data_dir: Path):
    """Find which geosite file(s) contain a given domain."""
    query = args.domain.lower().strip()
    results = []

    all_files = sorted(f for f in data_dir.iterdir() if f.is_file())

    for filepath in all_files:
        info = parse_geosite_file(filepath)
        match_type = None

        # Check exact domain entries (suffix match)
        for d in info["domains"]:
            if query == d or query.endswith("." + d):
                match_type = "domain"
                break

        # Check full match entries
        if not match_type:
            for d in info["full"]:
                if query == d:
                    match_type = "full"
                    break

        # Check regexp entries
        if not match_type:
            for pattern in info["regexp"]:
                try:
                    if re.search(pattern, query):
                        match_type = "regexp"
                        break
                except re.error:
                    pass

        if match_type:
            results.append({"file": filepath.name, "match_type": match_type})

    # Also find indirect matches through includes
    indirect = []
    if results:
        direct_files = {r["file"] for r in results}
        for filepath in all_files:
            if filepath.name in direct_files:
                continue
            info = parse_geosite_file(filepath)
            for inc in info["includes"]:
                if inc in direct_files:
                    indirect.append({
                        "file": filepath.name,
                        "match_type": "include",
                        "via": inc,
                    })

    if args.json:
        print(json.dumps({"query": query, "direct": results, "indirect": indirect}, indent=2))
        return

    if not results and not indirect:
        print(C.red(f"✗ No geosite file contains: {query}"))
        print(C.dim("  Try --search for fuzzy matching."))
        sys.exit(1)

    print(C.bold(f"🔍 Domain: {query}"))
    print()

    if results:
        print(C.green(f"  Direct matches ({len(results)}):"))
        for r in results:
            tag = C.dim(f"[{r['match_type']}]")
            print(f"    geosite:{C.cyan(r['file'])}  {tag}")
        print()

    if indirect:
        print(C.yellow(f"  Indirect matches via include ({len(indirect)}):"))
        for r in indirect:
            via = C.dim(f"(include:{r['via']})")
            print(f"    geosite:{C.cyan(r['file'])}  {via}")
        print()


def cmd_search(args, data_dir: Path):
    """Search for a keyword across all geosite files."""
    query = args.search.lower().strip()
    file_matches = []
    content_matches = []

    all_files = sorted(f for f in data_dir.iterdir() if f.is_file())

    for filepath in all_files:
        name = filepath.name
        # Match in filename
        if query in name:
            file_matches.append(name)

        # Match in file content
        info = parse_geosite_file(filepath)
        matched_lines = []
        for d in info["domains"] + info["full"]:
            if query in d.lower():
                matched_lines.append(d)
        if matched_lines:
            content_matches.append({"file": name, "lines": matched_lines})

    if args.json:
        print(json.dumps({
            "query": query,
            "file_matches": file_matches,
            "content_matches": content_matches,
        }, indent=2))
        return

    if not file_matches and not content_matches:
        print(C.red(f"✗ No results for: {query}"))
        sys.exit(1)

    print(C.bold(f"🔎 Search: {query}"))
    print()

    if file_matches:
        print(C.green(f"  File name matches ({len(file_matches)}):"))
        for f in file_matches:
            # Highlight the matched part
            highlighted = f.replace(query, C.yellow(query))
            print(f"    geosite:{highlighted}")
        print()

    if content_matches:
        print(C.blue(f"  Content matches ({len(content_matches)} files):"))
        for item in content_matches[:20]:
            print(f"    geosite:{C.cyan(item['file'])}")
            for line in item["lines"][:5]:
                highlighted = line.replace(query, C.yellow(query))
                print(f"      {highlighted}")
            if len(item["lines"]) > 5:
                print(C.dim(f"      ... +{len(item['lines']) - 5} more"))
        if len(content_matches) > 20:
            print(C.dim(f"  ... +{len(content_matches) - 20} more files"))
        print()


def cmd_tree(args, data_dir: Path):
    """Show the include dependency tree of a geosite file."""
    name = args.tree.lower().strip()
    filepath = data_dir / name
    if not filepath.exists():
        print(C.red(f"✗ Geosite file not found: {name}"))
        sys.exit(1)

    if args.json:
        def build_tree(n, visited=None):
            if visited is None:
                visited = set()
            if n in visited:
                return {"name": n, "circular": True}
            visited.add(n)
            info = parse_geosite_file(data_dir / n)
            node = {
                "name": n,
                "domains": len(info["domains"]) + len(info["full"]) + len(info["regexp"]),
                "children": [build_tree(inc, visited.copy()) for inc in info["includes"]],
            }
            return node
        print(json.dumps(build_tree(name), indent=2))
        return

    total_domains = [0]

    def print_tree(n: str, prefix: str = "", is_last: bool = True, visited: set = None):
        if visited is None:
            visited = set()

        connector = "└── " if is_last else "├── "
        fp = data_dir / n
        exists = fp.exists()

        if n in visited:
            print(f"{prefix}{connector}geosite:{C.red(n)} {C.dim('(circular)')}")
            return

        if not exists:
            print(f"{prefix}{connector}geosite:{C.red(n)} {C.dim('(missing)')}")
            return

        info = parse_geosite_file(fp)
        count = len(info["domains"]) + len(info["full"]) + len(info["regexp"])
        total_domains[0] += count
        count_str = C.dim(f"({count} entries)") if count else ""
        print(f"{prefix}{connector}geosite:{C.cyan(n)} {count_str}")

        visited.add(n)
        new_prefix = prefix + ("    " if is_last else "│   ")
        for i, inc in enumerate(info["includes"]):
            print_tree(inc, new_prefix, i == len(info["includes"]) - 1, visited.copy())

    print(C.bold(f"🌳 Include tree: geosite:{name}"))
    print()

    info = parse_geosite_file(filepath)
    count = len(info["domains"]) + len(info["full"]) + len(info["regexp"])
    total_domains[0] += count
    print(f"geosite:{C.cyan(name)} {C.dim(f'({count} entries)')}")
    for i, inc in enumerate(info["includes"]):
        print_tree(inc, "", i == len(info["includes"]) - 1, {name})

    print()
    resolved = resolve_includes(name, data_dir)
    print(C.dim(f"Total: {len(set(resolved))} unique domains across tree"))


def cmd_stats(args, data_dir: Path):
    """Show statistics about the data directory."""
    all_files = sorted(f for f in data_dir.iterdir() if f.is_file())
    total_files = len(all_files)
    total_domains = 0
    total_includes = 0
    categories = []
    biggest = []

    for filepath in all_files:
        info = parse_geosite_file(filepath)
        count = len(info["domains"]) + len(info["full"]) + len(info["regexp"])
        total_domains += count
        total_includes += len(info["includes"])
        if filepath.name.startswith("category-"):
            categories.append(filepath.name)
        biggest.append((filepath.name, count))

    biggest.sort(key=lambda x: -x[1])

    if args.json:
        print(json.dumps({
            "total_files": total_files,
            "total_domains": total_domains,
            "total_includes": total_includes,
            "categories": len(categories),
            "top_10": [{"file": n, "domains": c} for n, c in biggest[:10]],
        }, indent=2))
        return

    print(C.bold("📊 Data Directory Statistics"))
    print()
    print(f"  Files:      {C.cyan(str(total_files))}")
    print(f"  Domains:    {C.cyan(str(total_domains))}")
    print(f"  Includes:   {C.cyan(str(total_includes))}")
    print(f"  Categories: {C.cyan(str(len(categories)))}")
    print()
    print(C.bold("  Top 10 largest files:"))
    for i, (name, count) in enumerate(biggest[:10], 1):
        bar = "█" * min(count // 10, 40)
        print(f"    {i:>2}. {C.cyan(name):<35} {count:>5}  {C.green(bar)}")
    print()


# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        prog="domainlist",
        description="Query v2fly/domain-list-community geosite data.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  domainlist --domain x.ai             Find which geosite contains x.ai
  domainlist --domain chat.openai.com  Find which geosite contains this domain
  domainlist --geosite xai             Show xai geosite file contents
  domainlist --geosite openai -r       Show openai with all includes resolved
  domainlist --tree google             Show the include dependency tree
  domainlist --search claude           Fuzzy search across all files
  domainlist --stats                   Show data directory statistics
        """,
    )

    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("-d", "--domain", metavar="DOMAIN",
                       help="Find which geosite file(s) contain this domain")
    group.add_argument("-g", "--geosite", metavar="NAME",
                       help="Show contents of a geosite file")
    group.add_argument("-s", "--search", metavar="KEYWORD",
                       help="Search keyword across all geosite files")
    group.add_argument("-t", "--tree", metavar="NAME",
                       help="Show include dependency tree of a geosite file")
    group.add_argument("--stats", action="store_true",
                       help="Show data directory statistics")

    parser.add_argument("-r", "--resolve", action="store_true",
                        help="Resolve includes recursively (with --geosite)")
    parser.add_argument("-j", "--json", action="store_true",
                        help="Output as JSON")
    parser.add_argument("--data-dir", metavar="PATH",
                        help="Path to the data directory")

    args = parser.parse_args()

    if args.data_dir:
        data_dir = Path(args.data_dir)
        if not data_dir.is_dir():
            print(C.red(f"✗ Data directory not found: {args.data_dir}"))
            sys.exit(1)
    else:
        data_dir = find_data_dir()

    if args.domain:
        cmd_domain(args, data_dir)
    elif args.geosite:
        cmd_geosite(args, data_dir)
    elif args.search:
        cmd_search(args, data_dir)
    elif args.tree:
        cmd_tree(args, data_dir)
    elif args.stats:
        cmd_stats(args, data_dir)


if __name__ == "__main__":
    main()
