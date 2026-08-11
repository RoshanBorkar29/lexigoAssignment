import json
import sys
from pathlib import Path

from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.main import app
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
TEST_FILE=Path("eval/sample_test.json")
RESULT_FILE=Path("eval/evaluation_results.json")

client=TestClient(app)

def normalize(text):
      return (
        text.lower()
        .replace(",", "")
        .replace(".", "")
        .replace("%", "")
        .replace("₹", "")
        .strip()
    )

def check_expected_facts(answer,expected_facts):
    normalized_answer=normalize(answer)
    matched=[]
    missing=[]

    for fact in expected_facts:
        if normalize(fact) in normalized_answer:
              matched.append(fact)
        else:
         missing.append(fact)

    return matched,missing

def check_sources(citations,expected_sources):
    actual_sources={
        citation["source"]
        for citation in citations
    }
    missing_sources=[
        source
        for source in expected_sources
        if source not in actual_sources
    ]
    return actual_sources,missing_sources

def evaluate_in_corpus(test_case,response):
    data=response.json()
    answer=data.get("answer","")
    citations=data.get("citations",[])
    expected_facts=test_case.get("expected_facts",[])
    expected_sources=test_case.get("expected_sources",[])

    matched_facts,missing_facts=check_expected_facts(answer,expected_facts)
    actual_sources,missing_sources=check_sources(citations,expected_sources)
    facts_pass=len(missing_facts)==0
    sources_pass=len(missing_sources)==0
    passed=(
        response.status_code==200 and facts_pass and sources_pass
    )
    return {
        "pass": passed,
        "matched_facts": matched_facts,
        "missing_facts": missing_facts,
        "actual_sources": list(actual_sources),
        "missing_sources": missing_sources,
        "answer": answer,
        "citations": citations,
        "trace": data.get("trace", {}),
    }

def evaluate_out_of_corpus(test_case,response):
    data=response.json()
    answer=data.get("answer","")
    citations=data.get("citations",[])
    normalized_answer=normalize(answer)
    refusal_phrases = [
    "cannot find",
    "could not find",
    "not found",
    "not provided",
    "don't have",
    "do not have",
    "unable to find",
    "cannot answer",
    "insufficient evidence",
    "not enough information",
    "cannot be determined",
]
    refused=any(
        phrase in normalized_answer
        for phrase in refusal_phrases
    )
    no_citations=len(citations)==0
    passed=(
        response.status_code==200
        and refused and no_citations
    )
    return {
        "pass": passed,
        "answer": answer,
        "citations": citations,
        "trace": data.get("trace", {}),
        "refused": refused,
        "no_citations": no_citations,
    }

def main():
    print("LEGIXO EVALUATION")
    with open(TEST_FILE,"r",encoding="utf-8",)as file:
        test_cases=json.load(file)

    results=[]
    total=len(test_cases)
    passed_count=0

    for index,test_case in enumerate(test_cases,start=1):
        test_id=test_case["id"]
        question=test_case["question"]
        test_type=test_case["type"]
        print("==")
        print(
            f"Test {index}/{total} | ID: {test_id}"
        )
        print(f"Type: {test_type}")
        print(f"Question: {question}")

        response=client.post("/ask",json={"question":question},)
        if test_type == "in_corpus":
            evaluation=evaluate_in_corpus(test_case,response,)

        else:
            evaluation=evaluate_out_of_corpus(test_case,response)

        if evaluation["pass"]:
            passed_count+=1
            status="PASS"
        else:
            status="FAIL"
        print(f"Result:{status}")

        if test_type == "in_corpus":

            print(
                "Matched facts:",
                evaluation["matched_facts"],
            )
            print(
                "Answer:",
                evaluation["answer"]
            )

            print(
                "Missing facts:",
                evaluation["missing_facts"],
            )

            print(
                "Actual sources:",
                evaluation["actual_sources"],
            )

            print(
                "Missing sources:",
                evaluation["missing_sources"],
            )

        else:

            print(
                "Refused:",
                evaluation["refused"],
            )

            print(
                "No citations:",
                evaluation["no_citations"],
            )

        results.append(
            {
                "id": test_id,
                "type": test_type,
                "question": question,
                "expected_facts": test_case.get(
                    "expected_facts",
                    []
                ),
                "expected_source_files": test_case.get(
                    "expected_source_files",
                    []
                ),
                **evaluation,
            }
        )

        accuracy = (
        passed_count / total * 100
        if total
        else 0
    )

    final_report = {
        "total_tests": total,
        "passed": passed_count,
        "failed": total - passed_count,
        "accuracy_percent": round(
            accuracy,
            2
        ),
        "results": results,
    }

    with open(
        RESULT_FILE,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            final_report,
            file,
            indent=2,
            ensure_ascii=False,
        )

    print("\n")
   
    print("FINAL RESULTS")
    
    print(f"Total tests : {total}")
    print(f"Passed      : {passed_count}")
    print(f"Failed      : {total - passed_count}")
    print(f"Accuracy    : {accuracy:.2f}%")



if __name__=="__main__":
    main()