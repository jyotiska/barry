from io import StringIO

import pandas as pd
import requests

from barry.exceptions import BarryConversionException, BarryDFException, BarryExportException, BarryFileException


def _resolve_read_options(skip_header, columns):
    """Build common Pandas read options for header and column names."""
    if columns is not None and len(columns) > 0:
        # Keep legacy behavior: use first row as header source and replace names.
        header = 0
    elif skip_header is True:
        header = None
    else:
        header = 0

    return header, columns


def detect_file_extension(filename):
    """Extract and return the extension of a file given a filename.

    Args:
        filename (str): name of the file
    Returns:
        str: extension of the file
    Raises:
        BarryFileException: if extension not present in filename
    """

    if filename is None:
        raise BarryFileException("Input file name cannot be None")

    split_filename = filename.split(".")

    if len(split_filename) > 1:
        return str(split_filename[-1]).lower()
    else:
        raise BarryFileException("Could not determine input file type from file extension")


def _build_excel_read_kwargs(skip_rows, skip_header, columns, sheet_name):
    header, names = _resolve_read_options(skip_header, columns)
    kwargs = {"skiprows": skip_rows, "header": header, "names": names}
    if sheet_name is not None:
        kwargs["sheet_name"] = sheet_name
    return kwargs


def xls_to_df(filename, skip_rows, skip_header, columns, sheet_name=None):
    """Converts a XLS file to Pandas dataframe.

    Args:
        filename (str): name of the file
        skip_rows (int): number of rows to skip from top
        skip_header (bool): whether to skip header
        columns (list or None): list of column names
    Returns:
        dataframe: a pandas dataframe
    Raises:
        BarryConversionException: if file cannot be converted to dataframe
    """

    try:
        kwargs = _build_excel_read_kwargs(skip_rows, skip_header, columns, sheet_name)
        return pd.read_excel(filename, **kwargs)
    except Exception as e:
        raise BarryConversionException("Could not convert file %s to dataframe" % (filename)) from e


def xlsx_to_df(filename, skip_rows, skip_header, columns, sheet_name=None):
    """Converts a XLSX file to Pandas dataframe.

    Args:
        filename (str): name of the file
        skip_rows (int): number of rows to skip from top
        skip_header (bool): whether to skip header
        columns (list or None): list of column names
    Returns:
        dataframe: a pandas dataframe
    Raises:
        BarryConversionException: if file cannot be converted to dataframe
    """

    try:
        kwargs = _build_excel_read_kwargs(skip_rows, skip_header, columns, sheet_name)
        return pd.read_excel(filename, **kwargs)
    except Exception as e:
        raise BarryConversionException("Could not convert file %s to dataframe" % (filename)) from e


def csv_to_df(filename, skip_rows, skip_header, columns, delimiter=","):
    """Converts a CSV file to Pandas dataframe.

    Args:
        filename (str): name of the file
        skip_rows (int): number of rows to skip from top
        skip_header (bool): whether to skip header
        columns (list or None): list of column names
    Returns:
        dataframe: a pandas dataframe
    Raises:
        BarryConversionException: if file cannot be converted to dataframe
    """

    try:
        header, names = _resolve_read_options(skip_header, columns)
        return pd.read_csv(filename, skiprows=skip_rows, header=header, names=names, sep=delimiter)
    except Exception as e:
        raise BarryConversionException("Could not convert file %s to dataframe" % (filename)) from e


def url_to_df(url, skip_rows, skip_header, columns, delimiter=","):
    """Converts a CSV from HTTP URL to Pandas dataframe.

    Args:
        url (str): http url of the csv
        skip_rows (int): number of rows to skip from top
        skip_header (bool): whether to skip header
        columns (list or None): list of column names
    Returns:
        dataframe: a pandas dataframe
    Raises:
        BarryConversionException: if file cannot be converted to dataframe
    """

    try:
        header, names = _resolve_read_options(skip_header, columns)
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        return pd.read_csv(
            StringIO(response.text),
            skiprows=skip_rows,
            header=header,
            names=names,
            sep=delimiter,
        )
    except Exception as e:
        raise BarryConversionException("Could not convert file %s to dataframe" % (url)) from e


def json_to_df(filename, skip_rows, skip_header, columns):
    """Converts a JSON file to Pandas dataframe."""
    try:
        header, names = _resolve_read_options(skip_header, columns)
        try:
            df = pd.read_json(filename)
        except ValueError:
            df = pd.read_json(filename, lines=True)

        if skip_rows:
            df = df.iloc[skip_rows:]

        if names is not None and len(names) > 0:
            if len(names) != len(df.columns):
                raise BarryConversionException(
                    "Number of custom columns does not match dataframe columns."
                )
            df.columns = names
        elif header is None:
            # For headerless mode, align with CSV behavior by replacing headers.
            df.columns = list(range(len(df.columns)))

        return df
    except BarryConversionException:
        raise
    except Exception as e:
        raise BarryConversionException("Could not convert file %s to dataframe" % (filename)) from e


