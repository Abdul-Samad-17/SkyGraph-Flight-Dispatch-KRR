"""Build and hash-verify a portable source/results package without secrets or caches."""
import argparse
import hashlib
import json
import subprocess
import zipfile
from pathlib import Path
from data_access import ROOT

EXCLUDE = {".git", ".venv", "__pycache__", ".cache", "outputs", "DELIVERABLES", "node_modules", ".review", ".pytest_cache"}


def package(output=None):
    output = Path(output or ROOT / "outputs/SkyGraph_Iteration2.zip").resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    files = []
    for path in sorted(ROOT.rglob("*")):
        relative = path.relative_to(ROOT)
        if relative.as_posix() == 'SOURCE_REVISION.txt':
            continue  # Written once below, including the extracted-package fallback.
        if not path.is_file() or set(relative.parts) & EXCLUDE or path == output:
            continue
        if path.name.startswith(".env") and path.name != ".env.example":
            continue
        if path.suffix.lower() in (".pyc", ".pyo", ".zip", ".tmp", ".log") or path.name.startswith("~$"):
            continue
        files.append((path, relative.as_posix()))
    manifest = {relative: hashlib.sha256(path.read_bytes()).hexdigest() for path, relative in files}
    try:
        revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True, stderr=subprocess.DEVNULL).strip() + '\n'
    except (OSError, subprocess.CalledProcessError):
        revision_path = ROOT / 'SOURCE_REVISION.txt'
        revision = revision_path.read_text(encoding='utf-8') if revision_path.exists() else ''
    if revision:
        manifest['SOURCE_REVISION.txt'] = hashlib.sha256(revision.encode()).hexdigest()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for path, relative in files:
            archive.write(path, "SkyGraph_Iteration2/" + relative)
        if revision:
            archive.writestr('SkyGraph_Iteration2/SOURCE_REVISION.txt', revision)
        archive.writestr("SkyGraph_Iteration2/PACKAGE_MANIFEST.json", json.dumps(manifest, indent=2) + "\n")
    with zipfile.ZipFile(output) as archive:
        if archive.testzip() is not None:
            raise ValueError("Archive integrity check failed")
        for relative, digest in manifest.items():
            if hashlib.sha256(archive.read("SkyGraph_Iteration2/" + relative)).hexdigest() != digest:
                raise ValueError("Packaged hash mismatch: " + relative)
    result = dict(archive=str(output), files=len(manifest), bytes=output.stat().st_size,
                  sha256=hashlib.sha256(output.read_bytes()).hexdigest(), verified=True,
                  note="A verified package is not proof that external submission evidence is complete. See Results/submission_readiness.md.")
    output.with_suffix(".verification.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    package(parser.parse_args().output)
