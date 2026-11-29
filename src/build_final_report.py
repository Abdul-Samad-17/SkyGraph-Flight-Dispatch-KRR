"""Build the single consolidated course PDF from current, recorded project artifacts.
Install report dependencies with: python -m pip install -r requirements-report.txt
"""
import argparse, csv, json, re, subprocess, textwrap
from pathlib import Path
from html import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Image, Preformatted, KeepTogether
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs'; OUT.mkdir(exist_ok=True)
styles=getSampleStyleSheet()
fontdir=Path('C:/Windows/Fonts')
if (fontdir/'arial.ttf').exists():
    for name,file in [('Body','arial.ttf'),('Body-Bold','arialbd.ttf'),('Body-Italic','ariali.ttf'),('Body-BoldItalic','arialbi.ttf')]:
        pdfmetrics.registerFont(TTFont(name,str(fontdir/file)))
    pdfmetrics.registerFontFamily('Body',normal='Body',bold='Body-Bold',italic='Body-Italic',boldItalic='Body-BoldItalic')
    for style in styles.byName.values():
        if not hasattr(style, 'fontName'): continue
        style.fontName='Body-Bold' if 'Bold' in style.fontName else 'Body'

styles['BodyText'].fontSize=10; styles['BodyText'].leading=14; styles['BodyText'].spaceAfter=7
styles.add(ParagraphStyle(name='CodeSmall',fontName='Courier',fontSize=6.3,leading=8,spaceAfter=7))
styles.add(ParagraphStyle(name='SmallCell',fontSize=7.1,leading=9))
styles.add(ParagraphStyle(name='Caption',fontSize=8.5,leading=11,spaceAfter=12,textColor=colors.HexColor('#56516b')))
story=[]
DOC=None
PLACEHOLDERS=False
SLOT=0
def para(s,style='BodyText'):
    s=str(s).replace('\u2265','>=').replace('\u2013','-').replace('\u2014','-').replace('\u2192',' -> ').replace('\u2026','...').replace('\u2011','-')
    story.append(Paragraph(escape(s),styles[style]))
    if DOC is not None:
        name={'Title':'Title','Heading1':'Heading 1','Heading2':'Heading 2','Heading3':'Heading 3','Caption':'Caption'}.get(style,'Normal')
        DOC.add_paragraph(s,style=name)
def head(s): para(s,'Heading1')
def link(label,url):
    story.append(Paragraph(f'{escape(label)}: <link href="{escape(url,quote=True)}" color="#5143b7">{escape(url)}</link>',styles['BodyText']))
    if DOC is not None:
        from docx.oxml import OxmlElement
        from docx.oxml.ns import qn
        from docx.opc.constants import RELATIONSHIP_TYPE as RT
        paragraph=DOC.add_paragraph(label+': ')
        hyperlink=OxmlElement('w:hyperlink');hyperlink.set(qn('r:id'),paragraph.part.relate_to(url,RT.HYPERLINK,is_external=True))
        run=OxmlElement('w:r');properties=OxmlElement('w:rPr')
        colour=OxmlElement('w:color');colour.set(qn('w:val'),'344E78');properties.append(colour);run.append(properties)
        text=OxmlElement('w:t');text.text=url;run.append(text);hyperlink.append(run);paragraph._p.append(hyperlink)
def table(rows,widths=None):
    if DOC is not None:
        dt=DOC.add_table(rows=1,cols=len(rows[0]));dt.style='Table Grid';dt.autofit=False
        from docx.shared import Inches,Pt
        from docx.oxml import OxmlElement
        from docx.oxml.ns import qn
        borders=OxmlElement('w:tblBorders')
        for edge in ('top','left','bottom','right','insideH','insideV'):
            item=OxmlElement('w:'+edge);item.set(qn('w:val'),'single');item.set(qn('w:sz'),'4');item.set(qn('w:color'),'D9D9D9');borders.append(item)
        dt._tbl.tblPr.append(borders)
        repeat=OxmlElement('w:tblHeader');dt.rows[0]._tr.get_or_add_trPr().append(repeat)
        sizes=widths or [475/len(rows[0])]*len(rows[0])
        for cell,width in zip(dt.rows[0].cells,sizes):cell.width=Inches(width/72)
        for n,row in enumerate(rows):
            dc=dt.rows[0].cells if n==0 else dt.add_row().cells
            for cell,value,width in zip(dc,row,sizes):
                cell.width=Inches(width/72);cell.text=str(value)
                for paragraph in cell.paragraphs:
                    for run in paragraph.runs:run.font.size=Pt(8);run.bold=n==0
                if n==0:
                    shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E8EEF5');cell._tc.get_or_add_tcPr().append(shade)
        DOC.add_paragraph()
    cells=[[Paragraph(escape(str(x)),styles['SmallCell']) for x in row] for row in rows]
    t=Table(cells,colWidths=widths,repeatRows=1,hAlign='LEFT');t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#eae7f8')),('VALIGN',(0,0),(-1,-1),'TOP'),('GRID',(0,0),(-1,-1),.3,colors.HexColor('#d8d9e5')),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),6)]));story.append(t);story.append(Spacer(1,9))
