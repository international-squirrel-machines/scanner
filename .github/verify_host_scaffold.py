"""Compare this scaffold with an exact checkout of the original device."""

import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

SOURCE_REVISION = "1e7f6c93bb9fa88a6060b67d5cb8532861da5914"
EXPECTED = json.loads("{\n  \"pgm_hex\": \"50350a3220310a3235350a00ff\",\n  \"ppm_hex\": \"50360a3120310a3235350a010203\",\n  \"rejected\": \"capture is incomplete\"\n}")


def load_reference(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    device = importlib.util.module_from_spec(spec)
    sys.modules[name] = device
    spec.loader.exec_module(device)
    return device


def exercise(device):
    gray = device.RasterCapture(2, 1, device.PixelFormat.GRAY8, byte_budget=2)
    try:
        gray.netpbm()
    except ValueError as error:
        rejected = str(error)
    else:
        raise AssertionError("Incomplete raster accepted")
    gray.append_row(0, bytes([0, 255]))
    rgb = device.RasterCapture(1, 1, device.PixelFormat.RGB24, byte_budget=3)
    rgb.append_row(0, bytes([1, 2, 3]))
    return {"pgm_hex": gray.netpbm().hex(), "ppm_hex": rgb.netpbm().hex(), "rejected": rejected}


def revision(repo):
    return subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()


def main():
    source = Path(sys.argv[1]).resolve()
    destination = Path(__file__).resolve().parent.parent
    if revision(source) != SOURCE_REVISION:
        raise AssertionError("Original checkout does not match the pinned source revision")
    files = {}
    for name in ("README.md", "host_raster.py"):
        content = (source / name).read_bytes()
        if (destination / name).read_bytes() != content:
            raise AssertionError(f"Source bytes differ for {name}")
        files[name] = hashlib.sha256(content).hexdigest()

    original = exercise(load_reference(source / "host_raster.py", "original_reference"))
    migrated = exercise(load_reference(destination / "host_raster.py", "destination_reference"))
    if original != EXPECTED or migrated != original:
        raise AssertionError(f"Unexpected host outputs: source={original!r}, destination={migrated!r}")

    report = {
        "source_revision": SOURCE_REVISION,
        "destination_revision": revision(destination),
        "sha256_by_file": files,
        "source_output": original,
        "destination_output": migrated,
    }
    Path(sys.argv[2]).write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
