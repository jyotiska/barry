# Contributing to Barry

Thanks for contributing to Barry.

## Development setup

1. Create and activate a virtual environment.
2. Install the package with test dependencies:

```bash
python3 -m pip install -e ".[test]"
```

## Running tests

Run the test suite before opening a PR:

```bash
python3 -m pytest -q
```

Optionally run coverage:

```bash
python3 -m pytest --cov=barry --cov-report=term-missing
```

## Pull requests

- Keep changes focused and small where possible.
- Add or update tests for behavioral changes.
- Update `README.md` for user-facing CLI or behavior changes.
- Add an entry to `CHANGELOG.md` for notable updates.
