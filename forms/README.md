# PDF templates

Drop the fillable IRS Form W-2 PDF in this directory as `fw2_template.pdf`
before running `BP/W2.FILL`. The file is not vendored here because IRS
publishes new revisions every tax year and we don't want to ship a stale
copy.

- Download:  https://www.irs.gov/forms-pubs/about-form-w-2
  (look for the "Fillable Forms" PDF for the tax year you need)
- Expected path: `forms/fw2_template.pdf`
- Expected AcroForm field names: see `FIELD_MAP` and `CHECKBOX_MAP` in
  `../python/w2_fill.py`. The defaults match the current IRS fillable
  template; if you use a different revision, update those dictionaries
  rather than the UniBasic program.

To inspect the field names of a given template:

```
python3 -c "from pdfrw import PdfReader; \
  [print(a.T) for p in PdfReader('forms/fw2_template.pdf').pages \
   for a in (p.Annots or []) if a.T]"
```
