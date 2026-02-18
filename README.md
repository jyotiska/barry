# Barry

Barry is a command-line data conversion and shaping tool for tabular files.
It converts between CSV, XLS, XLSX, and JSON, and now supports multi-input merges
plus common dataframe-style transformations directly from CLI flags.

## Features

- Convert among `csv`, `xls`, `xlsx`, and `json`.
- Read from local files and HTTP/HTTPS CSV URLs.
- Read one or many inputs and concatenate them into one output.
- Apply transformations before export:
  - rename columns
  - select columns
  - filter rows (pandas query syntax)
  - drop duplicates
  - sort ascending/descending
- Control output formatting:
  - JSON orientation and pretty-printing
  - include/exclude index for CSV/XLS/XLSX output
  - Excel sheet name for read/write

## Requirements

- Python `>=3.9`
- `pandas`
- `requests`

Installed automatically when using `pip install -e .`.

## Installation

Install the CLI:

```bash
python3 -m pip install -e .
```

Install with test dependencies:

```bash
python3 -m pip install -e ".[test]"
```

## Migration Note (Breaking Change)

`--input` now accepts **one or more** inputs:

```bash
# old style (still valid, now treated as a one-item list)
barry -i in.csv -o out.csv

# new multi-input usage
barry -i jan.csv feb.csv mar.csv -o q1.csv
```

## Usage

```bash
barry -i <input1> [input2 ...] -o <output_file> [options]
```

### Required Arguments

- `-i, --input`: One or more input file paths or CSV URLs
- `-o, --output`: Output file path

### Core Options

- `-f, --format {csv,json,xls,xlsx}`: Output format (default: `csv`)
- `--skip-rows N`: Skip first `N` rows from each input
- `--skip-header`: Treat first row as data (headerless input mode)
- `-c, --columns name1,name2,...`: Override detected column names
- `--delimiter ";"`: Delimiter for CSV input and URL CSV input
- `--sheet-name NAME`: Excel sheet name to read from/write to

### Transform Options (Pipeline)

Pipeline order:

`load -> concat -> rename -> select -> filter -> dedup -> sort -> export`

- `--rename-columns old:new,old2:new2`
- `--select-columns col1,col2,...`
- `--filter "score > 10 and team == 'A'"`
- `--drop-duplicates`
- `--duplicate-columns col1,col2` (requires `--drop-duplicates`)
- `-s, --sort COLUMN`
- `-r, --rsort COLUMN`

### Output Control

- `--no-index`: Exclude index for CSV/XLS/XLSX output
- `--json-orient {split,records,index,columns,values,table}`
- `--pretty-json` (only valid with `--format json`)

## Examples

Convert CSV to pretty JSON records:

```bash
barry -i sales.csv -o sales.json -f json --json-orient records --pretty-json
```

Merge multiple monthly files, deduplicate, and export:

```bash
barry -i jan.csv feb.csv mar.csv -o q1.csv --drop-duplicates --duplicate-columns id
```

Rename and select columns, then filter and sort:

```bash
barry -i events.csv -o cleaned.csv \
  --rename-columns name:player,score:points \
  --select-columns player,points \
  --filter "points >= 20" \
  -r points
```

Read URL CSV and write Excel sheet:

```bash
barry -i "https://example.com/data.csv" -o data.xlsx -f xlsx --sheet-name Import
```

## Error Handling

Barry uses typed exceptions:

- `BarryFileException`: input path/type detection issues
- `BarryConversionException`: input parsing/reading failures
- `BarryDFException`: transformation failures (missing columns, bad filters, sort errors)
- `BarryExportException`: output write failures
- `BarryArgumentException`: invalid CLI argument combinations

## Troubleshooting

- `--duplicate-columns requires --drop-duplicates`
  - Add `--drop-duplicates` when specifying duplicate columns.
- `--pretty-json can be used only when --format json`
  - Set `-f json` or remove `--pretty-json`.
- `Could not filter dataframe with expression ...`
  - Verify query syntax and column names.
- `Could not select columns. Missing columns: ...`
  - Check exact column names after rename/columns overrides.

## Limitations

- URL input currently supports CSV payloads.
- Filter expressions use `pandas.DataFrame.query`; expression validity depends on pandas query syntax.
- Extremely large files are loaded into memory; no chunked processing yet.

## Development

Run tests:

```bash
python3 -m pytest -q
```

Run coverage:

```bash
python3 -m pytest --cov=barry --cov-report=term-missing
```

## License

MIT License. See `LICENSE`.
