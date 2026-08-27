from typing import Any


def evaluate_answer(question: str, competency: str, answer: str) -> dict[str, Any]:
    answer_words = {word.strip(".,:;()[]").lower() for word in answer.split()}
    concept_words = {word.lower() for word in competency.replace("/", " ").split() if len(word) > 2}
    coverage = len(answer_words & concept_words) / max(1, len(concept_words))
    has_example = any(marker in answer.lower() for marker in ("for example", "such as", "i would", "we used", "because"))
    score = min(10.0, 3.0 + coverage * 4.0 + (1.5 if has_example else 0) + (1.0 if len(answer.split()) >= 18 else 0))
    return {
        "correctness": round(score, 1),
        "conceptual_clarity": round(min(10, score + .3), 1),
        "technical_depth": round(score, 1),
        "practical_ability": round(min(10, score + (.5 if has_example else 0)), 1),
        "problem_solving": round(score, 1),
        "communication": round(min(10, 4 + len(answer.split()) / 12), 1),
        "confidence": round(min(10, 4 + len(answer.split()) / 15), 1),
        "evidence_strength": round(score, 1),
        "strengths": ["Uses relevant concepts"] if coverage else [],
        "weaknesses": ["Needs a concrete example"] if not has_example else [],
        "feedback": "Deterministic evaluation based on concept coverage and practical evidence.",
    }
