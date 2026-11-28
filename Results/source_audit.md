# Public-source consistency audit

This audit compares the curated academic dataset with pinned OurAirports and OpenAP provider snapshots. OurAirports is community-maintained and does not guarantee accuracy; it is not an aeronautical authority. No dataset values were changed and no current operational status was established.

Audit UTC: `2026-11-28T12:32:13.447161+00:00`. Dataset SHA-256: `2a03d30b1f6115ebc97727f0a0b5c950af377acd0f5b433c64b00d50052d6e28`.

## Summary

```json
{
  "airport_records": 38,
  "airport_statuses": {
    "review_difference": 15,
    "reference_agreement_within_declared_tolerances": 23
  },
  "runway_records": 60,
  "runway_statuses": {
    "unmatched_or_ambiguous_designator": 9,
    "review_difference": 23,
    "within_50_m": 28
  },
  "aircraft_records": 6,
  "openap_models_downloaded": 5
}
```

Declared consistency tolerances: coordinates within 1 km; longest open runway within 50 m after feet-to-metres conversion. These are educational comparison thresholds, not accuracy standards.

## All airport comparisons

| Airport | Source identifier | Coordinate offset km | Curated / source longest runway m | Airport review status |
|---|---|---|---|---|
| ISB (OPIS) | OPIS | 2.7332 | 3658 / 3657.9 | review_difference |
| KHI (OPKC) | OPKC | 0.0003 | 3400 / 3400.04 | reference_agreement_within_declared_tolerances |
| LHE (OPLA) | OPLA | 0.0003 | 3360 / 3360.12 | reference_agreement_within_declared_tolerances |
| PEW (OPPS) | OPPS | 0.0003 | 2743 / 2743.2 | reference_agreement_within_declared_tolerances |
| MUX (OPMT) | OPMT | 0.0002 | 3200 / 3765.19 | review_difference |
| FSD (OPFA) | OPFA | 0.05 | 3050 / 2841.96 | review_difference |
| UET (OPQT) | OPQT | 0.0002 | 3000 / 3657.9 | review_difference |
| KDU (OPSD) | OPSD | 0.4256 | 2743 / 3656.08 | review_difference |
| GIL (OPGT) | OPGT | 0.0003 | 1830 / 1645.92 | review_difference |
| CJL (OPCH) | OPCH | 0.0747 | 1524 / 1749.86 | review_difference |
| DXB (OMDB) | OMDB | 0.7427 | 4447 / 4447.03 | reference_agreement_within_declared_tolerances |
| AUH (OMAA) | OMAA | 0.9056 | 4100 / 4105.96 | reference_agreement_within_declared_tolerances |
| SHJ (OMSJ) | OMSJ | 0.0 | 4060 / 4059.94 | reference_agreement_within_declared_tolerances |
| DOH (OTHH) | OTHH | 0.0066 | 4850 / 4849.98 | reference_agreement_within_declared_tolerances |
| BAH (OBBI) | OBBI | 0.5605 | 3964 / 3956.0 | reference_agreement_within_declared_tolerances |
| KWI (OKBK) | OKKK | 0.2511 | 3500 / 4579.92 | review_difference |
| MCT (OOMS) | OOMS | 0.7743 | 4000 / 4080.05 | review_difference |
| RUH (OERK) | OERK | 0.0001 | 4205 / 4205.02 | reference_agreement_within_declared_tolerances |
| JED (OEJN) | OEJN | 0.1201 | 4000 / 3999.89 | reference_agreement_within_declared_tolerances |
| DMM (OEDF) | OEDF | 0.2355 | 4000 / 4000.2 | reference_agreement_within_declared_tolerances |
| DEL (VIDP) | VIDP | 0.474 | 4430 / 4429.96 | reference_agreement_within_declared_tolerances |
| BOM (VABB) | VABB | 0.0003 | 3445 / 3508.55 | review_difference |
| ATQ (VIAR) | VIAR | 0.0002 | 3658 / 3657.6 | reference_agreement_within_declared_tolerances |
| JAI (VIJP) | VIJP | 0.0002 | 2743 / 2797.15 | review_difference |
| AMD (VAAH) | VAAH | 0.0003 | 3505 / 3504.9 | reference_agreement_within_declared_tolerances |
| KBL (OAKB) | OAKB | 0.0003 | 3500 / 3500.02 | reference_agreement_within_declared_tolerances |
| IKA (OIIE) | OIIE | 0.0001 | 4200 / 4197.71 | reference_agreement_within_declared_tolerances |
| TAS (UTTT) | UTTT | 0.0003 | 4000 / 3999.89 | reference_agreement_within_declared_tolerances |
| IST (LTFM) | LTFM | 1.6523 | 4100 / 4099.86 | review_difference |
| LHR (EGLL) | EGLL | 0.3973 | 3902 / 3901.14 | reference_agreement_within_declared_tolerances |
| FRA (EDDF) | EDDF | 1.2747 | 4000 / 3999.89 | review_difference |
| CDG (LFPG) | LFPG | 0.4609 | 4215 / 4215.08 | reference_agreement_within_declared_tolerances |
| BKK (VTBS) | VTBS | 1.0447 | 4000 / 3999.89 | review_difference |
| SIN (WSSS) | WSSS | 1.6044 | 4000 / 3999.89 | review_difference |
| KUL (WMKK) | WMKK | 0.0112 | 4124 / 4123.94 | reference_agreement_within_declared_tolerances |
| PEK (ZBAA) | ZBAA | 0.6138 | 3800 / 3799.94 | reference_agreement_within_declared_tolerances |
| DAC (VGHS) | VGHS | 0.0055 | 3200 / 3200.1 | reference_agreement_within_declared_tolerances |
| CMB (VCBI) | VCBI | 0.0045 | 3350 / 3350.06 | reference_agreement_within_declared_tolerances |