def code(s):
    lines=[]
    for line in s.splitlines(): lines += textwrap.wrap(line,width=108,replace_whitespace=False,drop_whitespace=False) or ['']
    story.append(Preformatted('\n'.join(lines),styles['CodeSmall']))
    if DOC is not None:
        from docx.shared import Pt
        p=DOC.add_paragraph()
        r=p.add_run(s);r.font.name='Consolas';r.font.size=Pt(8)

def image(path,caption,maxheight=480):
    global SLOT
    p=ROOT/path
    if PLACEHOLDERS:
        SLOT+=1
        label=f'SCREENSHOT SLOT {SLOT:02d} | {p.stem}'
        para(label,'Heading3')
        box=Table([[Paragraph('INSERT YOUR SCREENSHOT HERE<br/><br/>'+escape(caption),styles['BodyText'])]],colWidths=[475],rowHeights=[190])
        box.setStyle(TableStyle([('BOX',(0,0),(-1,-1),.7,colors.gray),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('ALIGN',(0,0),(-1,-1),'CENTER')]))
        story.append(box)
        if DOC is not None:
            from docx.shared import Inches
            from docx.enum.table import WD_ROW_HEIGHT_RULE,WD_CELL_VERTICAL_ALIGNMENT
            t=DOC.add_table(rows=1,cols=1);t.style='Table Grid';t.rows[0].height=Inches(2.65);t.rows[0].height_rule=WD_ROW_HEIGHT_RULE.AT_LEAST
            t.cell(0,0).vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            t.cell(0,0).text='INSERT YOUR SCREENSHOT HERE\n'+p.stem
        para(caption,'Caption')
        return
    if not p.exists(): para('PENDING figure: '+caption);return
    from PIL import Image as PILImage
    with PILImage.open(p) as im:w,h=im.size
    scale=min(475/w,maxheight/h)
    story.append(Image(str(p),w*scale,h*scale))
    if DOC is not None:
        from docx.shared import Inches
        DOC.add_picture(str(p),width=Inches(w*scale/72))
    para(caption,'Caption')
def md(path):
    lines=(ROOT/path).read_text(encoding="utf-8").splitlines()
    i=0
    while i<len(lines):
        line=lines[i];i+=1
        if not line.strip() or line.startswith("```"): continue
        if line.startswith("|"):
            rows=[]
            while True:
                cells=[re.sub(r"\*\*|`", "", x.strip()) for x in line.strip("|").split("|")]
                if not all(re.fullmatch(r"[-: ]+",c) for c in cells):rows.append(cells)
                if i>=len(lines) or not lines[i].startswith("|"):break
                line=lines[i];i+=1
            if rows and len({len(r) for r in rows})==1:table(rows,[475/len(rows[0])]*len(rows[0]))
            else:
                for row in rows:para(" / ".join(row))
        elif line.startswith("#"): para(line.lstrip("# "),"Heading2")
        else: para(re.sub(r"\*\*|`","",line))
def load(p): return json.loads((ROOT/p).read_text(encoding='utf-8'))
def footer(c,d):
    c.setStrokeColor(colors.HexColor('#d8d9e5'));c.line(44,40,551,40);c.setFont('Helvetica',8);c.drawString(44,27,'SkyGraph | AI3001 | Consolidated Iterations 1 and 2');c.drawRightString(551,27,str(d.page))
