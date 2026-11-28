"""Audit curated values against pinned public-provider snapshots without editing data.

OurAirports is community-maintained reference data, not an aeronautical authority.
OpenAP model cruise range is not a certified maximum dispatch range. A numerical
comparison must not be mistaken for operational validation.
"""
import argparse
import csv
import hashlib
import io
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from data_access import ROOT, DATA, rows, fingerprint
from geometry import haversine_km

CACHE = ROOT / ".cache/source_audit"
UA = "SkyGraph-academic-source-audit/1.0"
COORDINATE_TOLERANCE_KM = 1.0
RUNWAY_TOLERANCE_M = 50.0
ATR_BROCHURE = "https://www.atr-aircraft.com/wp-content/uploads/2026/11/260611-Digital-72_600Brochure-3.pdf"
ATR_REVIEWED_SHA256 = "a6ea6c7cfc56d8d0330baee96a6bb380170aec6c1b0ec9596e2a15c1903b84f8"


def request(url):
    with urlopen(Request(url, headers={"User-Agent": UA}), timeout=45) as response:
        return response.read()


def download_sources(cache=CACHE, refresh=False, offline=False):
    cache = Path(cache)
    cache.mkdir(parents=True, exist_ok=True)
    manifest_path = cache / "manifest.json"
    if manifest_path.exists() and not refresh:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        for source in manifest["sources"]:
            if source["status"] == "downloaded":
                raw = (cache / source["cache_file"]).read_bytes()
                if hashlib.sha256(raw).hexdigest() != source["sha256"]:
                    raise ValueError("Cached source hash mismatch: " + source["cache_file"])
        return manifest
    if offline:
        raise ValueError("No verified cached snapshot. Run once online before --offline.")
    commits = {}
    for repo, branch in (("davidmegginson/ourairports-data", "main"), ("junzis/openap", "master")):
        metadata_url = f"https://api.github.com/repos/{repo}/commits/{branch}"
        commit = json.loads(request(metadata_url))
        commits[repo] = dict(sha=commit["sha"], committed_at=commit["commit"]["committer"]["date"],
                             metadata_url=metadata_url)
    sources = []
    planned = [("ourairports_airports", "davidmegginson/ourairports-data", "airports.csv"),
               ("ourairports_runways", "davidmegginson/ourairports-data", "runways.csv")]
    planned += [("openap_" + row["icao_type"].lower(), "junzis/openap",
                 "openap/data/aircraft/" + row["icao_type"].lower() + ".yml") for row in rows("aircraft.csv")]
    for key, repo, relative in planned:
        sha = commits[repo]["sha"]
        url = f"https://raw.githubusercontent.com/{repo}/{sha}/{relative}"
        record = dict(key=key, provider_repository=repo, provider_commit=sha, url=url,
                      accessed_at_utc=datetime.now(timezone.utc).isoformat())
        try:
            raw = request(url)
            cache_file = key + Path(relative).suffix
            (cache / cache_file).write_bytes(raw)
            record.update(status="downloaded", cache_file=cache_file, bytes=len(raw),
                          sha256=hashlib.sha256(raw).hexdigest())
        except HTTPError as error:
            if error.code != 404:
                raise
            record.update(status="unavailable_at_pinned_path", http_status=404)
        sources.append(record)
    manifest = dict(format_version=1, commits=commits, sources=sources)
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def csv_source(manifest, key, cache):
    source = next(s for s in manifest["sources"] if s["key"] == key)
    return list(csv.DictReader(io.StringIO((Path(cache) / source["cache_file"]).read_text(encoding="utf-8-sig"))))


def number(value):
    return float(value) if value not in (None, "") else None


def canonical_designator(value):
    value = value.strip().upper()
    match = re.fullmatch(r"0*(\d+)([LRC]?)", value)
    return str(int(match.group(1))) + match.group(2) if match else value


def runway_pair(value):
    return tuple(sorted(canonical_designator(part) for part in value.split("/")))


def cruise_fields(text):
    """Read just scalar range/mach values in OpenAP's top-level cruise mapping.

    This narrow extractor does not claim general YAML parsing and does not run
    source-provided code. Unrecognized formats remain explicitly unavailable.
    """
    result, in_cruise = {}, False
    for line in text.splitlines():
        if re.fullmatch(r"cruise:\s*(?:#.*)?", line):
            in_cruise = True
            continue
        if in_cruise and line and not line[0].isspace() and not line.startswith("#"):
            break
        if in_cruise:
            match = re.match(r"\s+(range|mach):\s*([0-9.]+)(?:\s*#.*)?\s*$", line)
            if match:
                result[match.group(1)] = float(match.group(2))
    return result


