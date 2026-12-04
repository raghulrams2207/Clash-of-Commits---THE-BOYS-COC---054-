import json

from demand_training import DEMO_DATA, fit_demand


def test_public_training_sets_have_held_out_dates():
    samples = json.loads(DEMO_DATA.read_text(encoding="utf-8"))
    assert len(samples) >= 2
    for rows in samples.values():
        report = fit_demand(rows)
        assert report["training_days"] + report["test_days"] == len(rows)
        assert report["test_days"] > 0
        assert report["ridge"]["mae"] >= 0
        assert report["baseline"]["mae"] >= 0
        assert len(report["forecast"]) == 28
        assert report["forecast"][0]["Date"] > report["test_end"]
