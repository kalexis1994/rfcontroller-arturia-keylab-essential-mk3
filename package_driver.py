"""Package a local driver into a versioned .rfcontroller directory."""
import argparse
import hashlib
import json
import platform
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--debug", action="store_true", help="use the local debug binary")
    parser.add_argument("--target-dir", type=Path, default=ROOT / "target")
    args = parser.parse_args()
    template = (ROOT / "controller/package/rackforge-controller.toml").read_bytes()
    manifest = tomllib.loads(template.decode())
    arch = {"amd64":"x86-64", "x86_64":"x86-64", "aarch64":"aarch64"}.get(platform.machine().lower())
    target = f"{'windows' if sys.platform == 'win32' else sys.platform}-{arch}"
    relative = manifest["runtime"]["entrypoints"].get(target)
    if not relative:
        parser.error(f"No entrypoint for {target}")
    binary = args.target_dir / ("debug" if args.debug else "release") / Path(relative).name
    info = json.loads(subprocess.check_output([binary.resolve(), "driver-info"]))
    if info["id"] != manifest["id"] or set(info["layouts"]) != {s["layout_id"] for s in manifest["surfaces"]}:
        parser.error("Driver metadata does not match the manifest")
    content = binary.read_bytes()
    digest = hashlib.sha256(content).hexdigest()
    revision = hashlib.sha256(template + b"\0" + target.encode() + b"\0" + content).hexdigest()[:12]
    version = manifest["version"]
    stamped = template.decode().replace(f'version = "{version}"', f'version = "{version}+bundled.{revision}"', 1)
    stamped += f'\n[integrity.sha256]\n{target} = "{digest}"\n'
    output = ROOT / "out" / f'{manifest["id"]}-{revision}.rfcontroller'
    if output.exists():
        if ((output / relative).read_bytes() != content or
                (output / "rackforge-controller.toml").read_text(encoding="utf-8") != stamped):
            parser.error("Existing package differs")
    else:
        (output / relative).parent.mkdir(parents=True)
        shutil.copy2(binary, output / relative)
        (output / "rackforge-controller.toml").write_text(stamped, encoding="utf-8", newline="\n")
    print(output)


if __name__ == "__main__":
    main()
