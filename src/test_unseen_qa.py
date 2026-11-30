import unittest
from unittest.mock import patch
from grounded_qa import KnowledgeQA

class UnseenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.qa=KnowledgeQA()
    def test_aircraft_neighbourhood_does_not_return_entire_graph(self):
        r=self.qa.answer("What facts describe the A320?",False)
        self.assertTrue(r["accepted_rows"])
        self.assertFalse(r["truncated"])
        for row in r["accepted_rows"]:
            self.assertTrue("aircraft-A320-200" in row[0] or "aircraft-A320-200" in row[2])
    def test_unresolved_entity_abstains_without_model(self):
        with patch("llm.ask_result") as call:
            r=self.qa.answer("What is the fuel price at an unknown airport?",True)
        call.assert_not_called()
        self.assertIn("abstention",r["answer_source"])
    def test_generated_interpretation_is_labelled(self):
        with patch("llm.ask_result",return_value={"status":"success","text":"Insufficient evidence [E1]"}):
            r=self.qa.answer("What live fuel price applies to the A320?",True)
        self.assertIn("unverified",r["answer_source"])
        self.assertIn("VALUES",r["sparql"])
