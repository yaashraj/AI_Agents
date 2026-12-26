from interview import questions, safe_evaluate

# (question id, answer, approach works?, is optimal?)
CASES = [
    (1, "slow and fast pointers", True, True),
    (1, "store visited nodes in a hash set", True, False),
    (1, "use binary search", False, False),
    (2, "use a hash map of seen values", True, True),
    (2, "sort the array, then use two pointers", True, False),
    (2, "two pointers without sorting", False, False),
    (3, "push opening brackets on a stack and match closing ones", True, True),
    (3, "only count opening and closing brackets", False, False),
]

passed = 0
for qid, answer, works, optimal in CASES:
    q = next(q for q in questions if q["id"] == qid)
    try:
        r = safe_evaluate(q["question"], q["reference"], answer)
        # optimality only matters when the approach works
        ok = r.approach_works == works and (not works or r.is_optimal == optimal)
    except Exception as e:
        print("Error:", e)
        ok = False
    passed += ok
    print("PASS" if ok else "FAIL", "-", answer)
    if not ok and "r" in globals():
        print("   works:", r.approach_works, "| optimal:", r.is_optimal, "|", r.reason)

print(f"\nAccuracy: {passed}/{len(CASES)}")