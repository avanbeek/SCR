"""Fill an IRS Form W-2 PDF from a JSON field map.

Called in-process from UniBasic via `PyCallFunction('w2_fill', 'fill_w2', ...)`.
Returns a plain string so UniBasic can inspect the outcome: 'OK' on success,
'ERR:<message>' on any failure (exceptions are caught and stringified so they
don't trap back into UniBasic).
"""

from __future__ import annotations

import json
import os

from pdfrw import PdfReader, PdfWriter, PdfDict, PdfName, PdfString


# AcroForm field names used by the IRS fillable W-2 template shipped on
# irs.gov. If your template uses different names, adjust here — the JSON keys
# built by BP/W2.FILL are the left column.
FIELD_MAP = {
    "emp_ssn":          "f2_01",
    "emplr_ein":        "f2_02",
    "emplr_name":       "f2_03",
    "emplr_addr":       "f2_04",
    "emplr_csz":        "f2_05",
    "control_num":      "f2_06",
    "emp_name":         "f2_07",
    "emp_address":      "f2_08",
    "emp_csz":          "f2_09",
    "box1":             "f2_10",
    "box2":             "f2_11",
    "box3":             "f2_12",
    "box4":             "f2_13",
    "box5":             "f2_14",
    "box6":             "f2_15",
    "box7":             "f2_16",
    "box8":             "f2_17",
    "box10":            "f2_19",
    "box11":            "f2_20",
    "box12a_code":      "f2_21",
    "box12a_amt":       "f2_22",
    "box12b_code":      "f2_23",
    "box12b_amt":       "f2_24",
    "box12c_code":      "f2_25",
    "box12c_amt":       "f2_26",
    "box12d_code":      "f2_27",
    "box12d_amt":       "f2_28",
    "box14_1_label":    "f2_29",
    "box14_1_amt":      "f2_30",
    "box14_2_label":    "f2_31",
    "box14_2_amt":      "f2_32",
    "box14_3_label":    "f2_33",
    "box14_3_amt":      "f2_34",
    "box14_4_label":    "f2_35",
    "box14_4_amt":      "f2_36",
}

CHECKBOX_MAP = {
    "box13_statutory":  "c2_1",
    "box13_retirement": "c2_2",
    "box13_sick_pay":   "c2_3",
}


def _fmt(value):
    if value is None:
        return ""
    if isinstance(value, float):
        return f"{value:.2f}"
    if isinstance(value, int):
        return str(value)
    return str(value)


def _apply_fields(pdf, text_values, checkbox_values):
    for page in pdf.pages:
        annots = page.Annots or []
        for annot in annots:
            if annot.Subtype != PdfName("Widget") or annot.T is None:
                continue
            name = annot.T.to_unicode() if hasattr(annot.T, "to_unicode") else str(annot.T).strip("()")
            if name in text_values:
                annot.V = PdfString.encode(_fmt(text_values[name]))
                annot.AP = None
            elif name in checkbox_values:
                annot.V = PdfName("Yes") if checkbox_values[name] else PdfName("Off")
                annot.AS = annot.V


def fill_w2(data_json: str, template_pdf: str, output_pdf: str) -> str:
    try:
        data = json.loads(data_json) if isinstance(data_json, str) else dict(data_json)

        if not os.path.isfile(template_pdf):
            return f"ERR:template not found: {template_pdf}"

        text_values = {}
        for json_key, pdf_field in FIELD_MAP.items():
            if json_key in data:
                text_values[pdf_field] = data[json_key]

        checkbox_values = {}
        for json_key, pdf_field in CHECKBOX_MAP.items():
            if json_key in data:
                checkbox_values[pdf_field] = bool(data[json_key])

        pdf = PdfReader(template_pdf)
        if pdf.Root.AcroForm is None:
            return "ERR:template has no AcroForm (not a fillable PDF)"
        pdf.Root.AcroForm.update(PdfDict(NeedAppearances=PdfName("true")))

        _apply_fields(pdf, text_values, checkbox_values)

        out_dir = os.path.dirname(output_pdf) or "."
        os.makedirs(out_dir, exist_ok=True)
        PdfWriter().write(output_pdf, pdf)
        return "OK"
    except Exception as exc:
        return f"ERR:{exc.__class__.__name__}: {exc}"


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 4:
        print("usage: python3 w2_fill.py <data.json> <template.pdf> <output.pdf>", file=sys.stderr)
        sys.exit(2)
    with open(sys.argv[1], "r", encoding="utf-8") as fh:
        payload = fh.read()
    result = fill_w2(payload, sys.argv[2], sys.argv[3])
    print(result)
    sys.exit(0 if result == "OK" else 1)