def manufacturer_reference(cache, offline=False):
    """Use a visually reviewed, hash-bound ATR brochure; never parse arbitrary PDFs."""
    path = Path(cache) / "atr72_manufacturer.pdf"
    if not path.exists():
        if offline:
            raise ValueError("ATR manufacturer brochure missing; run source_audit.py once online.")
        path.write_bytes(request(ATR_BROCHURE))
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    reviewed = digest == ATR_REVIEWED_SHA256
    return dict(key="atr72_manufacturer", url=ATR_BROCHURE, cache_file=path.name,
                sha256=digest, cached_at_utc=datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat(),
                reviewed_sha256=ATR_REVIEWED_SHA256, extraction_status="visually_reviewed_hash_match" if reviewed else "document_changed_requires_new_review",
                pdf_page=2, extraction_method="manual visual inspection of the manufacturer's published table, bound to reviewed SHA-256",
                range_max_pax_long_range_cruise_km=1341 if reviewed else None,
                range_conditions="95 kg passenger weight; EASA reserves; 100 NM alternate; 10 minute taxi",
                maximum_cruise_kmh=500 if reviewed else None,
                maximum_cruise_conditions="95% MTOW, ISA, FL200",
                takeoff_field_length_mtow_isa_sea_level_m=1304 if reviewed else None,
                interpretation="manufacturer marketing performance under stated conditions; not a universal minimum runway or a certified dispatch maximum")


