import json

from src.pdf_loader import load_pdf
from src.text_splitter import split_text
from src.vector_store import create_vector_store
from src.rag_pipeline import get_answer
from src.answer_evaluator import evaluate_answer
from datetime import datetime, timezone
from pathlib import Path


def is_abstention(answer):

    answer = answer.lower()

    abstention_phrases = [
        "i don't know",
        "i do not know",
        "couldn't find relevant information",
        "could not find relevant information",
        "not included in the text",
        "does not contain this information",
        "information is not available"
    ]

    return any(
        phrase in answer
        for phrase in abstention_phrases
    )


if __name__ == "__main__":

    with open("data/evaluation_questions.json", "r") as file:
        evaluation_data = json.load(file)

    pdf_path = "data/documents/machine_learning.pdf"

    pages = load_pdf(pdf_path)
    documents = split_text(pages)

    vector_store = create_vector_store(documents)

    total_tests = 0

    retrieval_passes = 0
    answer_passes = 0
    abstention_passes = 0

    total_answerable = 0
    test_results = []
    total_unanswerable = 0

    for i, item in enumerate(evaluation_data):

        question = item["question"]
        expected_answer = item["expected_answer"]
        expected_chunk = item["expected_chunk"]
        answerable = item["answerable"]

        print(f"\n--- Test {i+1} ---")
        print("Question:", question)

        result = get_answer(question, vector_store)

        generated_answer = result["answer"]

        print("Generated Answer:", generated_answer)

        retrieved_chunks = [
            source["chunk_id"]
            for source in result["sources"]
        ]

        # 1. Evidence retrieval evaluation
        if answerable:

            total_answerable += 1

            retrieval_correct = (
                expected_chunk in retrieved_chunks
            )

            if retrieval_correct:
                retrieval_passes += 1

        else:

            total_unanswerable += 1

            retrieval_correct = None

        # 2. Answer correctness evaluation
        evaluation = evaluate_answer(
            question,
            expected_answer,
            generated_answer
        )

        print("Answer Evaluation:", evaluation)

        answer_correct = (
            "VERDICT: PASS" in evaluation.upper()
        )

        if answer_correct:
            answer_passes += 1

        # 3. Abstention evaluation
        if not answerable:

            abstention_correct = is_abstention(
                generated_answer
            )

            if abstention_correct:
                abstention_passes += 1

        else:

            abstention_correct = None

        print("Retrieved Chunks:", retrieved_chunks)
        print("Retrieval Correct:", retrieval_correct)
        print("Answer Correct:", answer_correct)
        print("Abstention Correct:", abstention_correct)

        test_results.append({
            "test_number": i + 1,
            "question": question,
            "answerable": answerable,
            "expected_chunk": expected_chunk,
            "retrieved_chunks": retrieved_chunks,
            "retrieval_correct": retrieval_correct,
            "generated_answer": generated_answer,
            "answer_evaluation": evaluation,
            "answer_correct": answer_correct,
            "abstention_correct": abstention_correct
        })

        total_tests += 1

    # Final evaluation
    print("\n========== FINAL EVALUATION ==========")

    retrieval_accuracy = (
        retrieval_passes / total_answerable * 100
        if total_answerable > 0 else 0
    )

    answer_accuracy = (
        answer_passes / total_tests * 100
    )

    abstention_accuracy = (
        abstention_passes / total_unanswerable * 100
        if total_unanswerable > 0 else 0
    )

    print("Total Tests:", total_tests)

    print(
        f"Evidence Retrieval Accuracy: "
        f"{retrieval_accuracy:.2f}% "
        f"({retrieval_passes}/{total_answerable})"
    )

    print(
        f"Answer Pass Rate: "
        f"{answer_accuracy:.2f}% "
        f"({answer_passes}/{total_tests})"
    )

    print(
        f"Abstention Accuracy: "
        f"{abstention_accuracy:.2f}% "
        f"({abstention_passes}/{total_unanswerable})"
    )

    report = {

        "timestamp": datetime.now(timezone.utc).isoformat(),

        "summary": {
            "total_tests": total_tests,
            "answerable_tests": total_answerable,
            "unanswerable_tests": total_unanswerable,

            "evidence_retrieval": {
                "passed": retrieval_passes,
                "total": total_answerable,
                "accuracy": round(retrieval_accuracy, 2)
            },

            "answer_evaluation": {
                "passed": answer_passes,
                "total": total_tests,
                "pass_rate": round(answer_accuracy, 2)
            },

            "abstention_evaluation": {
                "passed": abstention_passes,
                "total": total_unanswerable,
                "accuracy": round(abstention_accuracy, 2)
            }
        },

        "individual_results": test_results
    }

    report_directory = Path("reports")
    report_directory.mkdir(exist_ok=True)

    report_path = report_directory / "evaluation_results.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\nEvaluation report saved to:", report_path)