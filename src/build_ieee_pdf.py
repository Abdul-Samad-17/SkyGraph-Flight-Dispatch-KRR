"""Build the IEEE two-column final report PDF (DELIVERABLES/FINAL_REPORT.pdf)
matching Report/AI3001_Final_Project_Report.tex and embedding all 20 figures.
"""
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
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether,
)

ROOT = Path(__file__).resolve().parents[1]
OUT_PDF = ROOT / "DELIVERABLES" / "FINAL_REPORT.pdf"

PAGE_W, PAGE_H = letter  # 612 x 792 pt
MARGIN_X = 48
MARGIN_TOP = 50
MARGIN_BOT = 48
GUTTER = 16
COL_W = (PAGE_W - 2 * MARGIN_X - GUTTER) / 2  # ~250 pt

S_TITLE = ParagraphStyle(
    "IEEETitle", fontName="Times-Bold", fontSize=18, leading=21, alignment=TA_CENTER, spaceAfter=6
)
S_AUTHORS = ParagraphStyle(
    "IEEEAuthors", fontName="Times-Roman", fontSize=10.5, leading=13, alignment=TA_CENTER, spaceAfter=2
)
S_AFFIL = ParagraphStyle(
    "IEEEAffil", fontName="Times-Italic", fontSize=9, leading=11.5, alignment=TA_CENTER, spaceAfter=10
)
S_ABS = ParagraphStyle(
    "IEEEAbstract", fontName="Times-Roman", fontSize=9, leading=11.5, alignment=TA_JUSTIFY, spaceAfter=5
)
S_KW = ParagraphStyle(
    "IEEEKeywords", fontName="Times-Italic", fontSize=9, leading=11.5, alignment=TA_JUSTIFY, spaceAfter=8
)
S_H1 = ParagraphStyle(
    "IEEEH1", fontName="Times-Bold", fontSize=10, leading=12.5, alignment=TA_CENTER, spaceBefore=9, spaceAfter=4
)
S_BODY = ParagraphStyle(
    "IEEEBody", fontName="Times-Roman", fontSize=9.5, leading=12, alignment=TA_JUSTIFY, spaceAfter=4.5
)
S_BULLET = ParagraphStyle(
    "IEEEBullet", fontName="Times-Roman", fontSize=9.2, leading=11.5, alignment=TA_JUSTIFY, leftIndent=10, spaceAfter=3
)
S_CAP = ParagraphStyle(
    "IEEECaption", fontName="Times-Roman", fontSize=8.2, leading=10, alignment=TA_CENTER, spaceAfter=7, textColor=colors.HexColor("#222222")
)
S_TBL_CAP = ParagraphStyle(
    "IEEETblCap", fontName="Times-Bold", fontSize=8.5, leading=10.5, alignment=TA_CENTER, spaceBefore=5, spaceAfter=3
)
S_CELL = ParagraphStyle(
    "IEEECell", fontName="Times-Roman", fontSize=8, leading=9.8, alignment=TA_LEFT
)
S_CELL_HDR = ParagraphStyle(
    "IEEECellHdr", fontName="Times-Bold", fontSize=8, leading=9.8, alignment=TA_LEFT
)


def p(text, style=S_BODY):
    return Paragraph(text, style)


def fig(rel_path, caption, max_h=155):
    path = ROOT / rel_path
    if not path.exists():
        matches = list(path.parent.glob(path.stem + ".*"))
        if not matches:
            return p(f"[Missing figure: {escape(rel_path)}]", S_CAP)
        path = matches[0]
    with PILImage.open(path) as im:
        w, h = im.size
    scale = min((COL_W - 4) / w, max_h / h)
    img = Image(str(path), width=w * scale, height=h * scale)
    img.hAlign = "CENTER"
    return KeepTogether([Spacer(1, 3), img, Spacer(1, 2), Paragraph(caption, S_CAP)])


