# Python helpers

## `w2_fill.py`

Called in-process from UniBasic via Rocket Unidata's Python BASIC API
(`PyImport` + `PyCallFunction`). Exposes one function:

```python
fill_w2(data_json: str, template_pdf: str, output_pdf: str) -> str
```

Returns `"OK"` on success or `"ERR:<message>"` on any failure (exceptions are
caught and stringified, so a Python error does not trap back into UniBasic).

### Wiring into Unidata

1. Install the dependency into the Python interpreter Unidata is configured
   to use:
   ```
   pip install -r python/requirements.txt
   ```
2. Make `w2_fill` importable. Either:
   - add this directory to `PYTHONPATH` in `udtconfig`, or
   - copy `w2_fill.py` into a site directory already on Unidata's path
     (commonly `$UDTBIN/python` or the interpreter's `site-packages`).
3. Confirm at the TCL prompt:
   ```
   RUNPY -c "import w2_fill; print(w2_fill.__file__)"
   ```

### Standalone smoke test

The module also runs outside Unidata for debugging:

```
python3 python/w2_fill.py data.json forms/fw2_template.pdf /tmp/test.pdf
```

### Field-name mapping

`FIELD_MAP` / `CHECKBOX_MAP` at the top of `w2_fill.py` translate JSON keys
(the ones emitted by `BP/W2.FILL`) to AcroForm field names. The defaults
match the IRS fillable W-2 shipped on irs.gov; if you use a different
template, adjust those two dictionaries.
