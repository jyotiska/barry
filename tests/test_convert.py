import pandas as pd
import pytest

from barry import convert
from barry.exceptions import BarryConversionException, BarryDFException, BarryFileException


def test_detect_file_extension_valid():
    assert convert.detect_file_extension("report.CSV") == "csv"
    assert convert.detect_file_extension("sheet.xlsx") == "xlsx"


def test_detect_file_extension_none_raises():
    with pytest.raises(BarryFileException):
        convert.detect_file_extension(None)


def test_detect_file_extension_without_extension_raises():
    with pytest.raises(BarryFileException):
        convert.detect_file_extension("README")


def test_csv_to_df_basic(sample_csv_file):
    df = convert.csv_to_df(str(sample_csv_file), skip_rows=0, skip_header=False, columns=None)
    assert list(df.columns) == ["name", "score"]
    assert len(df) == 3


def test_csv_to_df_honors_delimiter(tmp_path):
    csv_path = tmp_path / "semicolon.csv"
    csv_path.write_text("name;score\nalpha;10\n", encoding="utf-8")
    df = convert.csv_to_df(str(csv_path), skip_rows=0, skip_header=False, columns=None, delimiter=";")
    assert list(df.columns) == ["name", "score"]
    assert int(df.iloc[0]["score"]) == 10


def test_csv_to_df_with_custom_columns(sample_csv_file):
    df = convert.csv_to_df(
        str(sample_csv_file),
        skip_rows=0,
        skip_header=False,
        columns=["player", "points"],
    )
    assert list(df.columns) == ["player", "points"]


def test_xls_to_df_calls_read_excel(monkeypatch):
    expected = pd.DataFrame([{"a": 1}])

    def fake_read_excel(filename, **kwargs):
        assert filename == "input.xls"
        assert kwargs["skiprows"] == 2
        assert kwargs["header"] == 0
        assert kwargs["names"] is None
        assert kwargs["sheet_name"] == "Sheet1"
        return expected

    monkeypatch.setattr(convert.pd, "read_excel", fake_read_excel)
    result = convert.xls_to_df("input.xls", skip_rows=2, skip_header=False, columns=None, sheet_name="Sheet1")
    assert result.equals(expected)


def test_xlsx_to_df_calls_read_excel(monkeypatch):
    expected = pd.DataFrame([{"a": 1}])

    def fake_read_excel(filename, **kwargs):
        assert filename == "input.xlsx"
        assert kwargs["skiprows"] == 0
        assert kwargs["header"] == 0
        assert kwargs["names"] == ["name"]
        return expected

    monkeypatch.setattr(convert.pd, "read_excel", fake_read_excel)
    result = convert.xlsx_to_df("input.xlsx", skip_rows=0, skip_header=False, columns=["name"])
    assert result.equals(expected)


def test_url_to_df_reads_content(monkeypatch, sample_csv_url_payload):
    class FakeResponse:
        text = sample_csv_url_payload

        @staticmethod
        def raise_for_status():
            return None

    def fake_get(url, timeout):
        assert url == "https://example.com/data.csv"
        assert timeout == 30
        return FakeResponse()

    monkeypatch.setattr(convert.requests, "get", fake_get)
    df = convert.url_to_df("https://example.com/data.csv", 0, False, None)
    assert list(df.columns) == ["name", "score"]
    assert len(df) == 3


def test_url_to_df_raises_with_url_in_message(monkeypatch):
    def fake_get(*_args, **_kwargs):
        raise RuntimeError("network error")

    monkeypatch.setattr(convert.requests, "get", fake_get)
    with pytest.raises(BarryConversionException) as exc:
        convert.url_to_df("https://example.com/fail.csv", 0, False, None)
    assert "https://example.com/fail.csv" in str(exc.value)


def test_export_helpers_write_files(sample_df, tmp_path):
    csv_path = tmp_path / "out.csv"
    json_path = tmp_path / "out.json"

    convert.df_to_csv(sample_df, str(csv_path), index=False)
    convert.df_to_json(sample_df, str(json_path), orient="records", pretty=True)

    assert csv_path.exists()
    assert json_path.exists()
    assert json_path.read_text(encoding="utf-8").lstrip().startswith("[")


def test_export_excel_helpers_call_to_excel(monkeypatch, sample_df, tmp_path):
    calls = []

    def fake_to_excel(self, filename, *args, **kwargs):
        calls.append((filename, kwargs))

    monkeypatch.setattr(pd.DataFrame, "to_excel", fake_to_excel, raising=False)

    xls_path = tmp_path / "out.xls"
    xlsx_path = tmp_path / "out.xlsx"
    convert.df_to_xls(sample_df, str(xls_path), index=False, sheet_name="OutSheet")
    convert.df_to_xlsx(sample_df, str(xlsx_path), index=False, sheet_name="OutSheet")

    assert (str(xls_path), {"index": False, "sheet_name": "OutSheet"}) in calls
    assert (str(xlsx_path), {"index": False, "sheet_name": "OutSheet"}) in calls


def test_sort_df_ascending(sample_df):
    result = convert.sort_df(sample_df, "score", True)
    assert result["score"].tolist() == [10, 20, 30]


def test_sort_df_descending(sample_df):
    result = convert.sort_df(sample_df, "score", False)
    assert result["score"].tolist() == [30, 20, 10]


def test_json_to_df_array(tmp_path):
    file_path = tmp_path / "in.json"
    file_path.write_text('[{"name":"alpha","score":10},{"name":"beta","score":20}]', encoding="utf-8")
    df = convert.json_to_df(str(file_path), 0, False, None)
    assert list(df.columns) == ["name", "score"]
    assert len(df) == 2


def test_json_to_df_jsonl_fallback(tmp_path):
    file_path = tmp_path / "in.json"
    file_path.write_text('{"name":"alpha","score":10}\n{"name":"beta","score":20}\n', encoding="utf-8")
    df = convert.json_to_df(str(file_path), 0, False, None)
    assert len(df) == 2


def test_rename_columns(sample_df):
    result = convert.rename_columns(sample_df, {"name": "player", "score": "points"})
    assert list(result.columns) == ["player", "points"]


def test_rename_columns_raises_on_unknown_column(sample_df):
    with pytest.raises(BarryDFException):
        convert.rename_columns(sample_df, {"missing": "new_name"})


def test_select_columns(sample_df):
    result = convert.select_columns(sample_df, ["score"])
    assert list(result.columns) == ["score"]


def test_select_columns_raises_on_unknown_column(sample_df):
    with pytest.raises(BarryDFException):
        convert.select_columns(sample_df, ["missing"])


def test_filter_df(sample_df):
    result = convert.filter_df(sample_df, "score > 15")
    assert result["score"].tolist() == [30, 20]


def test_filter_df_invalid_expression_raises(sample_df):
    with pytest.raises(BarryDFException):
        convert.filter_df(sample_df, "score >> 10")


def test_drop_duplicates_df():
    df = pd.DataFrame(
        [
            {"name": "alpha", "score": 10},
            {"name": "alpha", "score": 10},
            {"name": "beta", "score": 20},
        ]
    )
    result = convert.drop_duplicates_df(df, subset=["name", "score"])
    assert len(result) == 2
