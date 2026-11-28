"""Read the current CSV dataset; generators are never imported as runtime data."""
import csv
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "Dataset"


def rows(name, directory=DATA):
    with (Path(directory) / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def polygon(text):
    points = [tuple(map(float, point.split(","))) for point in text.split(";")]
    if len(points) < 3:
        raise ValueError("A polygon needs at least three vertices")
    return points


def polygons(directory=DATA):
    base = "https://krr.example.org/fd/data/"
    return {base + kind + "-" + row["id"]: polygon(row["polygon_lonlat"])
            for name, kind in (("zones.csv", "zone"), ("hazards.csv", "hazard"))
            for row in rows(name, directory)}


def fingerprint(directory=DATA):
    """Digest both file names and contents so saved models cannot silently outlive data."""
    digest = hashlib.sha256()
    for path in sorted(Path(directory).glob("*.csv")):
        digest.update(path.name.encode())
        digest.update(path.read_bytes())
    digest.update((ROOT / "Ontology/flight_dispatch_ontology.ttl").read_bytes())
    return digest.hexdigest()