All 60 local runway-designator comparisons, including unmatched pairs, are in source_audit.json. A longest-runway match does not establish that the curated runway list is complete. Different ICAO/provider identifiers use a unique IATA fallback when needed, recorded explicitly.

## All aircraft comparisons

| Aircraft | Curated range km | OpenAP model cruise range km | Source result |
|---|---|---|---|
| A380-800 | 15200 | 14800.0 | downloaded |
| B777-300ER | 13650 | 14700.0 | downloaded |
| B787-9 | 14010 | 14000.0 | downloaded |
| A320-200 | 6150 | 5000.0 | downloaded |
| B737-800 | 5436 | 3700.0 | downloaded |
| ATR72-600 | 1528 | None | unavailable_at_pinned_path |

OpenAP cruise-range fields are model reference values; differences do not automatically justify replacing maximum-range assumptions. No universal minimum-runway value is certified by this source. The six minimum-runway thresholds and constant cruise speeds remain educational assumptions. An absent exact model path is reported as unverified, not silently substituted with another aircraft.

ATR's manufacturer brochure supplies a separate sixth-aircraft reference. Its visually inspected page 2 reports 1,341 km with maximum passengers at long-range cruise under specified reserves/alternate/taxi assumptions, 500 km/h maximum cruise at 95% MTOW/ISA/FL200, and 1,304 m take-off field length at MTOW/ISA/sea level. The project instead assumes 1,528 km, 510 km/h and a generic 1,333 m threshold. These have different semantics and are not silently replaced. The extracted brochure values are used only if the cached PDF's SHA-256 matches the visually reviewed document; otherwise a new review is required.

## Data classification

- **airport and runway source:** OurAirports primary-provider community data; public domain; no accuracy guarantee; not an aviation authority
- **network:** 153 curated synthetic network links, not downloaded scheduled-service records
- **zones and hazards:** fictional illustrative polygons; not Natural Earth airspace or live weather
- **scenarios and operational flags:** fictional study snapshot; not assertions of current closures
- **aircraft:** curated limits checked for available reference-model values; minimum runway and constant cruise speed remain simplified assumptions

## Pinned source evidence