def main():
    global DOC, PLACEHOLDERS
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--screenshot-placeholders',action='store_true')
    parser.add_argument('--docx',action='store_true')
    args=parser.parse_args()
    PLACEHOLDERS=args.screenshot_placeholders
    if args.docx:
        from docx import Document
        from docx.shared import Inches,Pt,RGBColor
        DOC=Document();sec=DOC.sections[0];sec.page_width=Inches(8.27);sec.page_height=Inches(11.69)
        sec.top_margin=sec.bottom_margin=Inches(.65);sec.left_margin=sec.right_margin=Inches(.75)
        for name in ['Normal','Title','Heading 1','Heading 2','Heading 3','Caption']:
            st=DOC.styles[name];st.font.name='Arial';st.font.color.rgb=RGBColor(0,0,0)
            for border in list(st.element.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}pBdr')):
                border.getparent().remove(border)
        DOC.styles['Normal'].font.size=Pt(10);DOC.styles['Normal'].paragraph_format.space_after=Pt(6)
        from docx.oxml import OxmlElement
        from docx.oxml.ns import qn
        word_footer=sec.footer.paragraphs[0]
        word_footer.text='SkyGraph | AI3001 | Consolidated Iterations 1 and 2 | Page '
        field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');word_footer._p.append(field)
    meta=load('Report/submission_metadata.json')
    try:
        commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True,stderr=subprocess.DEVNULL).strip()
        changes=subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).splitlines()
        dirty=any(not line[3:].startswith(('DELIVERABLES/','Report/SkyGraph_Consolidated_Report_REVIEW.pdf')) for line in changes)
    except (OSError, subprocess.CalledProcessError):
        revision=ROOT/'SOURCE_REVISION.txt'
        commit=revision.read_text(encoding='utf-8').strip() if revision.exists() else ''
        dirty=False
    para('SKYGRAPH','Title');para('Knowledge-grounded flight dispatch','Title');para('AI3001 Knowledge Representation and Reasoning','Heading2');para('Consolidated project report: Iteration 1 + Iteration 2')
    para('Huzaifa Mudassar 24i-0050 | Abdul Samad 24i-0095 | Shaheed Khan 24i-0037')
    para('Submission deadline: 29 November 2026, 11:55 PM Pakistan time')
    para('REVIEW COPY: live model measurements, team attestation, instructor invitation and screenshot insertion must be completed where marked PENDING.')
    link('Complete project repository',meta['repository'])
    if commit: link('Recorded source revision',meta['repository']+'/tree/'+commit)
    para('Source commit: '+(commit or 'PENDING: build from a Git checkout or a package containing SOURCE_REVISION.txt'))
    if dirty:para('Build warning: working tree contains changes beyond this commit. Commit source changes and regenerate before submission.')
    para('Instructor account: '+meta['instructor_github']+'; invitation '+('recorded as sent (team attestation)' if meta['instructor_invitation_sent'] else 'PENDING owner action'))
    if meta['demo_video_url']:link('External 3-5 minute demo',meta['demo_video_url'])
    else:para('Video is optional under the 29 November live-demo update. Screenshots and recordings do not replace the live laptop demonstration.')
    story.append(PageBreak())
    if DOC is not None: DOC.add_page_break()
    head('1. Problem, objectives and application architecture')
    para('SkyGraph studies how a dispatcher can select a shortest path after excluding segments that violate runway, aircraft range, operational status, active airspace and weather constraints. The dataset is a curated academic snapshot with fictional hazards. Recommendations are explanations of this snapshot, not operational aviation clearance.')
    para('The retained Iteration 1 foundation supplies CSV data, an OWL ontology, RDF instance graph, symbolic materialisation and competency queries. Iteration 2 adds TransE link prediction with rule filtering and a retrieval-grounded LLM application, with a local visual dashboard.')
    code('CSV validation -> RDF ETL -> OWL schema + instance graph -> symbolic rules R0-R6\n    -> actual SPARQL retrieval -> evidence IDs -> selected LLM -> row/citation validation\n    -> dashboard / CLI -> raw responses + proof traces + experiment artifacts\nConnectivity train split -> TransE -> novel hypotheses -> symbolic constraints (no graph insertion)')
    para('RDFLib executes formal queries; the Python rule engine records recursive derivations. An independent CSV verifier and OWL-RL/SPARQL Update path cross-check results. GraphDB is an independently queried demonstration store. The dashboard uses loopback HTTP, fixed catalog queries, local assets and server-side credentials. Unseen questions retrieve bounded entity neighbourhoods using actual SPARQL; they receive labelled generated interpretation with abstention when evidence is insufficient.')
    head('2. Competency questions and ontology mapping')
    from generate_reports import CQS
    for cq,q,typ,elements,query,rule in CQS:
        para(cq+' - '+q,'Heading3');para('Type: '+typ+'. Mapping: '+elements+'. Query: '+query+'. Inference: '+rule+'.')
    head('3. Dataset, ontology, URI design and cleaning')
    para('The schema uses https://krr.example.org/fd/ontology# and instances use https://krr.example.org/fd/data/. Stable IDs include airport-OPIS, aircraft-A320-200 and segment-OPKC-OMDB. Turtle preserves typed numeric/boolean facts. Airport, Runway, AircraftType, RouteSegment, Country, AirspaceZone, RestrictedZone, WeatherHazard, DispatchScenario and PositionDistance provide the main vocabulary. networkReachable is symmetric and transitive; connectedTo is symmetric. Numeric suitability and closed-world dispatch constraints are application rules rather than unrestricted OWL deductions.')
    para('CSV validation checks identifiers, foreign keys, numeric ranges, geometry and duplicate data before graph construction. Runway lengths are normalised in metres; route distance and range in kilometres. URI joins replace ambiguous display names. Straight lon/lat polygon intersections and curated aircraft thresholds simplify aviation constraints. Original values are retained and source differences disclosed separately.')
    md('Results/graph_statistics.md');image('Visualization/kg_network_overview.png','Figure 1. Generated overview of the current knowledge graph.')
    head('4. Symbolic inference and explainability')
    md('Results/inference_examples.md')
    para('Three recursive provenance records for CQ4, CQ5 and CQ10 distinguish explicit RDF leaves from rule-derived nodes. Query results and rule premises are model-independent. Natural-language model explanations for these questions are included in Section 7 only when actual model responses exist. R4 uses closed-world absence checks; missing blockedBy and exceedsRangeOf facts are application assumptions, not open-world OWL proofs.')
    head('5. Modern KG reasoning and implementation results')
    md('Report/ITERATION_2_IMPLEMENTATION.md')
    para('Research influence: TransE [1] motivates translation-based scoring and corrupted negative triples. This implementation adds typed negatives, validation-only configuration selection and symbolic rejection. Retrieval-augmented generation [3] motivates supplying external evidence; SkyGraph uses structured graph rows rather than the paper\'s trained dense document retriever. SPARQL 1.1 [2] supplies joins, aggregation, property paths and negation for the executed question catalog. These are design influences, not claims to reproduce the papers\' benchmarks.')
    head('6. Actual application and external-tool evidence')
    para('The instructor update of 29 November requires live execution, an instructor-selected question, insufficient-evidence handling and the ability to modify a query at runtime. Screenshots below document the report; they do not replace that demonstration. Video is optional contingency evidence.')
    para('Source trace: Dataset/airports.csv row OPIS/ISB (latitude 33.5607, longitude 72.8516) is mapped by src/build_kg.py to fdr:airport-OPIS in the 2,105-triple original ABox. Run src/live_demo.py trace --airport OPIS to print the current row, its runway rows and the actually stored subject triples. The separate schema has 259 triples; inferred facts are not part of this original ABox count.')
    image(Path('Evidence/14_source_to_graph.png'),'Source CSV row, URI mapping and original graph count of at least 500 triples.')
    image(Path('Evidence/15_three_inferred_facts.png'),'Three actual recursive rule derivations, distinguishing stored premises from inferred conclusions.')
    image(Path('Evidence/16_unseen_question.png'),'Unseen-question rehearsal with actual evidence and labelled answer; the instructor selects a fresh question during the live demo.')
    image(Path('Evidence/17_insufficient_evidence.png'),'Unanswerable question, evidence limitations and explicit insufficient-evidence handling.')
    image(Path('Evidence/18_runtime_query_change.png'),'Actual runtime query modification and changed results.')
    image(Path('Evidence/19_github_revision.png'),'Shared GitHub repository, setup instructions and the submitted source commit hash.')
    para('GraphDB 11.5.1: new flightdispatch repository, OWL2-RL Optimized, imported 259 schema and 2,105 instance statements; custom Update reported 1,052 statements added. All 16 endpoint query result multisets match the current reference, including q09 with 12 rows. See Results/graphdb/verification.json and per-query CSVs. Existing unrelated repositories were not modified.')
    para('Protégé 5.6.9 opened the 2,364-triple combined schema/instance artifact. HermiT 1.4.3.456 classification completed; the application log reports 351 ms. Captures show the hierarchy, symmetric/transitive networkReachable property and active reasoner. This is observed tool evidence, separate from Python and OWL-RL verification.')
    for name,caption in [('01_dashboard_operations','Operations: actual KHI-UET-DXB feasible routing and blocked direct-leg explanation.'),('02_dashboard_knowledge','Knowledge explorer: executed CQ7 and retrieved results.'),('03_dashboard_hybrid','Hybrid reasoning: saved-model proposals with range and airspace rejection causes.'),('04_dashboard_evaluation','Evaluation studio: measured embeddings and explicitly pending model results.'),('05_graphdb_repository','GraphDB repository configuration with OWL2-RL Optimized.'),('06_graphdb_import','GraphDB successful schema and instance import.'),('07_graphdb_query_q09','GraphDB actual CQ7 query with 12 result rows.'),('09_graphdb_visual_graph','GraphDB actual Islamabad neighbourhood; display limited to 100 links.'),('08_graphdb_inference','Actual GraphDB derived blockedBy cause for the Karachi-Dubai segment.'),('10_protege_hierarchy','Protégé ontology class hierarchy.'),('11_protege_properties','Protégé symmetric/transitive networkReachable property.'),('12_protege_reasoner','Protégé active HermiT reasoner.')]:
        paths=list((ROOT/'Evidence').glob(name+'.*'))
        if paths:image(paths[0].relative_to(ROOT),'Figure. '+caption)
    head('7. Ten-question LLM-only versus KG-grounded experiment')
    image(Path('Evidence/13_anthropic_comparison.jpg'),'Actual ten-question paired model comparison; prepared answers are not model measurements.')
    runs=[load(str(p.relative_to(ROOT))) for p in sorted((ROOT/'Results/llm_comparison').glob('run-*/comparison.json'),reverse=True)]
    from data_access import fingerprint
    run=next((r for r in runs if r.get('requested_live') and r.get('dataset_sha256')==fingerprint()),load('Results/llm_comparison/prepared/comparison.json'))
    para('Both settings use the same configured language model, system prompt, JSON schema, temperature zero and token budget. A receives the question and columns; B additionally receives complete executed SPARQL rows and E0-En evidence IDs. Exact correctness compares complete normalised row multisets. Unsupported rows are counted separately; free prose requires human semantic review. API failures are excluded from accuracy denominators. Abstention is reasonable for the fictional unavailable snapshot.')
    para('Selected experiment provider: '+str(run.get('provider') or 'legacy/unrecorded')+'. Provider/model identity is retained across A/B settings; quota failures can be resumed without rerunning saved successful calls.')
    para('Actual complete model experiment: '+str(run.get('experiment_complete',False))+'. Model: '+str(run.get('model') or 'PENDING configuration'))
    table([['CQ/question','Expected answer','LLM only A','KG-grounded B','Correct? A/B','Evidence available? A/B']]+[[r['cq']+' '+r['question'],json.dumps(r['gold_rows'],ensure_ascii=True)[:130]+' (full below)',r['llm_only']['call']['status'],r['llm_plus_kg']['call']['status'],str(r['llm_only'].get('score',{}).get('correct'))+'/'+str(r['llm_plus_kg'].get('score',{}).get('correct')) if r['llm_only'].get('score') and r['llm_plus_kg'].get('score') else 'PENDING','No / Yes'] for r in run['rows']],[110,100,65,65,65,70])
    for r in run['rows']:
        para(r['cq']+' - '+r['question'],'Heading2');para('Expected columns: '+', '.join(r['columns']));code(json.dumps(r['gold_rows'],ensure_ascii=True))
        for setting,label in [('llm_only','A: LLM only'),('llm_plus_kg','B: KG grounded')]:
            v=r[setting];para(label+' | '+v['call']['status'],'Heading3');para(v['call'].get('text') or 'PENDING real model response; prepared KG answers are not measured model output.')
            if v.get('score'):para('Measured structured result: '+json.dumps(v['score'],ensure_ascii=True))
    para('Measured summaries: '+json.dumps(run.get('summary',{}),ensure_ascii=True))
    if run.get('experiment_complete'):
        helped=[r['cq'] for r in run['rows'] if not r['llm_only']['score']['correct'] and r['llm_plus_kg']['score']['correct']]
        unhelped=[r['cq'] for r in run['rows'] if r['llm_only']['score']['correct']==r['llm_plus_kg']['score']['correct']]
        para('Grounding changed incorrect to correct: '+str(helped)+'. Same correctness in both settings: '+str(unhelped)+'. Review unsupported rows and generated prose above before making a hallucination claim.')
    else:para('Discussion PENDING actual responses. No measured improvement or hallucination rate is asserted. The three generated explanations required for CQ4, CQ5 and CQ10 will be exported from their actual B responses; until then only symbolic proof examples are complete.')
    head('8. Limitations, contributions and submission record')
    para('TransE does not beat the strongest popularity baseline on this small graph. Three seeds describe split variation, not statistical confidence. Novel links have no external availability label and never become segments. Entity neighbourhood retrieval can be truncated and is not a general natural-language query planner. Generated prose is not semantically certified by row/citation checks. No payload, wind, reserves, NOTAM, ETOPS, altitude/time trajectory or dispatch certification is modelled.')
    table([['Member','GitHub username','Confirmed tasks / representative commits']]+[[n,u or 'PENDING','See team statement below; personal confirmation required'] for n,u in meta['team'].items()],[130,120,225]);md('Report/TEAM_CONTRIBUTIONS.md')
    para('The submitted source revision is linked on the cover. Source checkpoints are genuine implementation commits; partner authorship is not fabricated. Each member must add representative actual commit links to the team statement before final submission. AI coding assistance is acknowledged above.')
    head('9. References and reproducibility')
    para('Conceptual design: TBox classes include Airport, Runway, AircraftType, RouteSegment, Country, AirspaceZone, WeatherHazard and DispatchScenario. Specialisations include InternationalAirport, WidebodyAircraft and RestrictedZone/ProhibitedZone. ABox examples are airport-OPIS, aircraft-A380-800 and segment-OPKC-OMDB. An airport hasRunway Runway and locatedIn Country; a segment connectsFrom/connectsTo Airport and may crossesZone AirspaceZone. Datatype facts include runwayLengthM, minRunwayM, rangeKm and isOperational. Symmetry, transitivity, inverse properties and disjointness belong to the TBox; the named entities and values belong to the ABox. See DEMO_DESK_REFERENCE.md for the full live-demo reference.')
    for label,url in [('[1] Bordes et al. (2013). Translating Embeddings for Modeling Multi-relational Data. NeurIPS.','https://proceedings.neurips.cc/paper/2013/file/1cecc7a77928ca8133fa24680a88d2f9-Paper.pdf'),('[2] Harris and Seaborne (eds.) (2013). SPARQL 1.1 Query Language. W3C Recommendation.','https://www.w3.org/TR/sparql11-query/'),('[3] Lewis et al. (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks.','https://doi.org/10.48550/arXiv.2005.11401'),('[4] OurAirports public data, pinned source audit.','https://ourairports.com/data/'),('[5] OpenAP aircraft performance model, pinned source audit.','https://github.com/TUDelft-CNS-ATM/openap'),('[6] Natural Earth public-domain basemap.','https://www.naturalearthdata.com/about/terms-of-use/')]:link(label,url)
    para('Sources [4]-[5] informed the consistency audit rather than silently replacing the academic dataset; source revisions, retrieval timestamps, tolerances and SHA-256 values are recorded in Results/source_audit.json. Source [6] provides only the offline map background. Reproduce with Python 3.13, requirements.txt, src/run_everything.py --visuals, src/graphdb_verify.py and the commands in COMPLETION_GUIDE.md. Credentials are environment variables and are excluded from packaging.')
    head('Appendix A. Executed SPARQL query examples and outputs')
    para('All 16 complete query files and outputs are on GitHub. The following eight representative queries cover filtering, aggregation, multi-hop paths, inference and explanation. Results shown are complete saved endpoint CSVs, not invented examples [2].')
    for qid in ['q01','q02','q05','q06','q07','q09','q10','q14']:
        p=next((ROOT/'SPARQL_Queries').glob(qid+'_*.rq'));para(p.name,'Heading2');code(p.read_text(encoding='utf-8'))
        cp=next((ROOT/'Results/graphdb').glob(qid+'*.csv'))
        with cp.open(encoding='utf-8',newline='') as f:rows=list(csv.reader(f))
        table(rows)
    suffix='_SCREENSHOT_TEMPLATE' if PLACEHOLDERS else ''
    pdf=OUT/('SkyGraph_Consolidated_Report'+suffix+'.pdf')
    if DOC is not None:
        docx=OUT/('SkyGraph_Consolidated_Report'+suffix+'.docx')
        DOC.save(str(docx));print(docx)
    SimpleDocTemplate(str(pdf),pagesize=(595,842),rightMargin=55,leftMargin=55,topMargin=45,bottomMargin=55,title='SkyGraph consolidated project report',author='SkyGraph project team').build(story,onFirstPage=footer,onLaterPages=footer)
    print(pdf)
if __name__=='__main__':main()
