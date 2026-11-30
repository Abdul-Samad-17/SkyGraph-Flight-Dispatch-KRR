import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from live_demo import trace,query_file
from data_access import ROOT
class LiveDemoTests(unittest.TestCase):
    def test_trace_is_actual_source_and_stored_instance_graph(self):
        r=trace();self.assertGreaterEqual(r['instance_triples'],500)
        self.assertEqual(r['source_row']['icao'],'OPIS')
        self.assertTrue(any('72.8516' in t for t in r['stored_triples']))
        self.assertTrue(r['related_runways'])
    def test_runtime_threshold_changes_actual_results(self):
        text=(ROOT/'SPARQL_Queries/runtime_practice.rq.example').read_text(encoding='utf-8-sig')
        with TemporaryDirectory() as d:
            p=Path(d)/'query.rq';p.write_text(text,encoding='utf-8')
            before=query_file(p)['total_rows']
            p.write_text(text.replace('> 3500','> 4000'),encoding='utf-8')
            after=query_file(p)['total_rows']
        self.assertLess(after,before)
    def test_remote_service_is_rejected(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'query.rq';p.write_text('SELECT * WHERE { SERVICE <https://example.org> { ?s ?p ?o } }')
            with self.assertRaisesRegex(ValueError,'Remote'):query_file(p)
