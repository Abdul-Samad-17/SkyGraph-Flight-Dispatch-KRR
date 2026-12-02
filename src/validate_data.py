"""Validate CSV references and numeric/boolean fields before RDF construction."""
import math
from collections import Counter
from data_access import DATA, rows, polygon


def validate_dataset(directory=DATA):
    problems = []
    tables = {name: rows(name + ".csv", directory) for name in
              ("airports", "runways", "countries", "aircraft", "segments", "zones", "hazards", "scenarios")}
    def unique(table, key):
        values = [key(row) for row in tables[table]]
        problems.extend(f"{table}: duplicate identifier {v}" for v, count in Counter(values).items() if count > 1)
        return set(values)
    airports = unique("airports", lambda r: r["icao"])
    unique("airports", lambda r: r["iata"])
    countries = unique("countries", lambda r: r["code"])
    aircraft = unique("aircraft", lambda r: r["id"])
    unique("runways", lambda r: (r["airport_icao"], r["designator"]))
    for table in ("hazards", "zones", "scenarios"):
        unique(table, lambda r: r["id"])
    def number(row, field, low, high, label):
        try:
            value = float(row[field])
            if not math.isfinite(value) or not low <= value <= high:
                raise ValueError
        except (ValueError, TypeError):
            problems.append(f"{label}: invalid {field}={row[field]}")
    for row in tables["airports"]:
        label = row["icao"]
        number(row, "latitude", -90, 90, label)
        number(row, "longitude", -180, 180, label)
        if row["country_code"] not in countries:
            problems.append(f"{label}: unknown country")
        if row["operational"] not in ("true", "false") or row["category"] not in ("I", "R"):
            problems.append(f"{label}: invalid operational/category flag")
        if not any(r["airport_icao"] == label for r in tables["runways"]):
            problems.append(f"{label}: no runway")
    for row in tables["runways"]:
        if row["airport_icao"] not in airports:
            problems.append("runways: unknown airport " + row["airport_icao"])
        number(row, "length_m", 1, 10000, "runway")
    for row in tables["aircraft"]:
        for field in ("range_km", "min_runway_m", "cruise_kmh"):
            number(row, field, 1, 100000, row["id"])
        if row["class"] not in ("Widebody", "Narrowbody", "Turboprop"):
            problems.append(row["id"] + ": unknown aircraft class")
    unique("segments", lambda r: tuple(sorted((r["from_icao"], r["to_icao"]))))
    for row in tables["segments"]:
        a, b = row["from_icao"], row["to_icao"]
        if a == b or a not in airports or b not in airports:
            problems.append(f"segments: invalid endpoints {a}-{b}")
    for table in ("zones", "hazards"):
        for row in tables[table]:
            if row["active"] not in ("true", "false"):
                problems.append(row["id"] + ": invalid active flag")
            if table == "zones" and row["class"] not in ("RestrictedZone", "ProhibitedZone", "AdvisoryZone"):
                problems.append(row["id"] + ": invalid zone class")
            try:
                points = polygon(row["polygon_lonlat"])
                if any(len(p) != 2 or not all(math.isfinite(v) for v in p) or
                       not (-180 <= p[0] <= 180 and -90 <= p[1] <= 90) for p in points):
                    raise ValueError
            except (ValueError, TypeError):
                problems.append(row["id"] + ": invalid polygon")
            if table == "hazards":
                number(row, "severity", 1, 5, row["id"])
    for row in tables["scenarios"]:
        if row["aircraft_id"] not in aircraft:
            problems.append(row["id"] + ": unknown aircraft")
        number(row, "current_lat", -90, 90, row["id"])
        number(row, "current_lon", -180, 180, row["id"])
        number(row, "remaining_range_km", 0, 100000, row["id"])
    return problems


if __name__ == "__main__":
    errors = validate_dataset()
    print("CSV validation:", errors or "passed")
    raise SystemExit(bool(errors))