def make_table(rows, col_widths, caption):
    data = []
    for idx, row in enumerate(rows):
        st = S_CELL_HDR if idx == 0 else S_CELL
        data.append([Paragraph(str(c), st) for c in row])
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(
        TableStyle(
            [
                ("LINEABOVE", (0, 0), (-1, 0), 1.0, colors.black),
                ("LINEBELOW", (0, 0), (-1, 0), 0.7, colors.black),
                ("LINEBELOW", (0, -1), (-1, -1), 1.0, colors.black),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    return KeepTogether([Paragraph(caption, S_TBL_CAP), t, Spacer(1, 6)])


def draw_page(canvas, doc):
    canvas.saveState()
    canvas.setFont("Times-Roman", 8.5)
    canvas.drawString(MARGIN_X, 26, "AI-3001 Knowledge Representation and Reasoning | SkyGraph Final Report")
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

    banner_h = 128
    first_frames = [
        Frame(MARGIN_X, PAGE_H - MARGIN_TOP - banner_h, PAGE_W - 2 * MARGIN_X, banner_h, id="banner", topPadding=0, bottomPadding=0, leftPadding=0, rightPadding=0),
        Frame(MARGIN_X, MARGIN_BOT, COL_W, PAGE_H - MARGIN_TOP - banner_h - MARGIN_BOT - 6, id="f1_left", topPadding=0, bottomPadding=0, leftPadding=0, rightPadding=0),
        Frame(MARGIN_X + COL_W + GUTTER, MARGIN_BOT, COL_W, PAGE_H - MARGIN_TOP - banner_h - MARGIN_BOT - 6, id="f1_right", topPadding=0, bottomPadding=0, leftPadding=0, rightPadding=0),
    ]
    two_col_frames = [
        Frame(MARGIN_X, MARGIN_BOT, COL_W, PAGE_H - MARGIN_TOP - MARGIN_BOT, id="left", topPadding=0, bottomPadding=0, leftPadding=0, rightPadding=0),
        Frame(MARGIN_X + COL_W + GUTTER, MARGIN_BOT, COL_W, PAGE_H - MARGIN_TOP - MARGIN_BOT, id="right", topPadding=0, bottomPadding=0, leftPadding=0, rightPadding=0),
    ]
    doc.addPageTemplates(
        [
            PageTemplate(id="FirstPage", frames=first_frames, onPage=draw_page),
            PageTemplate(id="TwoCol", frames=two_col_frames, onPage=draw_page),
        ]
    )

    story = [
        p("SkyGraph: Knowledge-Grounded Flight Dispatch and Weather Routing System", S_TITLE),
        p("Huzaifa Mudassar (24i-0050), Abdul Samad (24i-0095), Shaheed Khan (24i-0037)", S_AUTHORS),
        p(
            "Department of Artificial Intelligence, FAST-NUCES, Islamabad, Pakistan | AI-3001 Knowledge Representation and Reasoning<br/>"
            "Repository: https://github.com/Abdul-Samad-17/SkyGraph-Flight-Dispatch-KRR",
            S_AFFIL,
        ),
        FrameBreak(),
        NextPageTemplate("TwoCol"),
        p(
            "<b><i>Abstract</i></b>—Flight dispatch requires checking many rules at the same time, including runway length, aircraft range, airport status, active airspace restrictions, and weather hazards. General language models often miss or invent local operational facts when asked about these constraints directly. This paper presents SkyGraph, a knowledge-grounded flight dispatch and routing system built for AI-3001. In Iteration 1, we built a curated aviation dataset, an OWL ontology with 259 schema triples, an RDF knowledge graph with 2,105 explicit instance triples, symbolic rules (R0 to R6) that derive 3,048 new triples, and 16 formal competency queries. In Iteration 2, we added TransE link prediction with symbolic constraint filtering, a retrieval-grounded question answering pipeline, an interactive web dashboard, and full cross-verification in GraphDB and Protégé. Across a 10-question paired evaluation using Gemini (<font name='Courier'>gemini-3.5-flash-lite</font>), the ungrounded model achieved 0/10 exact correctness, while the knowledge-grounded pipeline achieved 10/10 exact correctness and 10/10 valid evidence citations. All 16 SPARQL queries match across Python, OWL-RL, and GraphDB, and all 73 unit tests and 11 dashboard tests pass.",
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
            "SkyGraph solves this problem using an explicit Knowledge Representation and Reasoning (KRR) architecture. Instead of relying on unstructured text or unverified model memory, every airport, runway, aircraft type, route segment, airspace zone, and weather hazard is stored as typed RDF data governed by an OWL ontology. Symbolic rules compute suitability, blocked segments, and valid diversion options transparently. Modern neural components, including TransE link prediction and a retrieval-grounded language model, are kept strictly behind symbolic verification and abstention guards. The dataset used in this project is an academic snapshot with curated and fictional hazard scenarios for coursework evaluation, not real-world aviation clearance."
        ),
        p("II. SYSTEM ARCHITECTURE", S_H1),
        p("SkyGraph follows a layered pipeline that separates verified symbolic facts from neural proposals and natural language generation:"),
        p("<b>1. Data Validation and ETL:</b> CSV tables are checked for schema validity, identifier integrity, numeric ranges, and geometry before <font name='Courier'>src/build_kg.py</font> builds the RDF graph.", S_BULLET),
        p("<b>2. Ontology and A-Box Storage:</b> The OWL schema (259 triples) and instance graph (2,105 triples) use stable URIs under <font name='Courier'>https://krr.example.org/fd/</font>.", S_BULLET),
        p("<b>3. Symbolic Reasoning:</b> Rules R0 to R6 derive 3,048 inferred triples with recursive provenance traces distinguishing explicit premises from derived conclusions.", S_BULLET),
        p("<b>4. Multi-Engine Query Verification:</b> Sixteen SPARQL 1.1 queries (q01 to q16) are cross-checked across Python materialisation, RDFLib with OWL-RL, and GraphDB 11.5.1.", S_BULLET),
        p("<b>5. Hybrid Link Prediction:</b> A TransE model trained across three random seeds proposes candidate connections, which are filtered by symbolic runway, range, and airspace rules without inserting unverified links into the graph.", S_BULLET),
        p("<b>6. Grounded LLM and Dashboard:</b> User questions retrieve structured SPARQL rows with evidence IDs (E0 to En) before passing context to the configured language model, served through a local web dashboard.", S_BULLET),
        p("III. DATASET, ONTOLOGY, AND SOURCE TRACEABILITY", S_H1),
        p(
            "The ontology defines core classes including Airport, InternationalAirport, Runway, AircraftType, WidebodyAircraft, RouteSegment, Country, AirspaceZone, RestrictedZone, ProhibitedZone, WeatherHazard, and DispatchScenario. Object properties such as <font name='Courier'>networkReachable</font> (symmetric and transitive) and <font name='Courier'>connectedTo</font> (symmetric) capture connectivity, while <font name='Courier'>hasRunway</font> and <font name='Courier'>runwayOf</font> form inverse pairs."
        ),
        fig("Visualization/kg_network_overview.png", "Fig. 1. Generated overview of the SkyGraph knowledge graph network."),
        p(
            "Every graph entity traces directly back to validated CSV source rows. Fig. 2 shows the live trace for Islamabad International Airport (OPIS), mapping CSV latitude 33.5607, longitude 72.8516, and runway 15/33 (3,658 m) into <font name='Courier'>fdr:airport-OPIS</font> inside the 2,105-triple A-Box. External consistency checks against OurAirports and OpenAP are recorded in <font name='Courier'>Results/source_audit.json</font>."
        ),
        fig("Evidence/14_source_to_graph.jpg", "Fig. 2. Source CSV to RDF graph trace for OPIS showing the 2,105-triple A-Box."),
        p("IV. SYMBOLIC REASONING AND EXPLAINABILITY", S_H1),
        p(
            "The rule engine executes rules R0 through R6 to infer aircraft-airport suitability (R1), airspace and weather segment blockers (R2), feasible two-leg diversion options (R3), closed-world route feasibility (R4), and transitive network reachability. Zero validation inconsistencies are reported."
        ),
        fig("Evidence/15_three_inferred_facts.jpg", "Fig. 3. Recursive symbolic proof output distinguishing stored premises from inferred facts."),
        p("V. COMPETENCY QUESTIONS AND SPARQL VERIFICATION", S_H1),
        p(
            "Sixteen formal competency questions (CQ1 to CQ16) cover airport filtering, runway suitability, weather and restricted-zone hazards, two-hop routing (q09, returning 12 feasible paths), and diversion planning. All 16 queries pass with identical result multisets in the Python verifier, the local RDFLib OWL-RL engine, and the GraphDB endpoint. To verify runtime adaptability, we modified <font name='Courier'>outputs/runtime_practice.rq</font> from &gt; 3500 m to &gt; 4000 m, reducing returned rows from 37 to 14 (Fig. 4)."
        ),
        fig("Evidence/18_runtime_query_change.jpg", "Fig. 4. Runtime SPARQL filter modification from 3,500 m (37 rows) to 4,000 m (14 rows)."),
        p("VI. TRANSE LINK PREDICTION AND HYBRID FILTERING", S_H1),
        p(
            "We trained a TransE embedding model over the connectivity split across three random seeds (7, 17, and 27) using typed negative sampling. Table I summarizes the measured ranking performance."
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
        fig("Evidence/03_dashboard_hybrid.jpg", "Fig. 5. Hybrid reasoning view showing accepted and symbolically rejected proposals."),
        p("VII. GROUNDED LLM EVALUATION AND DASHBOARD", S_H1),
        p(
            "We evaluated a 10-question paired benchmark (CQ1–CQ7, CQ10, CQ11, CQ13) using Gemini (<font name='Courier'>gemini-3.5-flash-lite</font>) at temperature 0 under Condition A (LLM-only) and Condition B (LLM + KG evidence rows). Table II and Fig. 6 show the measured results from run <font name='Courier'>run-20261129T134335619004Z</font>."
        ),
        make_table(
            [
                ["Setting", "Calls", "Exact Correct", "Prec / Rec", "Evidence"],
                ["LLM Only (A)", "10/10", "0/10 (0.0%)", "0.00 / 0.00", "0/10"],
                ["LLM + KG (B)", "10/10", "10/10 (100%)", "1.00 / 1.00", "10/10"],
            ],
            [62, 34, 56, 52, 46],
            "TABLE II. PAIRED 10-CQ EVALUATION (GEMINI-3.5-FLASH-LITE)",
        ),
        fig("Evidence/13_anthropic_comparison.png", "Fig. 6. Evaluation Studio showing 0/10 LLM-only vs 10/10 KG-grounded accuracy."),
        p(
            "In Knowledge Explorer, unseen natural-language questions retrieve bounded entity neighbourhoods via SPARQL (Fig. 7). When asked for unavailable data such as live fuel prices, the system detects missing graph evidence and abstains rather than fabricating values (Fig. 8). Figs. 9–11 show Operations, Knowledge Explorer, and Evaluation Studio."
        ),
        fig("Evidence/16_unseen_question.jpg", "Fig. 7. Unseen question retrieval and grounded answering in Knowledge Explorer."),
        fig("Evidence/17_insufficient_evidence.jpg", "Fig. 8. Insufficient-evidence handling for a query outside graph coverage (live fuel price)."),
        fig("Evidence/01_dashboard_operations.jpg", "Fig. 9. Operations view showing feasible KHI-UET-DXB routing and RZ-ALPHA blocker."),
        fig("Evidence/02_dashboard_knowledge.jpg", "Fig. 10. Knowledge Explorer executing formal competency question CQ7."),
        fig("Evidence/04_dashboard_evaluation.jpg", "Fig. 11. Evaluation Studio displaying embedding metrics and model status."),
        p("VIII. EXTERNAL TOOL VERIFICATION", S_H1),
        p(
            "To confirm standard semantic web interoperability, the ontology and instance graph were loaded into GraphDB 11.5.1 (OWL2-RL Optimized) and Protégé 5.6.9 (HermiT 1.4.3.456). Figs. 12–16 document GraphDB repository setup, import, q09 execution (12 rows), inferred RZ-ALPHA blocking, and the OPIS visual neighborhood. Figs. 17–19 show Protégé class hierarchy, object property characteristics, and HermiT classification. Fig. 20 shows the shared GitHub repository on main."
        ),
        fig("Evidence/05_graphdb_repository.jpg", "Fig. 12. GraphDB flightdispatch repository configured with OWL2-RL Optimized."),
        fig("Evidence/06_graphdb_import.jpg", "Fig. 13. Successful import of schema (259 triples) and A-Box (2,105 triples) in GraphDB."),
        fig("Evidence/07_graphdb_query_q09.jpg", "Fig. 14. GraphDB execution of query q09 returning 12 feasible two-leg paths."),
        fig("Evidence/08_graphdb_inference.jpg", "Fig. 15. GraphDB inferred blockedBy relationship for RZ-ALPHA."),
        fig("Evidence/09_graphdb_visual_graph.jpg", "Fig. 16. GraphDB visual graph neighborhood around Islamabad (OPIS)."),
        fig("Evidence/10_protege_hierarchy.png", "Fig. 17. Protégé 5.6.9 ontology class hierarchy."),
        fig("Evidence/11_protege_properties.png", "Fig. 18. Protégé object property characteristics (networkReachable)."),
        fig("Evidence/12_protege_reasoner.png", "Fig. 19. Protégé HermiT reasoner classification."),
        fig("Evidence/19_github_revision.jpg", "Fig. 20. Shared GitHub repository showing the main branch and commit history."),
        p("IX. LIMITATIONS, TEAM CONTRIBUTIONS, AND CONCLUSION", S_H1),
        p(
            "<b>Limitations:</b> The snapshot uses curated academic data and simplified straight-line geometry rather than live NOTAMs, wind, fuel reserves, or ETOPS rules. TransE underperforms the popularity baseline on this small graph, and entity-neighborhood retrieval is not a full natural-language SPARQL planner."
        ),
        p("<b>Team Contributions:</b>"),
        p("• <b>Huzaifa Mudassar (24i-0050, Huzaifa1102):</b> OWL ontology, inference rules R0–R6, GraphDB/Protégé verification, TransE hybrid filtering, and web dashboard.", S_BULLET),
        p("• <b>Abdul Samad (24i-0095, Abdul-Samad-17):</b> GitHub administration, CSV curation and RDF ETL, source provenance audit, grounded Gemini evaluation, and final IEEE report.", S_BULLET),
        p("• <b>Shaheed Khan (24i-0037, MSK456):</b> Competency questions, SPARQL query suite, RDFLib/OWL-RL parity checks, symbolic proofs, runtime query testing, and test suite verification.", S_BULLET),
        p(
            "<b>Conclusion:</b> SkyGraph demonstrates that combining explicit OWL/RDF modeling, deterministic symbolic rules, and retrieval-grounded language generation eliminates ungrounded hallucinations (0% to 100% accuracy on snapshot queries) while keeping every routing decision auditable."
        ),
        p("REFERENCES", S_H1),
        p("[1] A. Bordes, N. Usunier, A. Garcia-Duran, J. Weston, and O. Yakhnenko, \"Translating embeddings for modeling multi-relational data,\" in <i>Proc. NeurIPS</i>, 2013.", S_BULLET),
        p("[2] S. Harris and A. Seaborne, \"SPARQL 1.1 Query Language,\" W3C Recommendation, 2013.", S_BULLET),
        p("[3] P. Lewis et al., \"Retrieval-augmented generation for knowledge-intensive NLP tasks,\" in <i>Proc. NeurIPS</i>, 2020.", S_BULLET),
        p("[4] OurAirports Open Data, https://ourairports.com/data/.", S_BULLET),
        p("[5] OpenAP Aircraft Performance Model, https://github.com/TUDelft-CNS-ATM/openap.", S_BULLET),
        p("[6] Natural Earth Public Domain Basemap, https://www.naturalearthdata.com/.", S_BULLET),
    ]

    doc.build(story)
    print(f"Built {OUT_PDF}")


if __name__ == "__main__":
    build()
