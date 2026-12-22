"""Check or export the source snapshot used for standalone RackForge builds."""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TREES = {
    "driver": "hardware/keylab-bridge",
    "controller": "hardware/controllers/arturia-keylab-essential-mk3",
}


def snapshot_text(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    if path.name == "Cargo.toml":
        return text.replace("../rackforge/crates/", "../crates/")
    if path.name == "controller.rs":
        return text.replace("../../controller/", "../../controllers/arturia-keylab-essential-mk3/")
    return text


def sources(folder: Path):
    for path in sorted(folder.rglob("*")):
        if path.is_symlink() or not path.is_file():
            continue
        if "target" in path.parts or "bin" in path.relative_to(folder).parts[:-1] and "src" not in path.parts:
            continue
        if path.suffix in {".rs", ".toml", ".md", ".txt", ".json"} or path.name == ".gitignore":
            yield path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rackforge", type=Path, default=ROOT.parent / "rackforge")
    parser.add_argument("--export", action="store_true", help="write changed source files to RackForge")
    args = parser.parse_args()
    host = args.rackforge.resolve()
    if not (host / "crates/rackforge-controller-api/Cargo.toml").is_file():
        parser.error("Expected the RackForge source root")
    pending = []
    for folder, destination in TREES.items():
        local = ROOT / folder
        snapshot = host / destination
        files = {path.relative_to(local): path for path in sources(local)}
        for relative, path in files.items():
            target = snapshot / relative
            if target.is_symlink() or not target.resolve().is_relative_to(host):
                parser.error(f"Unsafe snapshot path {target}")
            content = snapshot_text(path)
            if target.exists() and target.read_text(encoding="utf-8") == content:
                continue
            if args.export:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(content, encoding="utf-8", newline="\n")
                print("Updated", target)
            else:
                pending.append(target)
        for old in sources(snapshot):
            if old.relative_to(snapshot) not in files:
                pending.append(old)
    for path in pending:
        print("Review", path)
    if pending:
        raise SystemExit(1)
    print("RackForge driver snapshot matches.")


if __name__ == "__main__":
    main()