Exact download URLs, SHA-256 digests, commit IDs, HTTP unavailability and access timestamps are preserved in the JSON artifact. Successful raw downloads are cached under ignored .cache/source_audit/; cached content is hash-verified on reuse.

- [ourairports_airports](https://raw.githubusercontent.com/davidmegginson/ourairports-data/1e084138da34cf3497ced75ab0077dab8bed531b/airports.csv): downloaded; SHA-256 `fe8548a0c8c63e868ab9575614d7ebc14c625119c1e4d2b065432ed930ce00fb`.
- [ourairports_runways](https://raw.githubusercontent.com/davidmegginson/ourairports-data/1e084138da34cf3497ced75ab0077dab8bed531b/runways.csv): downloaded; SHA-256 `e51215a90679dcbb653e8df68dde617b19c3f32754bddafe3a98505e6d3cdead`.
- [openap_a388](https://raw.githubusercontent.com/junzis/openap/a19a1cd559aa51c2ff385a71ee1884a53d866a33/openap/data/aircraft/a388.yml): downloaded; SHA-256 `1281a4ca4c6bb24bbd14b91cba798da198b407b91f37a425c15111d727b7e8aa`.
- [openap_b77w](https://raw.githubusercontent.com/junzis/openap/a19a1cd559aa51c2ff385a71ee1884a53d866a33/openap/data/aircraft/b77w.yml): downloaded; SHA-256 `677a6d6cc848e2497eecb531a7d922e5a59ab6582e9af0e420dac1855dfd2807`.
- [openap_b789](https://raw.githubusercontent.com/junzis/openap/a19a1cd559aa51c2ff385a71ee1884a53d866a33/openap/data/aircraft/b789.yml): downloaded; SHA-256 `648bbb3887c3dc746d0738e7916eac75b5d549098b2a2081b2e3f2b85a66d0de`.
- [openap_a320](https://raw.githubusercontent.com/junzis/openap/a19a1cd559aa51c2ff385a71ee1884a53d866a33/openap/data/aircraft/a320.yml): downloaded; SHA-256 `b78f5073cb07f55ad6a84a921307b927104cd4e5cdb600de6e0f394a4f4d0fda`.
- [openap_b738](https://raw.githubusercontent.com/junzis/openap/a19a1cd559aa51c2ff385a71ee1884a53d866a33/openap/data/aircraft/b738.yml): downloaded; SHA-256 `be9001602c3677298315d52bbb373782d892e04f0b32d08167f53f025ba3ab30`.
- [openap_at76](https://raw.githubusercontent.com/junzis/openap/a19a1cd559aa51c2ff385a71ee1884a53d866a33/openap/data/aircraft/at76.yml): unavailable_at_pinned_path; SHA-256 `unavailable`.
- [ATR 72-600 manufacturer brochure, page 2](https://www.atr-aircraft.com/wp-content/uploads/2026/11/260611-Digital-72_600Brochure-3.pdf): visually_reviewed_hash_match; SHA-256 `a6ea6c7cfc56d8d0330baee96a6bb380170aec6c1b0ec9596e2a15c1903b84f8`.

Provider documentation: [OurAirports downloads](https://ourairports.com/data/), [data dictionary](https://ourairports.com/help/data-dictionary.html), [OpenAP properties](https://openap.dev/api/prop.html).

## Reproduce

```powershell
python src/source_audit.py
python src/source_audit.py --offline
# Deliberately select new provider revisions:
python src/source_audit.py --refresh
```

Preserve the JSON source manifest when comparing future runs. Refreshing changes the external reference snapshot; it does not modify Dataset/. Review discrepancies before any separately justified source-data migration.

## Limits

- Agreement within chosen tolerances is a consistency check, not certified accuracy.
- Published runway lengths are converted exactly from feet using 0.3048; runway identifiers and completeness may differ.
- OurAirports open/closed fields are provider snapshot attributes, not current NOTAM or dispatch clearance.
- A model cruise range is not interchangeable with aircraft maximum range under specified payload/reserve/weather conditions.
- No operational flight planning, airworthiness or airport suitability certification is performed.
