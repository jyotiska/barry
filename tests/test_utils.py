import pytest

from barry.utils import get_options


def test_get_options_requires_input_and_output():
    with pytest.raises(SystemExit):
        get_options([])


def test_get_options_defaults():
    options = get_options(["-i", "in.csv", "-o", "out.csv"])
    assert options.in_filenames == ["in.csv"]
    assert options.out_filename == "out.csv"
    assert options.out_format == "csv"
    assert options.skip_rows == 0
    assert options.skip_header is False
    assert options.columns is None
    assert options.delimiter == ","
    assert options.sheet_name is None
    assert options.select_columns is None
    assert options.rename_columns is None
    assert options.filter_expr is None
    assert options.drop_duplicates is False
    assert options.duplicate_columns is None
    assert options.no_index is False
    assert options.json_orient == "columns"
    assert options.pretty_json is False
    assert options.sort_column is None
    assert options.rsort_column is None


def test_get_options_all_supported_args():
    options = get_options(
        [
            "-i",
            "in.csv",
            "-o",
            "out.json",
            "-f",
            "json",
            "--skip-rows",
            "3",
            "-c",
            "name,score",
            "--skip-header",
            "--delimiter",
            ";",
            "--sheet-name",
            "SheetOne",
            "--select-columns",
            "name,score",
            "--rename-columns",
            "name:player,score:points",
            "--filter",
            "score > 10",
            "--drop-duplicates",
            "--duplicate-columns",
            "name",
            "--no-index",
            "--json-orient",
            "records",
            "--pretty-json",
            "-s",
            "score",
        ]
    )
    assert options.out_format == "json"
    assert options.skip_rows == 3
    assert options.columns == "name,score"
    assert options.skip_header is True
    assert options.delimiter == ";"
    assert options.sheet_name == "SheetOne"
    assert options.select_columns == ["name", "score"]
    assert options.rename_columns == {"name": "player", "score": "points"}
    assert options.filter_expr == "score > 10"
    assert options.drop_duplicates is True
    assert options.duplicate_columns == ["name"]
    assert options.no_index is True
    assert options.json_orient == "records"
    assert options.pretty_json is True
    assert options.sort_column == "score"


def test_get_options_rejects_unknown_output_format():
    with pytest.raises(SystemExit):
        get_options(["-i", "in.csv", "-o", "out.foo", "-f", "foo"])


def test_get_options_rejects_negative_skip_rows():
    with pytest.raises(SystemExit):
        get_options(["-i", "in.csv", "-o", "out.csv", "--skip-rows", "-1"])


def test_get_options_supports_multi_input():
    options = get_options(["-i", "a.csv", "b.csv", "-o", "out.csv"])
    assert options.in_filenames == ["a.csv", "b.csv"]


def test_get_options_rejects_invalid_rename_map():
    with pytest.raises(SystemExit):
        get_options(["-i", "in.csv", "-o", "out.csv", "--rename-columns", "badmap"])


def test_get_options_rejects_duplicate_columns_without_drop_duplicates():
    with pytest.raises(SystemExit):
        get_options(
            [
                "-i",
                "in.csv",
                "-o",
                "out.csv",
                "--duplicate-columns",
                "name",
            ]
        )


def test_get_options_rejects_pretty_json_for_non_json_output():
    with pytest.raises(SystemExit):
        get_options(["-i", "in.csv", "-o", "out.csv", "--pretty-json"])


def test_get_options_rejects_json_orient_for_non_json_output():
    with pytest.raises(SystemExit):
        get_options(
            [
                "-i",
                "in.csv",
                "-o",
                "out.csv",
                "--json-orient",
                "records",
            ]
        )
