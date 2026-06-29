from main import _rollup_totals


def test_compute_stats_totals_per_speaker():
    stats = _rollup_totals(
        interviewer_total=30.0, guest_total=30.0, interviewer="Jon Stewart"
    )
    assert stats["Jon Stewart"]["seconds"] == 30.0
    assert stats["Guest"]["seconds"] == 30.0
    assert stats["Jon Stewart"]["percentage"] == 50.0
    assert stats["Guest"]["percentage"] == 50.0


def test_compute_stats_single_speaker():
    stats = _rollup_totals(
        interviewer_total=60.0, guest_total=0.0, interviewer="Jon Stewart"
    )
    assert stats["Jon Stewart"]["seconds"] == 60.0
    assert stats["Jon Stewart"]["percentage"] == 100.0
