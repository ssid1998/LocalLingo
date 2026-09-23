"""!
@file run_a1_a2_eval.py
@brief Run the qualitative A1/A2 correction evaluation set.

Runs A1/A2 correction cases through current LLM tutor prompt and
writes JSON outputs for manual rubric scoring.
"""

from __future__ import annotations

import json
from pathlib import Path

from backend.app.services.llm_tutor import LlamaCppTutorService


def main() -> None:
    """! @brief Execute the evaluation set and save the raw model outputs."""
    root = Path(__file__).resolve().parents[1]
    dataset_path = root / "eval" / "a1_a2_correction_eval_set.json"
    out_path = root / "eval" / "a1_a2_correction_eval_results.json"

    cases = json.loads(dataset_path.read_text(encoding="utf-8"))
    tutor = LlamaCppTutorService()

    results = []
    for case in cases:
        feedback = tutor.generate_feedback(
            transcript=case["transcript"],
            cefr_level=case["cefr_level"],
            practice_mode="pronunciation_correction",
        )
        results.append(
            {
                "id": case["id"],
                "cefr_level": case["cefr_level"],
                "transcript": case["transcript"],
                "expected_focus": case["expected_focus"],
                "output": feedback.model_dump(),
            }
        )
        print(f"done: {case['id']}")

    out_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"saved: {out_path}")


if __name__ == "__main__":
    main()
