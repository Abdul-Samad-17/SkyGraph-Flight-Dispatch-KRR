"""Build the IEEE two-column final report PDF (DELIVERABLES/FINAL_REPORT.pdf)
with a single-column full-width Appendix for representative SPARQL queries/outputs
and large, readable screenshots (Figures 1-20).
"""
import csv
import json
from pathlib import Path
from html import escape
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    FrameBreak,
    Image,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Preformatted,
    Spacer,
    Table,
    TableStyle,
    KeepTogether,
)

ROOT = Path(__file__).resolve().parents[1]
OUT_PDF = ROOT / "DELIVERABLES" / "FINAL_REPORT.pdf"
RUN_DIR = ROOT / "Results" / "llm_comparison" / "run-20261129T142116495120Z"

PAGE_W, PAGE_H = letter  # 612 x 792 pt
MARGIN_X = 48
MARGIN_TOP = 50
MARGIN_BOT = 48
GUTTER = 16
FULL_W = PAGE_W - 2 * MARGIN_X  # 516 pt
COL_W = (FULL_W - GUTTER) / 2   # 250 pt

S_TITLE = ParagraphStyle(
    "IEEETitle", fontName="Times-Bold", fontSize=17.5, leading=20.5, alignment=TA_CENTER, spaceAfter=5
)
S_AUTHORS = ParagraphStyle(
    "IEEEAuthors", fontName="Times-Roman", fontSize=10, leading=12.5, alignment=TA_CENTER, spaceAfter=2
)
S_AFFIL = ParagraphStyle(
    "IEEEAffil", fontName="Times-Italic", fontSize=8.8, leading=11, alignment=TA_CENTER, spaceAfter=8
)
S_ABS = ParagraphStyle(
    "IEEEAbstract", fontName="Times-Roman", fontSize=9, leading=11.5, alignment=TA_JUSTIFY, spaceAfter=5
)
S_KW = ParagraphStyle(
    "IEEEKeywords", fontName="Times-Italic", fontSize=9, leading=11.5, alignment=TA_JUSTIFY, spaceAfter=7
)
S_H1 = ParagraphStyle(
    "IEEEH1", fontName="Times-Bold", fontSize=10, leading=12.5, alignment=TA_CENTER, spaceBefore=8, spaceAfter=4
)
S_H1_LEFT = ParagraphStyle(
    "IEEEH1Left", fontName="Times-Bold", fontSize=11, leading=14, alignment=TA_LEFT, spaceBefore=10, spaceAfter=5
)
S_H2_LEFT = ParagraphStyle(
    "IEEEH2Left", fontName="Times-Bold", fontSize=9.5, leading=12, alignment=TA_LEFT, spaceBefore=8, spaceAfter=3
)
S_BODY = ParagraphStyle(
    "IEEEBody", fontName="Times-Roman", fontSize=9.4, leading=11.8, alignment=TA_JUSTIFY, spaceAfter=4.5
)
S_BULLET = ParagraphStyle(
    "IEEEBullet", fontName="Times-Roman", fontSize=9.1, leading=11.4, alignment=TA_JUSTIFY, leftIndent=10, spaceAfter=3
)
S_CAP = ParagraphStyle(
    "IEEECaption", fontName="Times-Roman", fontSize=8.5, leading=10.5, alignment=TA_CENTER, spaceAfter=10, textColor=colors.HexColor("#222222")
)
S_TBL_CAP = ParagraphStyle(
    "IEEETblCap", fontName="Times-Bold", fontSize=8.5, leading=10.5, alignment=TA_CENTER, spaceBefore=5, spaceAfter=3
)
S_CELL = ParagraphStyle(
    "IEEECell", fontName="Times-Roman", fontSize=7.7, leading=9.5, alignment=TA_LEFT
)
S_CELL_HDR = ParagraphStyle(
    "IEEECellHdr", fontName="Times-Bold", fontSize=7.7, leading=9.5, alignment=TA_LEFT
)
S_CODE = ParagraphStyle(
    "IEEECode", fontName="Courier", fontSize=7.2, leading=9.2, spaceAfter=5
)


