"""Prepare a clean delivery folder; preserve an edited report unless explicitly refreshed.

Requires requirements-report.txt. The Word/PDF screenshot template must already
be generated with build_final_report.py --screenshot-placeholders --docx.
"""
import argparse
import shutil
from datetime import datetime
from pathlib import Path
from reportlab.platypus import SimpleDocTemplate
from data_access import ROOT
import build_final_report as report
from package_submission import package


def reference_pdf(destination):
    report.story.clear()
    report.styles['CodeSmall'].fontSize=8.5
    report.styles['CodeSmall'].leading=10
    report.styles['Heading1'].keepWithNext=True
    report.styles['Heading2'].keepWithNext=True
    in_code=False
    block=[]
    for line in (ROOT/'DEMO_DESK_REFERENCE.md').read_text(encoding='utf-8-sig').splitlines():
        if line.startswith('```'):
            if in_code:report.code('\n'.join(block));block=[]
            in_code=not in_code
        elif in_code:block.append(line)
        elif line.startswith('#'):report.para(line.lstrip('# '),'Heading1' if line.startswith('# ') else 'Heading2')
        elif line.strip():report.para(line.replace('`',''))
    SimpleDocTemplate(str(destination),pagesize=(595,842),leftMargin=55,rightMargin=55,
                      topMargin=45,bottomMargin=55,title='SkyGraph TBox and ABox demo reference').build(
                          report.story,onFirstPage=report.footer,onLaterPages=report.footer)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--refresh-template',action='store_true',help='Back up and replace the editable template and preview')
    args=parser.parse_args()
    target=ROOT/'DELIVERABLES';target.mkdir(exist_ok=True)
    for source,name in [('SkyGraph_Consolidated_Report_SCREENSHOT_TEMPLATE.docx','01_REPORT_EDITABLE.docx'),
                        ('SkyGraph_Consolidated_Report_SCREENSHOT_TEMPLATE.pdf','02_REPORT_PREVIEW_WITH_BLANK_SPACES.pdf')]:
        origin=ROOT/'outputs'/source
        if not origin.exists():parser.error('Generate the screenshot template first: '+source)
        destination=target/name
        if destination.exists() and not args.refresh_template:
            print('Preserved existing report:',name)
            continue
        if destination.exists():
            backup=ROOT/'outputs/delivery_backups'/datetime.now().strftime('%Y%m%dT%H%M%S%f')
            backup.mkdir(parents=True);shutil.copy2(destination,backup/name)
        shutil.copy2(origin,destination)
    shutil.copy2(ROOT/'LIVE_DEMO_AND_SCREENSHOTS.md',target/'03_RUN_CAPTURE_AND_SUBMIT.md')
    reference_pdf(target/'04_TBOX_ABOX_DEMO_REFERENCE.pdf')
    shutil.copy2(ROOT/'FREE_LLM_SETUP.md',target/'06_FREE_LLM_SETUP.md')
    screenshots=target/'SCREENSHOTS_READY';screenshots.mkdir(exist_ok=True)
    for path in (ROOT/'Evidence').iterdir():
        if path.suffix.lower() in ('.png','.jpg','.jpeg'):
            destination=screenshots/path.name
            if not destination.exists():shutil.copy2(path,destination)
    overview=ROOT/'Visualization/kg_network_overview.png'
    if overview.exists() and not (screenshots/overview.name).exists():shutil.copy2(overview,screenshots/overview.name)
    (screenshots/'CAPTURE_THE_REST.txt').write_text(
        'Existing files are prior actual captures, not proof of the current live run.\n'
        'See 03_RUN_CAPTURE_AND_SUBMIT.md for all 20 Word slots and exact filenames.\n'
        'New captures: 13 actual model comparison; 14 source trace; 15 three proofs; '
        '16 unseen question; 17 insufficient evidence; 18 changed query; 19 GitHub revision.\n',encoding='utf-8')
    (target/'READ_ME_FIRST.txt').write_text(
        'SKYGRAPH DELIVERABLES - 29 NOVEMBER LIVE-DEMO UPDATE\n\n'
        '01: Editable report with twenty deliberate screenshot spaces. Insert real captures.\n'
        '02: Layout preview with blank spaces; DO NOT SUBMIT THIS PREVIEW.\n'
        '03: Exact commands, screenshot mapping, manual setup and PDF submission steps.\n'
        '04: Conceptual TBox/ABox reference to keep during the live demo.\n'
        '05: Complete source/results backup ZIP; not a Classroom attachment.\n'
        '06: Free Gemini/Groq setup, quota pacing and comparison resuming.\n'
        'SCREENSHOTS_READY: twelve earlier captures and generated KG overview.\n\n'
        'The real twenty-call model experiment, genuine team confirmation and instructor invitation remain personal actions. '
        'Video is optional. Run the project LIVE. Export your completed Word document as FINAL_REPORT.pdf in this folder. '
        'ONLY that completed PDF is submitted to Classroom. Never mark pending results as measured.\n\n'
        'Template refresh preserves edited reports by default. --refresh-template creates backups under outputs/delivery_backups.\n',encoding='utf-8')
    archive=package(ROOT/'outputs/SkyGraph_Iteration2.zip')
    shutil.copy2(archive['archive'],target/'05_SOURCE_CODE_BACKUP.zip')
    print('Delivery folder:',target)


if __name__=='__main__':main()
