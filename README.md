VD-9 #time 2d 5h #comment Task completed ahead of schedule
VD-9 #time 2d #comment Very Cool

Change 1
Change 2
Change 3
Change 4
Chnage 5
change 6

## W-2 Fill

UniBasic program that fills an IRS Form W-2 PDF by reading employee and YTD
payroll data from Unidata files and calling a Python helper in-process
through Rocket Unidata's BASIC Python API.

### Prerequisites

- Rocket Unidata 8.2.4+ (or UniVerse 11.3.1+) with the Python option enabled.
- `pip install -r python/requirements.txt` into the interpreter Unidata uses.
- `forms/fw2_template.pdf` — IRS fillable W-2 template (see `forms/README.md`).
- `python/w2_fill.py` reachable via Unidata's `PYTHONPATH` (see `python/README.md`).

### Data files expected

- `EMPLOYEE` — keyed by employee ID; attrs 1..4 = name, SSN, address, city/state/zip.
- `YTD.WAGES` — keyed by `<employee-id>*<tax-year>`; attrs 1..18 cover boxes 1–14
  (amounts, Box 12 code/amount multivalues, Box 13 flags, Box 14 label/amount
  multivalues). See `BP/W2.FILL` for the exact attribute layout.
- `CONTROL` — record `W2.EMPLOYER` with attrs 1..5 = EIN, name, address, CSZ,
  control number.

### Usage

```
RUN BP W2.FILL 123-45-6789          ;* current calendar year
RUN BP W2.FILL 123-45-6789 2025     ;* explicit tax year
```

Output lands at `out/W2_<employee-id>_<tax-year>.pdf`.
