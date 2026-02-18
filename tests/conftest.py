import pandas as pd
import pytest


@pytest.fixture
def sample_df():
    return pd.DataFrame(
        [
            {"name": "alpha", "score": 10},
            {"name": "beta", "score": 30},
            {"name": "gamma", "score": 20},
        ]
    )


@pytest.fixture
def sample_csv_file(tmp_path):
    csv_path = tmp_path / "input.csv"
    csv_path.write_text("name,score\nalpha,10\nbeta,30\ngamma,20\n", encoding="utf-8")
    return csv_path


@pytest.fixture
def sample_csv_url_payload():
    return "name,score\nalpha,10\nbeta,30\ngamma,20\n"
