import json

import pytest

from qa_csv_diff_assert import assert_csv_equal, compare_csv
from qa_csv_diff_assert.cli import main

EXPECTED = "id,name,score\n1,ada,9.5\n2,bo,7.0\n"
ACTUAL_OK = "id,name,score\n2,bo,7.0000001\n1,ada,9.5\n"
ACTUAL_BAD = "id,name,score\n1,ada,9.4\n3,cy,1.0\n"


def test_tolerance_and_key_matching():
    report = compare_csv(EXPECTED, ACTUAL_OK, abs_tol=1e-6, key_column="id")
    assert report["ok"] is True
    bad = compare_csv(EXPECTED, ACTUAL_BAD, key_column="id")
    assert bad["ok"] is False
    assert {d["type"] for d in bad["diffs"]} == {"cell", "missing-row", "extra-row"}
    with pytest.raises(AssertionError):
        assert_csv_equal(EXPECTED, ACTUAL_BAD, key_column="id")


def test_cli(tmp_path, capsys):
    exp = tmp_path / "exp.csv"
    act = tmp_path / "act.csv"
    exp.write_text(EXPECTED)
    act.write_text(ACTUAL_OK)
    assert main([str(exp), str(act), "--key", "id", "--abs-tol", "0.001", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["ok"] is True