def p(text, style=S_BODY):
    return Paragraph(text, style)


def fig_full(rel_path, caption, max_h=305):
    path = ROOT / rel_path
    if not path.exists():
        matches = list(path.parent.glob(path.stem + ".*"))
        if not matches:
            return p(f"[Missing figure: {escape(rel_path)}]", S_CAP)
        path = matches[0]
    with PILImage.open(path) as im:
        w, h = im.size
    scale = min(FULL_W / w, max_h / h)
    img = Image(str(path), width=w * scale, height=h * scale)
    img.hAlign = "CENTER"
    return KeepTogether([Spacer(1, 4), img, Spacer(1, 3), Paragraph(caption, S_CAP)])


def make_table(rows, col_widths, caption):
    data = []
    for idx, row in enumerate(rows):
        st = S_CELL_HDR if idx == 0 else S_CELL
        data.append([Paragraph(escape(str(c)), st) for c in row])
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(
        TableStyle(
            [
                ("LINEABOVE", (0, 0), (-1, 0), 1.0, colors.black),
                ("LINEBELOW", (0, 0), (-1, 0), 0.7, colors.black),
                ("LINEBELOW", (0, -1), (-1, -1), 1.0, colors.black),
                ("TOPPADDING", (0, 0), (-1, -1), 2.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    return KeepTogether([Paragraph(escape(caption), S_TBL_CAP), t, Spacer(1, 6)])


def draw_page(canvas, doc):
    canvas.saveState()
    canvas.setFont("Times-Roman", 8.5)
    canvas.drawString(MARGIN_X, 26, "AI-3001 Knowledge Representation and Reasoning | SkyGraph Final Report | Revision 43831e7")
    canvas.drawRightString(PAGE_W - MARGIN_X, 26, f"Page {doc.page}")
    canvas.restoreState()


def build():
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    doc = BaseDocTemplate(
        str(OUT_PDF),
        pagesize=letter,
        title="SkyGraph: Knowledge-Grounded Flight Dispatch and Weather Routing System",
        author="Huzaifa Mudassar, Abdul Samad, Shaheed Khan",
    )

    banner_h = 138
    first_frames = [
        Frame(MARGIN_X, PAGE_H - MARGIN_TOP - banner_h, FULL_W, banner_h, id="banner", topPadding=0, bottomPadding=0, leftPadding=0, rightPadding=0),
        Frame(MARGIN_X, MARGIN_BOT, COL_W, PAGE_H - MARGIN_TOP - banner_h - MARGIN_BOT - 6, id="f1_left", topPadding=0, bottomPadding=0, leftPadding=0, rightPadding=0),
        Frame(MARGIN_X + COL_W + GUTTER, MARGIN_BOT, COL_W, PAGE_H - MARGIN_TOP - banner_h - MARGIN_BOT - 6, id="f1_right", topPadding=0, bottomPadding=0, leftPadding=0, rightPadding=0),
    ]
    two_col_frames = [
        Frame(MARGIN_X, MARGIN_BOT, COL_W, PAGE_H - MARGIN_TOP - MARGIN_BOT, id="left", topPadding=0, bottomPadding=0, leftPadding=0, rightPadding=0),
        Frame(MARGIN_X + COL_W + GUTTER, MARGIN_BOT, COL_W, PAGE_H - MARGIN_TOP - MARGIN_BOT, id="right", topPadding=0, bottomPadding=0, leftPadding=0, rightPadding=0),
    ]
    one_col_frames = [
        Frame(MARGIN_X, MARGIN_BOT, FULL_W, PAGE_H - MARGIN_TOP - MARGIN_BOT, id="full", topPadding=0, bottomPadding=0, leftPadding=0, rightPadding=0),
    ]
    doc.addPageTemplates(
        [
            PageTemplate(id="FirstPage", frames=first_frames, onPage=draw_page),
            PageTemplate(id="TwoCol", frames=two_col_frames, onPage=draw_page),
            PageTemplate(id="OneCol", frames=one_col_frames, onPage=draw_page),
        ]
    )

    comp = json.loads((RUN_DIR / "comparison.json").read_text(encoding="utf-8"))
    cq4_exp = (RUN_DIR / "CQ4_generated_explanation.txt").read_text(encoding="utf-8").strip()
    cq5_exp = (RUN_DIR / "CQ5_generated_explanation.txt").read_text(encoding="utf-8").strip()
    cq10_exp = (RUN_DIR / "CQ10_generated_explanation.txt").read_text(encoding="utf-8").strip()

    per_cq_rows = [["CQ", "Gold", "LLM Only (OK/P/R)", "LLM+KG (OK/P/R)"]]
    for r in comp["rows"]:
        a = r["llm_only"].get("score", {})
        b = r["llm_plus_kg"].get("score", {})
        per_cq_rows.append([
            r["cq"],
            str(len(r["gold_rows"])),
            f"{a.get('correct')} / {a.get('precision', 0):.2f} / {a.get('recall', 0):.2f}",
            f"{b.get('correct')} / {b.get('precision', 0):.2f} / {b.get('recall', 0):.2f}",
        ])

    story = [
        p("SkyGraph: Knowledge-Grounded Flight Dispatch and Weather Routing System", S_TITLE),
        p("Huzaifa Mudassar (24i-0050), Abdul Samad (24i-0095), Shaheed Khan (24i-0037)", S_AUTHORS),
        p(
            "Department of Artificial Intelligence, FAST-NUCES, Islamabad, Pakistan | AI-3001 Knowledge Representation and Reasoning<br/>"
            "Repository: <link href='https://github.com/Abdul-Samad-17/SkyGraph-Flight-Dispatch-KRR' color='#1a4a8e'>https://github.com/Abdul-Samad-17/SkyGraph-Flight-Dispatch-KRR</link><br/>"
            "Verified Source Commit: <font name='Courier'>43831e7</font> (<link href='https://github.com/Abdul-Samad-17/SkyGraph-Flight-Dispatch-KRR/tree/43831e7' color='#1a4a8e'>https://github.com/Abdul-Samad-17/SkyGraph-Flight-Dispatch-KRR/tree/43831e7</link>)",
            S_AFFIL,
        ),
        FrameBreak(),
        NextPageTemplate("TwoCol"),
        p(
            "<b><i>Abstract</i></b>—Flight dispatch requires checking many rules at the same time, including runway length, aircraft range, airport status, active airspace restrictions, and weather hazards. General language models often miss or invent local operational facts when asked about these constraints directly. This paper presents SkyGraph, a knowledge-grounded flight dispatch and routing system built for AI-3001. In Iteration 1, we built a curated aviation dataset, an OWL ontology with 259 schema triples, an RDF knowledge graph with 2,105 explicit instance triples, symbolic rules (R0 to R6) that derive 3,048 new triples, and 15 formal competency questions mapped to 16 SPARQL queries. In Iteration 2, we added TransE link prediction with symbolic constraint filtering, a retrieval-grounded question answering pipeline, an interactive web dashboard, and full cross-verification in GraphDB and Protégé. Across a 10-question paired evaluation using Gemini (<font name='Courier'>gemini-3.5-flash-lite</font>), the ungrounded model achieved 0/10 exact correctness, while the knowledge-grounded pipeline achieved 10/10 exact correctness and 10/10 valid evidence citations. All 16 SPARQL queries match across Python, OWL-RL, and GraphDB, and all 73 total unit tests (which include the 11 dashboard tests) pass.",
            S_ABS,
        ),
        p(
            "<b><i>Index Terms</i></b>—Knowledge Graphs, OWL 2, SPARQL, Symbolic Reasoning, GraphRAG, TransE, Flight Dispatch.",
            S_KW,
        ),
        p("I. INTRODUCTION", S_H1),
        p(
            "Planning a safe flight route is not just about finding the shortest distance on a map. A dispatcher must verify that both departure and arrival runways are long enough for the selected aircraft, that the aircraft range covers each flight leg, and that no route segment crosses an active restricted zone or severe weather hazard. Because these constraints interact across multiple entities, a small mistake in one fact can make an entire route invalid."
        ),
        p(
            "SkyGraph solves this problem using an explicit Knowledge Representation and Reasoning (KRR) architecture. Instead of relying on unstructured text or unverified model memory, every airport, runway, aircraft type, route segment, airspace zone, and weather hazard is stored as typed RDF data governed by an OWL ontology. Symbolic rules compute suitability, range violations, blocked segments, and valid diversion options transparently. Modern neural components, including TransE link prediction [1] and a retrieval-grounded language model [3], are kept strictly behind symbolic verification and abstention guards. The dataset used in this project is an academic snapshot with curated and fictional hazard scenarios for coursework evaluation, not real-world aviation clearance."
        ),
        p("II. SYSTEM ARCHITECTURE", S_H1),
        p("SkyGraph follows a layered pipeline that separates verified symbolic facts from neural proposals and natural language generation:"),
        p("<b>1. Data Validation and ETL:</b> CSV tables are checked for schema validity, identifier integrity, numeric ranges, and geometry before <font name='Courier'>src/build_kg.py</font> builds the RDF graph.", S_BULLET),
        p("<b>2. Ontology and A-Box Storage:</b> The OWL schema (259 triples) and instance graph (2,105 triples) use stable URIs under <font name='Courier'>https://krr.example.org/fd/</font>.", S_BULLET),
        p("<b>3. Symbolic Reasoning:</b> Rules R0 to R6 derive 3,048 inferred triples with recursive provenance traces distinguishing explicit premises from derived conclusions.", S_BULLET),
        p("<b>4. Multi-Engine Query Verification:</b> Sixteen SPARQL 1.1 [2] queries (q01 to q16) answering 15 competency questions (CQ1 to CQ15) are cross-checked across Python materialisation, RDFLib with OWL-RL, and GraphDB 11.5.1.", S_BULLET),
        p("<b>5. Hybrid Link Prediction:</b> A TransE model [1] trained across three random seeds proposes candidate connections, which are filtered by symbolic runway, range, and airspace rules without inserting unverified links into the graph.", S_BULLET),
        p("<b>6. Grounded LLM and Dashboard:</b> User questions retrieve structured SPARQL rows with evidence IDs (E0 to En) before passing context to the configured language model [3], served through a local web dashboard.", S_BULLET),
        p("III. DATASET, ONTOLOGY, AND SOURCE TRACEABILITY", S_H1),
        p(
            "The ontology defines core classes including Airport, InternationalAirport, Runway, AircraftType, WidebodyAircraft, RouteSegment, Country, AirspaceZone, RestrictedZone, ProhibitedZone, WeatherHazard, and DispatchScenario. Object properties such as <font name='Courier'>networkReachable</font> (symmetric and transitive) and <font name='Courier'>connectedTo</font> (symmetric) capture connectivity, while <font name='Courier'>hasRunway</font> and <font name='Courier'>runwayOf</font> form inverse pairs."
        ),
        p(
            "Every graph entity traces directly back to validated CSV source rows. For example, Islamabad International Airport (OPIS) maps CSV latitude 33.5607, longitude 72.8516, and runway 15/33 (3,658 m) into <font name='Courier'>fdr:airport-OPIS</font> inside the 2,105-triple A-Box (Fig. 2). External consistency checks against OurAirports [4] and OpenAP [5] are recorded in <font name='Courier'>Results/source_audit.json</font>, and Natural Earth [6] supplies the offline map background."
        ),
        p("IV. SYMBOLIC REASONING AND EXPLAINABILITY", S_H1),
        p(
            "The rule engine executes rules R0 through R6 with zero validation inconsistencies: R0 computes the longest runway per airport, R1 infers runway suitability (<font name='Courier'>isSuitableFor</font>), R2 infers segment blockers (<font name='Courier'>blockedBy</font>) from active restricted zones or hazards, R3 derives aircraft range violations (<font name='Courier'>exceedsRangeOf</font>), R4 derives closed-world segment feasibility (<font name='Courier'>isFeasibleFor</font>), R5 derives valid diversion candidates (<font name='Courier'>hasDiversionCandidate</font>), and R6 classifies hub airports (<font name='Courier'>HubAirport</font>, >= 14 incident segments)."
        ),
        p("Three explicit inference and model-explanation examples (from <font name='Courier'>Results/inference_examples.md</font> and Gemini run <font name='Courier'>run-20261129T142116495120Z</font>) demonstrate provenance (Fig. 3):"),
        p(f"<b>• CQ4 (Suitability, R0 + R1):</b> Explicit facts (OPIS runway 15/33 = 3,658 m, A380-800 minRunwayM = 3,000 m) infer <font name='Courier'>fdr:airport-OPIS fd:isSuitableFor fdr:aircraft-A380-800</font>. Grounded model explanation: <i>\"{escape(cq4_exp)}\"</i>", S_BULLET),
        p(f"<b>• CQ5 (Blocked Segment, R2):</b> Explicit facts (KHI-DXB crossesZone RZ-ALPHA, RZ-ALPHA isActive true) infer <font name='Courier'>fdr:segment-OPKC-OMDB fd:blockedBy fdr:zone-RZ-ALPHA</font>. Grounded model explanation: <i>\"{escape(cq5_exp)}\"</i>", S_BULLET),
        p(f"<b>• CQ10 (Diversion Candidate, R5):</b> Explicit facts (Scenario S1, A380-800, remainingRangeKm 1,500 km, OPKC distance 318.8 km, operational and suitable) infer <font name='Courier'>fdr:scenario-S1 fd:hasDiversionCandidate fdr:airport-OPKC</font>. Grounded model explanation: <i>\"{escape(cq10_exp)}\"</i>", S_BULLET),
        p("V. COMPETENCY QUESTIONS AND SPARQL VERIFICATION", S_H1),
        p(
            "Fifteen formal competency questions (CQ1 to CQ15) map to 16 SPARQL queries (q01 to q16) and the Dijkstra feasible-subgraph router (<font name='Courier'>src/routing.py</font>). All 16 queries pass with identical result multisets in the Python verifier, the local RDFLib OWL-RL engine, and GraphDB 11.5.1 (see Appendix A for full CQ-to-ontology mapping and representative queries/outputs). Modifying <font name='Courier'>outputs/runtime_practice.rq</font> from &gt; 3500 m to &gt; 4000 m updated the returned rows from 37 to 14 (Fig. 4)."
        ),
        p("VI. TRANSE LINK PREDICTION AND HYBRID FILTERING", S_H1),
        p(
            "We trained a TransE embedding model [1] over the connectivity split across three random seeds (7, 17, and 27) using typed negative sampling. Table I summarizes the measured ranking performance."
        ),
        make_table(
            [
                ["Model / Baseline", "Average MRR", "Notes"],
                ["Popularity Baseline", "0.503", "Strong frequency baseline"],
                ["TransE (Seeds 7, 17, 27)", "0.346", "0.371 / 0.301 / 0.367"],
            ],
            [105, 55, 90],
            "TABLE I. TRANSE LINK PREDICTION RESULTS (3 SEEDS)",
        ),
        p(
            "We honestly report that TransE does not outperform the popularity baseline on this compact graph. However, the hybrid contribution lies in the symbolic safety filter: when TransE proposes candidate connections, the symbolic layer checks range and restricted airspace constraints and rejects 61.35% of invalid proposals before any suggestion reaches the user (Fig. 5)."
        ),
        p("VII. GROUNDED LLM EVALUATION AND DASHBOARD", S_H1),
        p(
            "We evaluated a 10-question paired benchmark (CQ1–CQ7, CQ10, CQ11, CQ13) using Gemini (<font name='Courier'>gemini-3.5-flash-lite</font>) at temperature 0 under Condition A (LLM-only) and Condition B (LLM + KG evidence rows) [3]. Table II reports the question-by-question outcomes from run <font name='Courier'>run-20261129T142116495120Z</font>. Overall, LLM-only scored 0/10 exact correctness (macro precision 0.025, macro recall 0.010, 0/10 valid evidence), while LLM + KG scored 10/10 exact correctness (macro precision 1.000, macro recall 1.000, 10/10 valid evidence; Fig. 6)."
        ),
        make_table(
            per_cq_rows,
            [30, 28, 96, 96],
            "TABLE II. QUESTION-BY-QUESTION 10-CQ EVALUATION (GEMINI-3.5-FLASH-LITE)",
        ),
        p(
            "In Knowledge Explorer, unseen natural-language questions retrieve bounded entity neighbourhoods via SPARQL (Fig. 7). When asked for unavailable data such as live fuel prices, the system detects missing graph evidence and abstains rather than fabricating values (Fig. 8). Figs. 9–11 show Operations, Knowledge Explorer, and Evaluation Studio."
        ),
        p("VIII. EXTERNAL TOOL VERIFICATION", S_H1),
        p(
            "To confirm standard semantic web interoperability, the ontology and instance graph were loaded into GraphDB 11.5.1 (OWL2-RL Optimized) and Protégé 5.6.9 (HermiT 1.4.3.456). Figs. 12–16 document GraphDB repository setup, import (259 schema and 2,105 A-Box triples), q09 execution (12 rows), inferred RZ-ALPHA blocking, and the OPIS visual neighborhood. Figs. 17–19 show Protégé class hierarchy, object property characteristics, and HermiT classification. Fig. 20 shows the shared GitHub repository on main."
        ),
        p("IX. LIMITATIONS, TEAM CONTRIBUTIONS, AND CONCLUSION", S_H1),
        p(
            "<b>Limitations:</b> The snapshot uses curated academic data and simplified straight-line geometry rather than live NOTAMs, wind, fuel reserves, or ETOPS rules. TransE underperforms the popularity baseline on this small graph, and entity-neighborhood retrieval is not a full natural-language SPARQL planner."
        ),
        p("<b>Team Contributions (Verified Revision <font name='Courier'>43831e7</font>):</b>"),
        p("• <b>Huzaifa Mudassar (24i-0050, Huzaifa1102):</b> OWL ontology, inference rules R0–R6, GraphDB/Protégé verification (<font name='Courier'>7c224ce</font>), TransE hybrid filtering, and web dashboard (<font name='Courier'>6bd4887</font>, <font name='Courier'>abe103b</font>).", S_BULLET),
        p("• <b>Abdul Samad (24i-0095, Abdul-Samad-17):</b> GitHub administration, CSV curation and RDF ETL, source provenance audit, grounded Gemini evaluation, and final IEEE report (<font name='Courier'>43831e7</font>).", S_BULLET),
        p("• <b>Shaheed Khan (24i-0037, MSK456):</b> 15 competency questions, 16 SPARQL queries, RDFLib/OWL-RL parity checks, symbolic proofs, runtime query testing, and verification of all 73 total tests (which include the 11 dashboard tests).", S_BULLET),
        p(
            "<b>Conclusion:</b> SkyGraph achieved complete structured-answer correctness on these ten snapshot questions (0/10 ungrounded to 10/10 KG-grounded) while keeping every routing decision auditable through explicit OWL/RDF facts and symbolic rules. This result demonstrates snapshot-grounded accuracy and does not establish universal hallucination elimination."
        ),
        p("REFERENCES", S_H1),
        p("[1] A. Bordes, N. Usunier, A. Garcia-Duran, J. Weston, and O. Yakhnenko, \"Translating embeddings for modeling multi-relational data,\" in <i>Proc. NeurIPS</i>, 2013. Available: <link href='https://proceedings.neurips.cc/paper/2013/file/1cecc7a77928ca8133fa24680a88d2f9-Paper.pdf' color='#1a4a8e'>https://proceedings.neurips.cc/paper/2013/file/1cecc7a77928ca8133fa24680a88d2f9-Paper.pdf</link>", S_BULLET),
        p("[2] S. Harris and A. Seaborne, \"SPARQL 1.1 Query Language,\" W3C Recommendation, 2013. Available: <link href='https://www.w3.org/TR/sparql11-query/' color='#1a4a8e'>https://www.w3.org/TR/sparql11-query/</link>", S_BULLET),
        p("[3] P. Lewis et al., \"Retrieval-augmented generation for knowledge-intensive NLP tasks,\" in <i>Proc. NeurIPS</i>, 2020. DOI: <link href='https://doi.org/10.48550/arXiv.2005.11401' color='#1a4a8e'>https://doi.org/10.48550/arXiv.2005.11401</link>", S_BULLET),
        p("[4] OurAirports Open Data, <link href='https://ourairports.com/data/' color='#1a4a8e'>https://ourairports.com/data/</link>.", S_BULLET),
        p("[5] OpenAP Aircraft Performance Model, <link href='https://github.com/TUDelft-CNS-ATM/openap' color='#1a4a8e'>https://github.com/TUDelft-CNS-ATM/openap</link>.", S_BULLET),
        p("[6] Natural Earth Public Domain Basemap, <link href='https://www.naturalearthdata.com/about/terms-of-use/' color='#1a4a8e'>https://www.naturalearthdata.com/about/terms-of-use/</link>.", S_BULLET),
        NextPageTemplate("OneCol"),
        PageBreak(),
        p("APPENDIX A. COMPETENCY QUESTION MAPPING AND REPRESENTATIVE QUERIES", S_H1_LEFT),
        make_table(
            [
                ["CQ", "Competency Question Summary", "KG Elements", "Query / Rules"],
                ["CQ1", "Pakistan airports, IATA/ICAO, coordinates", "Airport, Country, locatedIn, iataCode, icaoCode", "q01 / -"],
                ["CQ2", "Runways longer than 3,500 m", "Airport, Runway, hasRunway, runwayLengthM", "q02 / -"],
                ["CQ3", "Airport and runway counts per country", "Airport, Runway, Country, locatedIn", "q05 / rdfs:range"],
                ["CQ4", "Suitable airport count per aircraft", "Airport, AircraftType, isSuitableFor", "q12 / R0, R1"],
                ["CQ5", "Blocked segments by active zone/hazard", "RouteSegment, RestrictedZone, WeatherHazard, blockedBy", "q06 / R2, subClassOf"],
                ["CQ6", "Countries with active-hazard endpoints", "WeatherHazard, RouteSegment, Airport, Country", "q07 / -"],
                ["CQ7", "Two-leg ISB-DXB routes for A380", "RouteSegment, AircraftType, isFeasibleFor", "q09 / R1-R4"],
                ["CQ8", "All airports reachable from ISB", "Airport, connectedTo (symmetric)", "q08 / Symmetric"],
                ["CQ9", "Direct and 2-hop A380-suitable from ISB", "Airport, RouteSegment, isSuitableFor", "q04, q15 / Symmetric, R1"],
                ["CQ10", "Diversion candidates (S1, A380, 1500 km)", "DispatchScenario, PositionDistance, hasDiversionCandidate", "q10 / R5 (R0, R1)"],
                ["CQ11", "Suitable for ATR 72 but not A320", "Airport, AircraftType, isSuitableFor", "q11 / R1, NOT EXISTS"],
                ["CQ12", "All hazards, severity, affected segments", "WeatherHazard, RouteSegment, severity, isActive", "q03 / -"],
                ["CQ13", "Direct KHI-DXB feasibility for B737-800", "RouteSegment, blockedBy, exceedsRangeOf, isFeasibleFor", "q13, q14 / R2, R3, R4"],
                ["CQ14", "Shortest feasible KHI-DXB route (B737-800)", "RouteSegment, isFeasibleFor, distanceKm", "routing.py / R1-R4"],
                ["CQ15", "Hub airports (>= 14 incident segments)", "Airport, HubAirport, RouteSegment", "q16 / R6"],
            ],
            [36, 165, 195, 120],
            "TABLE III. COMPLETE 15-CQ TO ONTOLOGY, QUERY, AND RULE MAPPING",
        ),
    ]

    for qid in ["q06", "q09", "q10", "q14"]:
        qp = next((ROOT / "SPARQL_Queries").glob(qid + "_*.rq"))
        cp = next((ROOT / "Results" / "graphdb").glob(qid + "*.csv"))
        with cp.open(encoding="utf-8", newline="") as f:
            rows = list(csv.reader(f))
        story.append(p(f"Representative Query: {escape(qp.name)}", S_H2_LEFT))
        story.append(Preformatted(qp.read_text(encoding="utf-8").strip(), S_CODE))
        col_w = [FULL_W / len(rows[0])] * len(rows[0]) if rows else [FULL_W]
        story.append(make_table(rows, col_w, f"GraphDB Output CSV for {qid} ({len(rows) - 1} rows)"))

    story.append(PageBreak())
    story.append(p("APPENDIX B. FULL-WIDTH VISUAL EVIDENCE (FIGURES 1–20)", S_H1_LEFT))
    figures = [
        ("Visualization/kg_network_overview.png", "Fig. 1. Generated overview of the SkyGraph knowledge graph network."),
        ("Evidence/14_source_to_graph.jpg", "Fig. 2. Source CSV to RDF graph trace for OPIS showing the 2,105-triple A-Box."),
        ("Evidence/15_three_inferred_facts.jpg", "Fig. 3. Recursive symbolic proof output distinguishing stored premises from inferred facts."),
        ("Evidence/18_runtime_query_change.jpg", "Fig. 4. Runtime SPARQL filter modification from 3,500 m (37 rows) to 4,000 m (14 rows)."),
        ("Evidence/03_dashboard_hybrid.jpg", "Fig. 5. Hybrid reasoning view showing accepted and symbolically rejected proposals."),
        ("Evidence/13_anthropic_comparison.png", "Fig. 6. Evaluation Studio showing 0/10 LLM-only vs 10/10 KG-grounded accuracy."),
        ("Evidence/16_unseen_question.jpg", "Fig. 7. Unseen question retrieval and grounded answering in Knowledge Explorer."),
        ("Evidence/17_insufficient_evidence.jpg", "Fig. 8. Insufficient-evidence handling for a query outside graph coverage (live fuel price)."),
        ("Evidence/01_dashboard_operations.jpg", "Fig. 9. Operations view showing feasible KHI-UET-DXB routing and RZ-ALPHA blocker."),
        ("Evidence/02_dashboard_knowledge.jpg", "Fig. 10. Knowledge Explorer executing formal competency question CQ7."),
        ("Evidence/04_dashboard_evaluation.jpg", "Fig. 11. Evaluation Studio displaying embedding metrics and model status."),
        ("Evidence/05_graphdb_repository.jpg", "Fig. 12. GraphDB flightdispatch repository configured with OWL2-RL Optimized."),
        ("Evidence/06_graphdb_import.jpg", "Fig. 13. Successful import of schema (259 triples) and A-Box (2,105 triples) in GraphDB."),
        ("Evidence/07_graphdb_query_q09.jpg", "Fig. 14. GraphDB execution of query q09 returning 12 feasible two-leg paths."),
        ("Evidence/08_graphdb_inference.jpg", "Fig. 15. GraphDB inferred blockedBy relationship for RZ-ALPHA."),
        ("Evidence/09_graphdb_visual_graph.jpg", "Fig. 16. GraphDB visual graph neighborhood around Islamabad (OPIS)."),
        ("Evidence/10_protege_hierarchy.png", "Fig. 17. Protégé 5.6.9 ontology class hierarchy."),
        ("Evidence/11_protege_properties.png", "Fig. 18. Protégé object property characteristics (networkReachable)."),
        ("Evidence/12_protege_reasoner.png", "Fig. 19. Protégé HermiT reasoner classification."),
        ("Evidence/19_github_revision.jpg", "Fig. 20. Shared GitHub repository showing the main branch and commit history."),
    ]
    for path, cap in figures:
        story.append(fig_full(path, cap))

    doc.build(story)
    print(f"Built {OUT_PDF}")


if __name__ == "__main__":
    build()
