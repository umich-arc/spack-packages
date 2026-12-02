#!/usr/bin/env python3
"""Remove environment-generated Lmod files whose specs have left every environment."""

import argparse
import os
import re
import stat
from pathlib import Path

import spack.environment as ev
import spack.util.spack_yaml as syaml
from spack.llnl.util.filesystem import write_tmp_and_move
from spack.modules.common import root_path

SPACK_HEADER = "-- Module file created by spack (https://github.com/spack/spack) on "
ENV_HEADER = "-- Spack environment: "
SPEC_HASH = re.compile(r"/([a-z2-7]{7,32})$")


def generated_hash(path):
    """Identify files with both a Spack header and an environment annotation."""
    with path.open(encoding="utf-8", errors="replace") as stream:
        header = [stream.readline(8192).rstrip() for _ in range(7)]
    if not header[1].startswith(SPACK_HEADER) or not header[6].startswith(ENV_HEADER):
        return None
    if not header[3].startswith("-- ") or not header[6][len(ENV_HEADER) :]:
        return None
    match = SPEC_HASH.search(header[3])
    return match[1] if match else None


def plan_prune(root, live_hashes, live_prefixes):
    index_path = root / "module-index.yaml"
    index = None
    protected_paths = set()
    if index_path.is_file() and not index_path.is_symlink():
        with index_path.open(encoding="utf-8") as stream:
            index = syaml.load(stream)
        protected_paths = {
            Path(entry["path"]).resolve()
            for spec_hash, entry in index["module_index"].items()
            if spec_hash in live_hashes
        }

    candidates = {}
    if not root.is_dir():
        return index_path, index, candidates

    def fail_walk(error):
        raise error

    for directory, _, files in os.walk(root, onerror=fail_walk):
        for filename in files:
            if filename.startswith(".") or not filename.endswith(".lua"):
                continue
            path = Path(directory) / filename
            info = path.lstat()
            if not stat.S_ISREG(info.st_mode) or path in protected_paths:
                continue
            spec_hash = generated_hash(path)
            if spec_hash and spec_hash not in live_prefixes:
                candidates[path] = info
    return index_path, index, candidates


def prune(index_path, index, candidates, dry_run):
    removed = set()
    for path, info in sorted(candidates.items()):
        current = path.lstat()
        if (
            not os.path.samestat(current, info)
            or current.st_ctime_ns != info.st_ctime_ns
            or current.st_mtime_ns != info.st_mtime_ns
            or path.resolve() != path
        ):
            raise RuntimeError(f"Module changed during orphan cleanup: {path}")
        print(f"{'Would remove' if dry_run else 'Removing'} orphaned module {path}")
        if not dry_run:
            path.unlink()
        removed.add(path)

    if index is not None and removed and not dry_run:
        entries = index["module_index"]
        stale = [
            spec_hash for spec_hash, entry in entries.items()
            if Path(entry["path"]).resolve() in removed
        ]
        if stale:
            for spec_hash in stale:
                del entries[spec_hash]
            with write_tmp_and_move(str(index_path), encoding="utf-8") as stream:
                syaml.dump(index, default_flow_style=False, stream=stream)
    return len(removed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("environments", nargs="+", help="environments whose module roots to clean")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    environments = {environment.name: environment for environment in ev.all_environments()}
    roots = set()
    for name in args.environments:
        with environments[name]:
            roots.add(Path(root_path("lmod", "default")).resolve())

    # Include dependencies, uninstalled concrete specs, and environments outside the refresh list.
    live_hashes = {h for environment in environments.values() for h in environment.all_hashes()}
    live_prefixes = {h[:size] for h in live_hashes for size in range(7, len(h) + 1)}
    plans = [plan_prune(root, live_hashes, live_prefixes) for root in sorted(roots)]
    count = sum(prune(*plan, args.dry_run) for plan in plans)
    print(f"{'Would remove' if args.dry_run else 'Removed'} {count} orphaned Lmod module file(s).")


if __name__ == "__main__":
    main()