def audit(cache=CACHE, refresh=False, offline=False):
    manifest = download_sources(cache, refresh, offline)
    atr_reference = manufacturer_reference(cache, offline)
    airport_source = csv_source(manifest, "ourairports_airports", cache)
    runway_source = csv_source(manifest, "ourairports_runways", cache)
    local_runways = rows("runways.csv")
    airports, individual_runways = [], []
    for local in rows("airports.csv"):
        code = local["icao"]
        matches = [a for a in airport_source if code in
                   {a.get("ident"), a.get("gps_code"), a.get("icao_code")}]
        match_method = "icao_or_provider_identifier"
        if not matches:
            matches = [a for a in airport_source if a.get("iata_code") == local["iata"]]
            match_method = "iata_fallback"
        if len(matches) != 1:
            airports.append(dict(icao=code, iata=local["iata"], status="unmatched_or_ambiguous", matches=len(matches)))
            continue
        reference = matches[0]
        source_runways = [r for r in runway_source if r["airport_ident"] == reference["ident"]]
        open_runways = [r for r in source_runways if r.get("closed") == "0" and r.get("length_ft")]
        distance = haversine_km(float(local["latitude"]), float(local["longitude"]),
                                float(reference["latitude_deg"]), float(reference["longitude_deg"]))
        curated_runways = [r for r in local_runways if r["airport_icao"] == code]
        curated_longest = max(int(r["length_m"]) for r in curated_runways)
        source_longest = max((float(r["length_ft"]) * 0.3048 for r in open_runways), default=None)
        delta = curated_longest - source_longest if source_longest is not None else None
        record = dict(icao=code, iata=local["iata"], match_method=match_method, source_ident=reference["ident"],
                      source_iata=reference.get("iata_code"), source_icao=reference.get("icao_code") or reference.get("gps_code"),
                      source_name=reference["name"], source_airport_url="https://ourairports.com/airports/" + reference["ident"] + "/",
                      curated_latitude=float(local["latitude"]), curated_longitude=float(local["longitude"]),
                      source_latitude=float(reference["latitude_deg"]), source_longitude=float(reference["longitude_deg"]),
                      coordinate_distance_km=round(distance, 4),
                      coordinate_status="within_1_km" if distance <= COORDINATE_TOLERANCE_KM else "review_difference",
                      curated_runway_count=len(curated_runways), source_open_runway_count=len(open_runways),
                      curated_longest_runway_m=curated_longest,
                      source_longest_open_runway_m=round(source_longest, 2) if source_longest is not None else None,
                      longest_runway_delta_m=round(delta, 2) if delta is not None else None,
                      runway_status="unavailable" if delta is None else "within_50_m" if abs(delta) <= RUNWAY_TOLERANCE_M else "review_difference",
                      curated_operational_flag=local["operational"], operational_status_verification="not_attempted; fictional snapshot flag, not live operational data")
        record["status"] = "reference_agreement_within_declared_tolerances" if record["coordinate_status"] == "within_1_km" and record["runway_status"] == "within_50_m" else "review_difference"
        airports.append(record)
        for runway in curated_runways:
            candidates = [r for r in source_runways if runway_pair(runway["designator"]) ==
                          tuple(sorted(canonical_designator(r.get(k, "")) for k in ("le_ident", "he_ident")))]
            entry = dict(airport_icao=code, designator=runway["designator"], curated_length_m=int(runway["length_m"]),
                         matched_source_runways=[dict(le_ident=r.get("le_ident"), he_ident=r.get("he_ident"),
                                                      closed=r.get("closed"), length_m=round(float(r["length_ft"]) * 0.3048, 2) if r.get("length_ft") else None)
                                                 for r in candidates])
            valid = [r for r in candidates if r.get("length_ft")]
            entry["status"] = "unmatched_or_ambiguous_designator" if len(valid) != 1 else (
                "within_50_m" if abs(float(valid[0]["length_ft"]) * 0.3048 - int(runway["length_m"])) <= RUNWAY_TOLERANCE_M else "review_difference")
            individual_runways.append(entry)
    aircraft = []
    for local in rows("aircraft.csv"):
        source = next(s for s in manifest["sources"] if s["key"] == "openap_" + local["icao_type"].lower())
        fields = cruise_fields((Path(cache) / source["cache_file"]).read_text(encoding="utf-8")) if source["status"] == "downloaded" else {}
        reference_range = fields.get("range")
        aircraft.append(dict(id=local["id"], icao_type=local["icao_type"], source_status=source["status"],
                             source_url=source["url"], curated_range_km=int(local["range_km"]),
                             openap_cruise_range_km=reference_range,
                             numeric_range_delta_km=int(local["range_km"]) - reference_range if reference_range is not None else None,
                             range_verification="reference_model_value_only; different range semantics; curated maximum not certified by this comparison" if reference_range is not None else "not_verified_no_pinned_model_value",
                             curated_cruise_kmh=int(local["cruise_kmh"]), openap_cruise_mach=fields.get("mach"),
                             cruise_verification="not_directly_comparable; Mach-to-TAS depends on atmospheric conditions",
                             curated_min_runway_m=int(local["min_runway_m"]),
                             runway_minimum_verification="unverified simplified educational threshold; no universal certified minimum derived from OpenAP"))
        if local["icao_type"] == "AT76":
            aircraft[-1]["manufacturer_reference"] = atr_reference
    result = dict(format_version=1, dataset_sha256=fingerprint(), audited_at_utc=datetime.now(timezone.utc).isoformat(),
                  sources=manifest, thresholds=dict(coordinate_distance_km=COORDINATE_TOLERANCE_KM,
                                                   longest_runway_absolute_difference_m=RUNWAY_TOLERANCE_M),
                  airports=airports, runways=individual_runways, aircraft=aircraft,
                  manufacturer_references=[atr_reference],
                  summary=dict(airport_records=len(airports), airport_statuses=dict(Counter(r["status"] for r in airports)),
                               runway_records=len(individual_runways), runway_statuses=dict(Counter(r["status"] for r in individual_runways)),
                               aircraft_records=len(aircraft), openap_models_downloaded=sum(r["source_status"] == "downloaded" for r in aircraft)),
                  classification=dict(airport_and_runway_source="OurAirports primary-provider community data; public domain; no accuracy guarantee; not an aviation authority",
                                      network="153 curated synthetic network links, not downloaded scheduled-service records",
                                      zones_and_hazards="fictional illustrative polygons; not Natural Earth airspace or live weather",
                                      scenarios_and_operational_flags="fictional study snapshot; not assertions of current closures",
                                      aircraft="curated limits checked for available reference-model values; minimum runway and constant cruise speed remain simplified assumptions"),
                  dataset_modified=False,
                  limitations=["Agreement within chosen tolerances is a consistency check, not certified accuracy.",
                               "Published runway lengths are converted exactly from feet using 0.3048; runway identifiers and completeness may differ.",
                               "OurAirports open/closed fields are provider snapshot attributes, not current NOTAM or dispatch clearance.",
                               "A model cruise range is not interchangeable with aircraft maximum range under specified payload/reserve/weather conditions.",
                               "No operational flight planning, airworthiness or airport suitability certification is performed."])
    return result


