from main import compute_stats


def test_compute_stats_totals_per_speaker():
    attributed = [
        {"speaker": "Jon Stewart", "start": 0.0, "duration": 10.0, "text": "Hello."},
        {"speaker": "Guest", "start": 10.0, "duration": 30.0, "text": "Hi there."},
        {
            "speaker": "Jon Stewart",
            "start": 40.0,
            "duration": 20.0,
            "text": "Interesting.",
        },
    ]
    stats = compute_stats(attributed)
    assert stats["Jon Stewart"]["seconds"] == 30.0
    assert stats["Guest"]["seconds"] == 30.0
    assert stats["Jon Stewart"]["percentage"] == 50.0
    assert stats["Guest"]["percentage"] == 50.0


def test_compute_stats_single_speaker():
    attributed = [
        {
            "speaker": "Jon Stewart",
            "start": 0.0,
            "duration": 60.0,
            "text": "Monologue.",
        },
    ]
    stats = compute_stats(attributed)
    assert stats["Jon Stewart"]["seconds"] == 60.0
    assert stats["Jon Stewart"]["percentage"] == 100.0
