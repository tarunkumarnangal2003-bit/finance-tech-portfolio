"""The website JSON must be reproducible and must carry the simulated-data disclaimer."""

import json

from tradeops.export import export


def test_export_is_reproducible_and_labelled(tmp_path):
    a = export(tmp_path / "a.json", seed=42)
    b = export(tmp_path / "b.json", seed=42)
    for s in (a, b):
        s["meta"].pop("run_id")            # run ids are unique per run by design
    assert a["headline"] == b["headline"] and a["reports"] == b["reports"]
    assert a["meta"]["data_source"] == "SIMULATED"
    assert "simulated" in a["meta"]["disclaimer"].lower()


def test_export_validation_is_perfect_on_default_seed(tmp_path):
    s = export(tmp_path / "x.json")
    v = s["validation"]
    assert v["correctly_identified"] == v["injected_breaks"] and v["false_positives"] == 0
    assert json.loads((tmp_path / "x.json").read_text())["headline"]["trades"] == 400
