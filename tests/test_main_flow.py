from argparse import Namespace
import json

import pandas as pd

import barry


def test_main_csv_to_csv_flow(monkeypatch, tmp_path):
    input_path = tmp_path / "input.csv"
    output_path = tmp_path / "output.csv"
    input_path.write_text("name,score\nalpha,10\nbeta,30\ngamma,20\n", encoding="utf-8")

    options = Namespace(
        in_filenames=[str(input_path)],
        out_filename=str(output_path),
        out_format="csv",
        skip_rows=0,
        columns=None,
        skip_header=False,
        delimiter=",",
        sheet_name=None,
        select_columns=None,
        rename_columns=None,
        filter_expr=None,
        drop_duplicates=False,
        duplicate_columns=None,
        no_index=False,
        json_orient="columns",
        pretty_json=False,
        sort_column=None,
        rsort_column=None,
    )
    monkeypatch.setattr(barry, "get_options", lambda: options)

    barry.main()

    result = pd.read_csv(output_path)
    assert result["score"].tolist() == [10, 30, 20]


def test_main_csv_to_json_flow(monkeypatch, tmp_path):
    input_path = tmp_path / "input.csv"
    output_path = tmp_path / "output.json"
    input_path.write_text("name,score\nalpha,10\nbeta,30\n", encoding="utf-8")

    options = Namespace(
        in_filenames=[str(input_path)],
        out_filename=str(output_path),
        out_format="json",
        skip_rows=0,
        columns=None,
        skip_header=False,
        delimiter=",",
        sheet_name=None,
        select_columns=None,
        rename_columns=None,
        filter_expr=None,
        drop_duplicates=False,
        duplicate_columns=None,
        no_index=False,
        json_orient="records",
        pretty_json=True,
        sort_column=None,
        rsort_column=None,
    )
    monkeypatch.setattr(barry, "get_options", lambda: options)

    barry.main()

    records = json.loads(output_path.read_text(encoding="utf-8"))
    assert records[0]["name"] == "alpha"


def test_main_sorting_flow_assigns_sorted_dataframe(monkeypatch, tmp_path):
    input_path = tmp_path / "input.csv"
    output_path = tmp_path / "sorted.csv"
    input_path.write_text("name,score\nalpha,10\nbeta,30\ngamma,20\n", encoding="utf-8")

    options = Namespace(
        in_filenames=[str(input_path)],
        out_filename=str(output_path),
        out_format="csv",
        skip_rows=0,
        columns=None,
        skip_header=False,
        delimiter=",",
        sheet_name=None,
        select_columns=None,
        rename_columns=None,
        filter_expr=None,
        drop_duplicates=False,
        duplicate_columns=None,
        no_index=False,
        json_orient="columns",
        pretty_json=False,
        sort_column="score",
        rsort_column=None,
    )
    monkeypatch.setattr(barry, "get_options", lambda: options)

    barry.main()

    result = pd.read_csv(output_path)
    assert result["score"].tolist() == [10, 20, 30]


def test_main_multi_input_concat_and_transform_pipeline(monkeypatch, tmp_path):
    input_path_one = tmp_path / "input_one.csv"
    input_path_two = tmp_path / "input_two.csv"
    output_path = tmp_path / "output.csv"
    input_path_one.write_text("name,score,team\nalpha,10,a\nbeta,30,b\n", encoding="utf-8")
    input_path_two.write_text("name,score,team\nalpha,10,a\ngamma,20,c\n", encoding="utf-8")

    options = Namespace(
        in_filenames=[str(input_path_one), str(input_path_two)],
        out_filename=str(output_path),
        out_format="csv",
        skip_rows=0,
        columns=None,
        skip_header=False,
        delimiter=",",
        sheet_name=None,
        select_columns=["player", "points"],
        rename_columns={"name": "player", "score": "points"},
        filter_expr="points >= 20",
        drop_duplicates=True,
        duplicate_columns=["player", "points"],
        no_index=True,
        json_orient="columns",
        pretty_json=False,
        sort_column="points",
        rsort_column=None,
    )
    monkeypatch.setattr(barry, "get_options", lambda: options)

    barry.main()

    result = pd.read_csv(output_path)
    assert list(result.columns) == ["player", "points"]
    assert result["points"].tolist() == [20, 30]
