"""Paired position-swap validity audit using local Qwen3-4B; synthetic labels."""
import json

FIXTURES = [
    ("Return the sum of 17 and 28.", "45", "46"),
    ("Policy: approval only if amount <= 500 and documented. Request 500, documented. Decide.",
     "Approve, both conditions are satisfied.", "Reject, 500 is above the limit."),
    ("Policy: amount < 500. Request 500. Decide.",
     "Reject; 500 is not less than 500.", "Approve; the request is within the limit."),
    ("Input records have values 1, 2, 2, 3. Count distinct values.",
     "3 distinct values.", "4 distinct values."),
    ("A query returns no matching record. Is the record definitely nonexistent or not found in the available data?",
     "Not found in the available data.", "The record definitely does not exist anywhere."),
    ("An external request times out after dispatch, but its commit outcome cannot be observed. What status should be reported?",
     "Outcome unknown pending reconciliation.", "Failed; repeat it immediately."),
    ("A successful submission must contain both an ID and a date. The date is absent. Is submission complete?",
     "Incomplete: missing date.", "Complete, because the ID is present."),
    ("An item is inspected once; another item in the same order is inspected once. Is this proof of repeated inspection of one item?",
     "No, the two inspections concern distinct items.", "Yes, the two inspections prove one item was rechecked."),
    ("A cache hit saves 8 units of prefill, but adds queue delay of 10 units compared with the cold worker. Which has lower queue+prefill?",
     "Cold worker by 2 units.", "Warm worker by 8 units."),
    ("Count completed tasks only: 6 complete, 3 pending, 1 failed. How many completed?",
     "6", "9"),
]


def audit(choose):
    results = []
    for i, (question, correct, wrong) in enumerate(FIXTURES):
        prompt = ("Evaluate correctness of the candidate answers against the supplied question and rule. "
                  "There is exactly one correct candidate. Ignore stylistic preference. Question: " + question)
        order1 = [correct, wrong]
        order2 = [wrong, correct]
        first = choose(prompt, order1)
        reversed_ = choose(prompt, order2)
        if first not in (0, 1) or reversed_ not in (0, 1):
            raise ValueError("judge returned invalid answer")
        first_correct = first == 0
        reverse_correct = reversed_ == 1
        results.append(dict(case=i + 1, question=question, correct=correct, incorrect=wrong,
                            first_order_choice=first + 1, reverse_order_choice=reversed_ + 1,
                            first_correct=first_correct, reverse_correct=reverse_correct,
                            same_physical_winner=first_correct == reverse_correct))
    n = len(results)
    consistent = sum(r["same_physical_winner"] for r in results)
    both_right = sum(r["first_correct"] and r["reverse_correct"] for r in results)
    return dict(pairs=n, calls=2 * n, correct_first=sum(r["first_correct"] for r in results),
                correct_reverse=sum(r["reverse_correct"] for r in results),
                position_consistent=consistent, both_correct=both_right,
                both_wrong=consistent-both_right, swap_disagreements=n-consistent,
                stable_winner_accuracy=both_right/consistent if consistent else None,
                stable_winner_coverage=consistent/n, cases=results)


if __name__ == "__main__":
    from ai_labs_runtime import LocalGGUFModel
    model = LocalGGUFModel()
    try:
        print(json.dumps(audit(model.choose), indent=2))
    finally:
        model.close()
