import pandas as pd

from barry import convert
from barry.exceptions import BarryArgumentException, BarryFileException
from barry.utils import get_options


def _is_url(path):
    return path.startswith("http://") or path.startswith("https://")


def _load_dataframe(source, skip_rows, skip_header, column_names, delimiter, sheet_name):
    if _is_url(source):
        return convert.url_to_df(source, skip_rows, skip_header, column_names, delimiter)

    input_file_extension = convert.detect_file_extension(source)
    if input_file_extension == "xls":
        return convert.xls_to_df(source, skip_rows, skip_header, column_names, sheet_name=sheet_name)
    if input_file_extension == "xlsx":
        return convert.xlsx_to_df(source, skip_rows, skip_header, column_names, sheet_name=sheet_name)
    if input_file_extension == "csv":
        return convert.csv_to_df(source, skip_rows, skip_header, column_names, delimiter)
    if input_file_extension == "json":
        return convert.json_to_df(source, skip_rows, skip_header, column_names)

    raise BarryFileException(
        "Input file format not supported. Currently supported file formats - xls/xlsx/csv/json"
    )


def main():
    """Entry point of the program."""

    # Get all command line arguments
    cmd_options = vars(get_options())

    # Check if rows need to be skipped from start
    skip_rows = int(cmd_options["skip_rows"])

    # Check if the user wants to skip header
    skip_header = cmd_options["skip_header"]

    # Check if the user has passed a list of columns names explicitly
    column_names = cmd_options["columns"]
    if column_names is not None:
        column_names = column_names.split(",")
    delimiter = cmd_options["delimiter"]
    sheet_name = cmd_options["sheet_name"]

    # Load one or more input sources and concatenate.
    inputs = cmd_options["in_filenames"]
    dfs = [
        _load_dataframe(item, skip_rows, skip_header, column_names, delimiter, sheet_name)
        for item in inputs
    ]
    if not dfs:
        raise BarryArgumentException("At least one input source is required.")
    df = pd.concat(dfs, ignore_index=True) if len(dfs) > 1 else dfs[0]

    # Handle dataframe transformations
    if cmd_options["rename_columns"]:
        df = convert.rename_columns(df, cmd_options["rename_columns"])

    if cmd_options["select_columns"]:
        df = convert.select_columns(df, cmd_options["select_columns"])

    if cmd_options["filter_expr"]:
        df = convert.filter_df(df, cmd_options["filter_expr"])

    if cmd_options["drop_duplicates"]:
        df = convert.drop_duplicates_df(df, cmd_options["duplicate_columns"])

    # Check if a column need to be sorted
    if cmd_options["sort_column"]:
        sort_column = cmd_options["sort_column"]
        ascending = True
        df = convert.sort_df(df, sort_column, ascending)
    elif cmd_options["rsort_column"]:
        sort_column = cmd_options["rsort_column"]
        ascending = False
        df = convert.sort_df(df, sort_column, ascending)

    # Based on the output format, write the dataframe to disk
    write_index = not cmd_options["no_index"]
    if cmd_options["out_format"] == "xls":
        convert.df_to_xls(df, cmd_options["out_filename"], index=write_index, sheet_name=sheet_name)
    elif cmd_options["out_format"] == "xlsx":
        convert.df_to_xlsx(df, cmd_options["out_filename"], index=write_index, sheet_name=sheet_name)
    elif cmd_options["out_format"] == "json":
        convert.df_to_json(
            df,
            cmd_options["out_filename"],
            orient=cmd_options["json_orient"],
            pretty=cmd_options["pretty_json"],
        )
    else:
        convert.df_to_csv(df, cmd_options["out_filename"], index=write_index)


if __name__ == '__main__':
    main()