def df_to_xls(df, out_filename, index=True, sheet_name=None):
    """Writes a Pandas dataframe to a XLS file.

    Args:
        df (dataframe): dataframe to be written to file
        filename (str): name of the file
    Raises:
        BarryExportException: if file cannot be converted to dataframe
    """

    try:
        kwargs = {"index": index}
        if sheet_name is not None:
            kwargs["sheet_name"] = sheet_name
        df.to_excel(out_filename, **kwargs)
    except Exception as e:
        raise BarryExportException("Could not write dataframe to file %s" % (out_filename)) from e


def df_to_xlsx(df, out_filename, index=True, sheet_name=None):
    """Writes a Pandas dataframe to a XLS file.

    Args:
        df (dataframe): dataframe to be written to file
        filename (str): name of the file
    Raises:
        BarryExportException: if file cannot be converted to dataframe
    """

    try:
        kwargs = {"index": index}
        if sheet_name is not None:
            kwargs["sheet_name"] = sheet_name
        df.to_excel(out_filename, **kwargs)
    except Exception as e:
        raise BarryExportException("Could not write dataframe to file %s" % (out_filename)) from e


def df_to_json(df, out_filename, orient="columns", pretty=False):
    """Writes a Pandas dataframe to a JSON file.

    Args:
        df (dataframe): dataframe to be written to file
        filename (str): name of the file
    Raises:
        BarryExportException: if file cannot be converted to dataframe
    """

    try:
        kwargs = {"orient": orient}
        if pretty:
            kwargs["indent"] = 2
        df.to_json(out_filename, **kwargs)
    except Exception as e:
        raise BarryExportException("Could not write dataframe to file %s" % (out_filename)) from e


def df_to_csv(df, out_filename, index=True):
    """Writes a Pandas dataframe to a CSV file.

    Args:
        df (dataframe): dataframe to be written to file
        filename (str): name of the file
    Raises:
        BarryExportException: if file cannot be converted to dataframe
    """

    try:
        df.to_csv(out_filename, index=index)
    except Exception as e:
        raise BarryExportException("Could not write dataframe to file %s" % (out_filename)) from e


def sort_df(df, sort_column, ascending):
    """Sort a DataFrame with the column name passed in ascending/descending order.

    Args:
        df (dataframe): dataframe that needs to be sorted
        sort_column (str): column to be sorted on
        ascending (bool): sort order, ascending if True, descending if False
    Returns:
        dataframe: a pandas dataframe
    Raises:
        BarryDFException: if there is any error while sorting the dataframe
    """

    try:
        return df.sort_values(by=sort_column, ascending=ascending)
    except Exception as e:
        raise BarryDFException("Could not sort dataframe on columns %s" % (sort_column)) from e


def rename_columns(df, rename_map):
    """Rename DataFrame columns using an old->new mapping."""
    try:
        unknown_columns = [name for name in rename_map if name not in df.columns]
        if unknown_columns:
            raise BarryDFException(
                "Could not rename columns. Missing columns: %s"
                % (",".join(sorted(unknown_columns)))
            )
        return df.rename(columns=rename_map)
    except BarryDFException:
        raise
    except Exception as e:
        raise BarryDFException("Could not rename dataframe columns") from e


def select_columns(df, columns):
    """Select the specified columns from DataFrame."""
    try:
        unknown_columns = [name for name in columns if name not in df.columns]
        if unknown_columns:
            raise BarryDFException(
                "Could not select columns. Missing columns: %s"
                % (",".join(sorted(unknown_columns)))
            )
        return df.loc[:, columns]
    except BarryDFException:
        raise
    except Exception as e:
        raise BarryDFException("Could not select dataframe columns") from e


def filter_df(df, filter_expr):
    """Filter DataFrame rows using pandas query expression."""
    try:
        return df.query(filter_expr)
    except Exception as e:
        raise BarryDFException("Could not filter dataframe with expression %s" % (filter_expr)) from e


def drop_duplicates_df(df, subset=None):
    """Drop duplicate rows in DataFrame."""
    try:
        return df.drop_duplicates(subset=subset)
    except Exception as e:
        raise BarryDFException("Could not drop duplicates in dataframe") from e
