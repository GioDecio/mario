# Issues

Open bugs found outside a story. Remove them once fixed.

- `bronze.py`, `fetch_captions`: only English captions are fetched.
- `pipeline.py`, `_write`: a half-written file is never rebuilt. Write to a
  temporary file and rename it.
- `__init__.py`, `pyproject.toml`: template leftovers (`main()`, `mario` script,
  placeholder description).
