#!/usr/bin/env python3
"""Install the bundled OrcaSlicer profiles into a local user configuration."""
import argparse
import datetime
import json
import os
from pathlib import Path
import sys
import tempfile


APP_NAME = "OrcaSlicer"
CONNECTION_KEYS = {"print_host", "print_host_webui", "host_type",
                   "bbl_use_printhost", "flashforge_serial_number"}
CONNECTION_PREFIXES = ("printhost_",)


def config_candidates():
    home = Path.home()
    if sys.platform == "darwin":
        return [home / "Library/Application Support/OrcaSlicer"]
    if os.name == "nt":
        appdata = os.environ.get("APPDATA")
        return [Path(appdata) / APP_NAME] if appdata else []
    xdg = Path(os.environ.get("XDG_CONFIG_HOME", ""))
    if not xdg.is_absolute():
        xdg = home / ".config"
    return [xdg / APP_NAME,
            home / ".var/app/com.orcaslicer.OrcaSlicer/config/OrcaSlicer"]


def valid_root(path):
    return path.is_dir() and (path / "user").is_dir()


def write_atomic(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        staged = Path(temp.name)
        try:
            temp.write(data)
            temp.close()
            staged.replace(path)
        finally:
            staged.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config-dir", help="OrcaSlicer configuration root (must contain user/)")
    parser.add_argument("--profile", default="default", help="Existing local user folder under user/ (default: default)")
    parser.add_argument("--dry-run", action="store_true", help="Show planned writes without changing files")
    args = parser.parse_args()
    repo = Path(__file__).resolve().parent
    source = repo / "profiles"
    if not source.is_dir():
        parser.error("bundled profiles/ folder is missing")
    if args.config_dir:
        root = Path(args.config_dir).expanduser().resolve()
        if not valid_root(root):
            parser.error("{} must be an initialized OrcaSlicer config root containing user/".format(root))
    else:
        roots = [p.resolve() for p in config_candidates() if valid_root(p)]
        roots = list(dict.fromkeys(roots))
        if not roots:
            parser.error("no initialized OrcaSlicer config found; open OrcaSlicer once or pass --config-dir")
        if len(roots) > 1:
            parser.error("multiple initialized configs found ({}); choose one with --config-dir".format(", ".join(map(str, roots))))
        root = roots[0]
    if not args.profile or args.profile in (".", "..") or any(sep in args.profile for sep in "/\\:"):
        parser.error("--profile must be a single folder name")
    user_root = root / "user"
    profile = user_root / args.profile
    if not profile.is_dir():
        parser.error("profile folder {} does not exist; use the existing local account folder (cloud profile folders are not guessed)".format(profile))
    # Refuse symlinked destinations or any path that resolves outside the selected profile.
    profile_real = profile.resolve()
    if profile_real != profile.absolute():
        parser.error("profile folder must not be a symlink")
    files = sorted(p for p in source.rglob("*") if p.is_file() and p.suffix in (".json", ".info"))
    if not files:
        parser.error("no preset .json/.info payload found")
    plans = []
    for src in files:
        rel = src.relative_to(source)
        dest = profile / rel
        parent = dest.parent
        while parent != profile and parent != parent.parent:
            if parent.is_symlink():
                parser.error("destination path contains a symlink: {}".format(parent))
            parent = parent.parent
        if dest.is_symlink():
            parser.error("destination is a symlink: {}".format(dest))
        if dest.exists() and not dest.is_file():
            parser.error("destination is not a regular file: {}".format(dest))
        old_bytes = dest.read_bytes() if dest.exists() else None
        if src.suffix == ".info":
            new_bytes = old_bytes if old_bytes is not None else src.read_bytes()
        elif rel.parts[0] == "machine" and dest.exists():
            try:
                incoming = json.loads(src.read_text(encoding="utf-8"))
                current = json.loads(dest.read_text(encoding="utf-8"))
                for key, value in current.items():
                    if key in CONNECTION_KEYS or key.startswith(CONNECTION_PREFIXES):
                        incoming[key] = value
                new_bytes = (json.dumps(incoming, indent=4, ensure_ascii=False) + "\n").encode("utf-8")
            except (ValueError, AttributeError) as exc:
                parser.error("cannot preserve printer connection settings in {}: {}".format(dest, exc))
        else:
            new_bytes = src.read_bytes()
        if old_bytes != new_bytes:
            plans.append((rel, dest, old_bytes, new_bytes))
    if not plans:
        print("All {} bundled files are already current; nothing to do.".format(len(files)))
        return 0
    backup_parent = root / "preset-backups"
    if backup_parent.is_symlink():
        parser.error("backup folder must not be a symlink: {}".format(backup_parent))
    for rel, _, old_bytes, _ in plans:
        print("{} {}".format("Install" if old_bytes is None else "Update", rel))
    if args.dry_run:
        print("Dry run: no files changed.")
        return 0

    replaced = [(rel, old) for rel, _, old, _ in plans if old is not None]
    if replaced:
        backup_parent.mkdir(exist_ok=True, mode=0o700)
        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        backup_root = Path(tempfile.mkdtemp(prefix=stamp + "-", dir=str(backup_parent)))
        for rel, old_bytes in replaced:
            backup = backup_root / rel
            backup.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            write_atomic(backup, old_bytes)
        print("Backups are in {}".format(backup_root), flush=True)

    written = []
    try:
        for _, dest, old_bytes, new_bytes in plans:
            dest.parent.mkdir(parents=True, exist_ok=True)
            if dest.is_symlink() or (dest.read_bytes() if dest.exists() else None) != old_bytes:
                raise OSError("destination changed during install: {}".format(dest))
            write_atomic(dest, new_bytes)
            written.append((dest, old_bytes, new_bytes))
    except OSError:
        for dest, old_bytes, new_bytes in reversed(written):
            try:
                if dest.is_symlink() or not dest.is_file() or dest.read_bytes() != new_bytes:
                    continue
                if old_bytes is None:
                    dest.unlink()
                else:
                    write_atomic(dest, old_bytes)
            except OSError as exc:
                print("Could not roll back {}: {}".format(dest, exc), file=sys.stderr)
        raise
    print("Installed {} file(s) in {}.".format(len(plans), profile))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except OSError as exc:
        print("error: {}".format(exc), file=sys.stderr)
        raise SystemExit(1)
