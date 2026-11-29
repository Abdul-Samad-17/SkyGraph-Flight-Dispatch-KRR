"""Single CLI entry point for the dispatcher, formal CQs and hybrid link proposals."""
import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    dispatch = sub.add_parser("dispatch", help="Natural-language routing and diversion assistant")
    dispatch.add_argument("question", nargs="+")
    dispatch.add_argument("--live", action="store_true", help="Use configured Gemini, Groq or Anthropic model")
    question = sub.add_parser("question", help="Formal CQ with executed SPARQL and complete evidence")
    question.add_argument("cq", help="CQ1, CQ2, CQ3, CQ4, CQ5, CQ6, CQ7, CQ10, CQ11 or CQ13")
    question.add_argument("--live", action="store_true")
    links = sub.add_parser("links", help="Novel-link hypotheses filtered by current symbolic constraints")
    links.add_argument("airport")
    links.add_argument("--aircraft", required=True)
    sub.add_parser("catalog", help="List formal questions")
    args = parser.parse_args()
    try:
        if args.command == "dispatch":
            from copilot import Copilot, render
            print(render(Copilot().answer(" ".join(args.question), use_llm=args.live)))
        elif args.command == "question":
            from grounded_qa import main as qa_main
            import sys
            sys.argv = [sys.argv[0], args.cq] + (["--live"] if args.live else [])
            qa_main()
        elif args.command == "links":
            from embeddings import load_model, suggest_links, RES
            from routing import DispatchKG
            model, meta = load_model(RES / "models/transe.npz")
            kg = DispatchKG()
            result = suggest_links(kg, model, {e: i for i, e in enumerate(meta["entities"])}, meta["airports"],
                                   meta["train"], args.airport, args.aircraft)
            if "error" in result:
                parser.error(result["error"])
            print(json.dumps(result, indent=2))
        else:
            from grounded_qa import BENCHMARK, QUESTIONS
            for cq, _ in BENCHMARK:
                print(cq + ": " + QUESTIONS[cq])
    except (FileNotFoundError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
