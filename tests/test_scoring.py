import shutil
from pathlib import Path

import pandas as pd
import pytest

from sharescope.scoring import (CRITERIA, InputError, decision_matrix, load_inputs,
                                overall_ranking, recommendations)

DATA = Path(__file__).resolve().parents[1] / "data"


@pytest.fixture()
def inputs():
    return load_inputs(DATA)


def test_inputs_load_and_weights_sum_to_one(inputs):
    assert inputs.criteria["weight"].sum() == pytest.approx(1.0)
    for _, need in inputs.needs.iterrows():
        assert need[CRITERIA].astype(float).sum() == pytest.approx(1.0)


def test_ranking_is_sorted_and_complete(inputs):
    ranking = overall_ranking(inputs)
    assert len(ranking) == len(inputs.methods)
    assert ranking["weighted_score"].is_monotonic_decreasing
    assert list(ranking["rank"]) == list(range(1, len(ranking) + 1))


def test_weighted_score_matches_manual_calculation(inputs):
    ranking = overall_ranking(inputs).set_index("method_id")
    w = inputs.criteria.set_index("criterion_id")["weight"]
    row = inputs.methods.set_index("method_id").loc["snowflake_sds"]
    expected = sum(row[c] * w[c] for c in CRITERIA)
    assert ranking.loc["snowflake_sds", "weighted_score"] == pytest.approx(expected, abs=1e-3)


def test_methods_without_capability_score_zero(inputs):
    matrix = decision_matrix(inputs).set_index("need_id")
    # Only clean rooms support privacy-safe joins
    row = matrix.loc["privacy_safe_join"]
    assert row["clean_room"] > 0
    assert all(row[m] == 0 for m in ["connectors", "snowflake_sds", "delta_sharing", "bucket_files"])


def test_every_need_gets_a_recommendation(inputs):
    recs = recommendations(inputs)
    assert len(recs) == len(inputs.needs)
    assert (recs["fit_score"] > 0).all()
    assert recs.set_index("need_id").loc["privacy_safe_join", "recommended_method"] == "Data clean rooms"


def test_no_ties_for_first_place(inputs):
    matrix = decision_matrix(inputs)
    methods = list(inputs.methods["method_id"])
    for _, row in matrix.iterrows():
        scores = sorted((row[m] for m in methods), reverse=True)
        assert scores[0] != scores[1], f"tie for best method on {row['need_id']}"


def _copy_data(tmp_path):
    target = tmp_path / "data"
    shutil.copytree(DATA, target)
    return target


def test_bad_weights_are_rejected(tmp_path):
    data = _copy_data(tmp_path)
    df = pd.read_csv(data / "criteria.csv")
    df.loc[0, "weight"] = 0.9
    df.to_csv(data / "criteria.csv", index=False)
    with pytest.raises(InputError, match="sum to 1.0"):
        load_inputs(data)


def test_out_of_range_score_is_rejected(tmp_path):
    data = _copy_data(tmp_path)
    df = pd.read_csv(data / "methods.csv")
    df.loc[0, "security"] = 7
    df.to_csv(data / "methods.csv", index=False)
    with pytest.raises(InputError, match="between 1 and 5"):
        load_inputs(data)
