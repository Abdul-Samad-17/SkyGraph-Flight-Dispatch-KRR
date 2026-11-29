"""Live-demo commands that read the actual project data and graph; no canned outputs."""
import argparse
import json
import re
import subprocess
from pathlib import Path
from rdflib import Graph, URIRef
from data_access import ROOT, rows, fingerprint
from grounded_qa import KnowledgeQA
from sparql_verify import execute
from pyparsing import ParseBaseException


def trace(icao='OPIS'):
    airport = next((r for r in rows('airports.csv') if r['icao'] == icao), None)
    if airport is None: raise ValueError('Unknown ICAO code')
    graph = Graph().parse(ROOT/'RDF_Knowledge_Graph/flight_dispatch_kg.ttl',format='turtle')
    subject = URIRef('https://krr.example.org/fd/data/airport-'+icao)
    triples = sorted(' '.join(term.n3() for term in triple)+' .' for triple in graph.triples((subject,None,None)))
    return dict(source_file='Dataset/airports.csv', source_row=airport,
                related_runways=[r for r in rows('runways.csv') if r['airport_icao']==icao],
                etl='src/build_kg.py', instance_file='RDF_Knowledge_Graph/flight_dispatch_kg.ttl',
                instance_triples=len(graph), meets_500_triples=len(graph)>=500, uri=str(subject), stored_triples=triples)


def query_file(path, limit=30):
    text=Path(path).read_text(encoding='utf-8')
    # Local SELECT/ASK only; never allow remote dataset loading or federation.
    from rdflib.plugins.sparql.parser import parseQuery
    parsed=parseQuery(text)
    if parsed[1].name not in ('SelectQuery','AskQuery'):raise ValueError('Use SELECT or ASK')
    if re.search(r'\b(SERVICE|FROM)\b',re.sub(r'(?m)^\s*#.*$','',text),re.I):
        raise ValueError('Remote SERVICE and FROM datasets are disabled in the local demo runner')
    qa=KnowledgeQA(); columns, data=execute(qa.graph,text)
    return dict(query_file=str(path),sparql=text,columns=columns,total_rows=len(data),displayed_rows=data[:limit],truncated=len(data)>limit)


def preflight():
    import llm
    from embeddings import load_model
    from urllib.request import urlopen,Request
    graph=trace()
    qa=KnowledgeQA()
    proofs=qa.provenance_examples()
    model_error=None
    try: load_model(ROOT/'Results/models/transe.npz')
    except (OSError,ValueError) as error:model_error=str(error)
    endpoint='http://127.0.0.1:7200/repositories/flightdispatch'
    try:
        request=Request(endpoint+'?query=ASK%20%7B%3Fs%20%3Fp%20%3Fo%7D',headers={'Accept':'application/sparql-results+json'})
        with urlopen(request,timeout=4) as response: graphdb=json.load(response).get('boolean') is True
    except Exception:graphdb=False
    live=[]
    for p in sorted((ROOT/'Results/llm_comparison').glob('run-*/comparison.json'),reverse=True):
        r=json.loads(p.read_text(encoding='utf-8'))
        if r.get('experiment_complete') and r.get('dataset_sha256')==fingerprint():live.append(str(p.relative_to(ROOT)))
    return dict(instance_triples=graph['instance_triples'], at_least_500=graph['meets_500_triples'],
                query_files=len(list((ROOT/'SPARQL_Queries').glob('*.rq'))),
                proof_examples=len(proofs), proofs_are_inferred=all(p['proof']['kind']=='inferred' for p in proofs),
                model_current=model_error is None,model_error=model_error,graphdb_reachable=graphdb,
                llm_configured=llm.available(), llm_configuration=llm.configuration(), complete_live_comparison=live[0] if live else None,
                note='Configuration presence is not a successful API test. Live laptop readiness also requires Protégé, internet/model access, actual comparison results and personal rehearsal.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    tr=sub.add_parser('trace');tr.add_argument('--airport',default='OPIS')
    proof_parser=sub.add_parser('proofs');proof_parser.add_argument('--compact',action='store_true')
    sub.add_parser('preflight')
    q=sub.add_parser('query');group=q.add_mutually_exclusive_group(required=True);group.add_argument('--id');group.add_argument('--file',type=Path)
    q.add_argument('--limit',type=int,default=30)
    args=parser.parse_args()
    try:
        if args.command=='trace':result=trace(args.airport.upper())
        elif args.command=='proofs':
            result=KnowledgeQA().provenance_examples()
            if args.compact:
                def leaves(node):
                    if node['kind']=='explicit':return [node['triple']]
                    return [leaf for p in node.get('premises',[]) for leaf in leaves(p)]
                result=[dict(cq=p['cq'],rule=p['proof']['rule'],inferred_conclusion=p['proof']['triple'],
                             explicit_premise_examples=leaves(p['proof'])[:3],
                             all_premises_command='python src/live_demo.py proofs') for p in result]
        elif args.command=='preflight':result=preflight()
        else:
            if not 1<=args.limit<=1000:raise ValueError('Display limit must be 1..1000')
            path=args.file
            if args.id:
                if not re.fullmatch(r'q\d{2}',args.id):raise ValueError('Use query IDs q01..q16')
                paths=list((ROOT/'SPARQL_Queries').glob(args.id+'_*.rq'))
                if not paths:raise ValueError('Query ID not found')
                path=paths[0]
            result=query_file(path,args.limit)
        print(json.dumps(result,indent=2,ensure_ascii=True))
    except (ValueError,OSError,ParseBaseException) as error:parser.error(str(error))
if __name__=='__main__':main()
