"""Independent re-computation of the rule outputs straight from the CSV/geometry data (no RDF involved).
Used to cross-validate the reasoner output and to produce the expected SPARQL results."""
import os, sys, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geometry import haversine_km, segment_crosses_polygon
from data_access import rows, polygon, DATA

HUB_MIN_DEGREE = 14


def compute(directory=DATA):
    # Preserve the independent verifier's tuple format, sourcing actual CSV files.
    runways = rows("runways.csv", directory)
    airports = [(a["icao"], a["iata"], a["name"], a["city"], a["country_code"],
                 float(a["latitude"]), float(a["longitude"]), a["operational"] == "true", a["category"],
                 [(r["designator"], int(r["length_m"])) for r in runways if r["airport_icao"] == a["icao"]])
                for a in rows("airports.csv", directory)]
    aircraft = [(a["id"], a["label"], a["icao_type"], a["class"], int(a["range_km"]),
                 int(a["min_runway_m"]), int(a["cruise_kmh"])) for a in rows("aircraft.csv", directory)]
    zones = [(z["id"], z["label"], z["class"], z["active"] == "true", polygon(z["polygon_lonlat"]))
             for z in rows("zones.csv", directory)]
    hazards = [(h["id"], h["label"], h["hazard_type"], int(h["severity"]), h["active"] == "true",
                polygon(h["polygon_lonlat"])) for h in rows("hazards.csv", directory)]
    scenarios = [(s["id"], s["label"], s["aircraft_id"], float(s["remaining_range_km"]),
                  float(s["current_lat"]), float(s["current_lon"])) for s in rows("scenarios.csv", directory)]
    A = {a[0]: a for a in airports}
    IA = {a[1]: a for a in airports}
    AC = {a[0]: a for a in aircraft}
    longest = {a[0]: max(l for _, l in a[9]) for a in airports}
    suitable = {(i, ac) for i in A for ac in AC if longest[i] >= AC[ac][5]}
    segs = []
    for p in rows("segments.csv", directory):
        x, y = p["from_icao"], p["to_icao"]
        segs.append((x, y))
    dist = {s: round(haversine_km(A[s[0]][5], A[s[0]][6], A[s[1]][5], A[s[1]][6]), 1) for s in segs}
    zinfo = {z[0]: z for z in zones}
    hinfo = {h[0]: h for h in hazards}
    blocked = {}
    for s in segs:
        p1 = (A[s[0]][6], A[s[0]][5]); p2 = (A[s[1]][6], A[s[1]][5])
        by = []
        for z in zones:
            if segment_crosses_polygon(p1, p2, z[4]) and z[2] in ("RestrictedZone", "ProhibitedZone") and z[3]:
                by.append(z[0])
        for h in hazards:
            if segment_crosses_polygon(p1, p2, h[5]) and h[4] and h[3] >= 3:
                by.append(h[0])
        if by:
            blocked[s] = by
    exceeds = {(s, ac) for s in segs for ac in AC if dist[s] > AC[ac][4]}
    feasible = {(s, ac) for s in segs for ac in AC
                if s not in blocked and (s, ac) not in exceeds
                and all((e, ac) in suitable and A[e][7] for e in s)}
    div = {}
    for sc in scenarios:
        sid, _, acid, rem, lat, lon = sc
        div[sid] = sorted(
            [(round(haversine_km(lat, lon, A[i][5], A[i][6]), 1), i) for i in A
             if round(haversine_km(lat, lon, A[i][5], A[i][6]), 1) <= rem and (i, acid) in suitable and A[i][7]])
    deg = {}
    for s in segs:
        for e in s:
            deg[e] = deg.get(e, 0) + 1
    hubs = sorted(i for i, d in deg.items() if d >= HUB_MIN_DEGREE)
    return dict(A=A, IA=IA, AC=AC, longest=longest, suitable=suitable, segs=segs, dist=dist, blocked=blocked,
                exceeds=exceeds, feasible=feasible, div=div, deg=deg, hubs=hubs, zinfo=zinfo, hinfo=hinfo)


if __name__ == "__main__":
    r = compute()
    print("suitable pairs", len(r["suitable"]), "blocked", len(r["blocked"]), "exceeds", len(r["exceeds"]),
          "feasible", len(r["feasible"]), "hubs", r["hubs"])
    for k, v in r["div"].items():
        print(k, [(i, d) for d, i in v])
