import argparse


def _non_negative_int(value):
    try:
        parsed = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Expected an integer value.") from exc

    if parsed < 0:
        raise argparse.ArgumentTypeError("Value must be >= 0.")
    return parsed


def _parse_csv_list(value):
    if value is None:
        return None
    return [item.strip() for item in value.split(",") if item.strip()]


def _parse_rename_columns(value):
    if value is None:
        return None

    mapping = {}
    pairs = [item.strip() for item in value.split(",") if item.strip()]
    if not pairs:
        raise argparse.ArgumentTypeError("Rename mapping cannot be empty.")

    for pair in pairs:
        if ":" not in pair:
            raise argparse.ArgumentTypeError(
                "Invalid rename mapping syntax. Use old:new,old2:new2."
            )
        old_name, new_name = pair.split(":", 1)
        old_name = old_name.strip()
        new_name = new_name.strip()
        if not old_name or not new_name:
            raise argparse.ArgumentTypeError(
                "Invalid rename mapping syntax. Use old:new,old2:new2."
            )
        mapping[old_name] = new_name

    return mapping


def get_options(argv=None):
    """Organize passed arguments and options to a dictionary.

    Returns:
        dict: a dictionary with all options and their values
    Raises:
        ParserError: when required options are not passed
    """

    parser = argparse.ArgumentParser(
        prog="barry",
        description="All-rounder command line tool against spreadsheets",
    )
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        nargs="+",
        dest="in_filenames",
        help="One or more input file names or URLs (Required)",
        metavar="<input_filename>",
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        dest="out_filename",
        help="Output File Name (Required)",
        metavar="<output_filename>",
    )
    parser.add_argument(
        "-f",
        "--format",
        default="csv",
        choices=("json", "csv", "xls", "xlsx"),
        dest="out_format",
        help="Output File Format",
        metavar="json/csv/xls/xlsx",
    )
    parser.add_argument(
        "--skip-rows",
        default=0,
        type=_non_negative_int,
        dest="skip_rows",
        help="Number of rows to skip (Default 0)",
    )
    parser.add_argument(
        "-c",
        "--columns",
        default=None,
        dest="columns",
        help="Comma separated list of column names to replace existing columns",
    )
    parser.add_argument(
        "--skip-header",
        action="store_true",
        default=False,
        dest="skip_header",
        help="Skip column header (Default False)",
    )
    parser.add_argument(
        "--delimiter",
        default=",",
        dest="delimiter",
        help="Delimiter to use for CSV parsing (Default comma)",
    )
    parser.add_argument(
        "--sheet-name",
        default=None,
        dest="sheet_name",
        help="Excel sheet name to read from and/or write to",
    )
    parser.add_argument(
        "--select-columns",
        default=None,
        type=_parse_csv_list,
        dest="select_columns",
        help="Comma-separated list of columns to keep in output",
    )
    parser.add_argument(
        "--rename-columns",
        default=None,
        type=_parse_rename_columns,
        dest="rename_columns",
        help="Comma-separated rename mapping: old:new,old2:new2",
    )
    parser.add_argument(
        "--filter",
        default=None,
        dest="filter_expr",
        help="Pandas query expression used to filter rows",
    )
    parser.add_argument(
        "--drop-duplicates",
        action="store_true",
        default=False,
        dest="drop_duplicates",
        help="Drop duplicate rows",
    )
    parser.add_argument(
        "--duplicate-columns",
        default=None,
        type=_parse_csv_list,
        dest="duplicate_columns",
        help="Columns used for duplicate detection (requires --drop-duplicates)",
    )
    parser.add_argument(
        "--no-index",
        action="store_true",
        default=False,
        dest="no_index",
        help="Exclude DataFrame index from exported output",
    )
    parser.add_argument(
        "--json-orient",
        default="columns",
        choices=("split", "records", "index", "columns", "values", "table"),
        dest="json_orient",
        help="JSON orientation for output (Default columns)",
    )
    parser.add_argument(
        "--pretty-json",
        action="store_true",
        default=False,
        dest="pretty_json",
        help="Pretty print JSON output with indentation",
    )
    sort_group = parser.add_mutually_exclusive_group()
    sort_group.add_argument(
        "-s",
        "--sort",
        default=None,
        dest="sort_column",
        help="Column name to sort (default None)",
        metavar="<sort_column_name>",
    )
    sort_group.add_argument(
        "-r",
        "--rsort",
        default=None,
        dest="rsort_column",
        help="Column name to reverse sort (default None)",
        metavar="<rsort_column_name>",
    )

    options = parser.parse_args(argv)

    if options.duplicate_columns and not options.drop_duplicates:
        parser.error("--duplicate-columns requires --drop-duplicates.")
    if options.pretty_json and options.out_format != "json":
        parser.error("--pretty-json can be used only when --format json.")
    if options.json_orient != "columns" and options.out_format != "json":
        parser.error("--json-orient can be used only when --format json.")

    return options