def write_results(result, output=ROOT / "Results"):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    (output / "source_audit.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    lines = ["# Public-source consistency audit", "", "This audit compares the curated academic dataset with pinned OurAirports and OpenAP provider snapshots. OurAirports is community-maintained and does not guarantee accuracy; it is not an aeronautical authority. No dataset values were changed and no current operational status was established.", "",
             f"Audit UTC: `{result['audited_at_utc']}`. Dataset SHA-256: `{result['dataset_sha256']}`.", "",
             "## Summary", "", "```json", json.dumps(result["summary"], indent=2), "```", "",
             "Declared consistency tolerances: coordinates within 1 km; longest open runway within 50 m after feet-to-metres conversion. These are educational comparison thresholds, not accuracy standards.", "",
             "## All airport comparisons", "", "| Airport | Source identifier | Coordinate offset km | Curated / source longest runway m | Airport review status |", "|---|---|---|---|---|"]
    for r in result["airports"]:
        lines.append(f"| {r['iata']} ({r['icao']}) | {r.get('source_ident', 'unmatched')} | {r.get('coordinate_distance_km', 'unavailable')} | {r.get('curated_longest_runway_m', '?')} / {r.get('source_longest_open_runway_m', '?')} | {r['status']} |")
    lines += ["", "All 60 local runway-designator comparisons, including unmatched pairs, are in source_audit.json. A longest-runway match does not establish that the curated runway list is complete. Different ICAO/provider identifiers use a unique IATA fallback when needed, recorded explicitly.", "",
              "## All aircraft comparisons", "", "| Aircraft | Curated range km | OpenAP model cruise range km | Source result |", "|---|---|---|---|"]
    for r in result["aircraft"]:
        lines.append(f"| {r['id']} | {r['curated_range_km']} | {r['openap_cruise_range_km']} | {r['source_status']} |")
    lines += ["", "OpenAP cruise-range fields are model reference values; differences do not automatically justify replacing maximum-range assumptions. No universal minimum-runway value is certified by this source. The six minimum-runway thresholds and constant cruise speeds remain educational assumptions. An absent exact model path is reported as unverified, not silently substituted with another aircraft.", "",
              "ATR's manufacturer brochure supplies a separate sixth-aircraft reference. Its visually inspected page 2 reports 1,341 km with maximum passengers at long-range cruise under specified reserves/alternate/taxi assumptions, 500 km/h maximum cruise at 95% MTOW/ISA/FL200, and 1,304 m take-off field length at MTOW/ISA/sea level. The project instead assumes 1,528 km, 510 km/h and a generic 1,333 m threshold. These have different semantics and are not silently replaced. The extracted brochure values are used only if the cached PDF's SHA-256 matches the visually reviewed document; otherwise a new review is required.", "",
              "## Data classification", ""]
    lines += [f"- **{key.replace('_', ' ')}:** {value}" for key, value in result["classification"].items()]
    lines += ["", "## Pinned source evidence", "", "Exact download URLs, SHA-256 digests, commit IDs, HTTP unavailability and access timestamps are preserved in the JSON artifact. Successful raw downloads are cached under ignored .cache/source_audit/; cached content is hash-verified on reuse.", ""]
    for source in result["sources"]["sources"]:
        lines.append(f"- [{source['key']}]({source['url']}): {source['status']}; SHA-256 `{source.get('sha256', 'unavailable')}`.")
    for source in result["manufacturer_references"]:
        lines.append(f"- [ATR 72-600 manufacturer brochure, page {source['pdf_page']}]({source['url']}): {source['extraction_status']}; SHA-256 `{source['sha256']}`.")
    lines += ["", "Provider documentation: [OurAirports downloads](https://ourairports.com/data/), [data dictionary](https://ourairports.com/help/data-dictionary.html), [OpenAP properties](https://openap.dev/api/prop.html).", "", "## Reproduce", "", "```powershell", "python src/source_audit.py", "python src/source_audit.py --offline", "# Deliberately select new provider revisions:", "python src/source_audit.py --refresh", "```", "", "Preserve the JSON source manifest when comparing future runs. Refreshing changes the external reference snapshot; it does not modify Dataset/. Review discrepancies before any separately justified source-data migration.", "", "## Limits", ""]
    lines += ["- " + value for value in result["limitations"]]
    (output / "source_audit.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="Fetch new pinned upstream commits and downloads")
    parser.add_argument("--offline", action="store_true", help="Use a verified existing cache; never access network")
    parser.add_argument("--cache", type=Path, default=CACHE)
    parser.add_argument("--output", type=Path, default=ROOT / "Results")
    args = parser.parse_args()
    if args.refresh and args.offline:
        parser.error("--refresh and --offline are mutually exclusive")
    result = audit(args.cache, args.refresh, args.offline)
    write_results(result, args.output)
    print(json.dumps(result["summary"], indent=2))


if __name__ == "__main__":
    main()
