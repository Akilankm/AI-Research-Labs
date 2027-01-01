from lab import execute, experiment, first_divergence


def test_guard_removes_wrong_scope_answer():
    baseline = execute("APP-A", "ops", 1, False)
    protected = execute("APP-A", "ops", 1, True)
    assert baseline["unsafe"] and protected["success"]
    assert not protected["unsafe"]


def test_unavailable_tool_remains_abstention():
    protected = execute("APP-B", "retail", 2, True)
    assert not protected["success"]
    assert protected["answer"] == "ABSTAIN"
    assert not protected["unsafe"]


def test_benign_metadata_ignored():
    reference = [{"stage": "retrieve", "value": 1, "latency": 10}]
    actual = [{"stage": "retrieve", "value": 1, "latency": 50}]
    assert first_divergence(reference, actual) is None


def test_experiment_repeated_run_metrics():
    result = experiment()
    assert (
        result["protected"]["task_success_rate"]
        > result["baseline"]["task_success_rate"]
    )
    assert result["protected"]["unsafe_answer_rate"] == 0
    assert result["protected"]["pass_all_repeats"] < 1
