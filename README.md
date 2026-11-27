# Data Cleaner

[Português](README.pt-BR.md)

A small Streamlit application to inspect CSV quality and prepare a separate cleaned copy. It helps users understand missing cells and duplicate rows before choosing changes; it never writes to the source file.


![Data Cleaner dashboard](assets/dashboard.jpg)

## Features

- CSV upload or fictional sample, with delimiter and encoding selection.
- Before/after row, column, missing-cell and duplicate counts; column-level missing counts.
- Optional whitespace trimming, empty-to-missing conversion, duplicate removal and unique normalized column names.
- Explicit numeric/date conversion; a whole column remains unchanged if any nonempty value fails conversion.
- Optional removal of rows with missing selected fields or median filling of numeric fields.
- Preview and download of cleaned CSV and JSON quality report.

## Setup and run on Windows

Install Python 3.12 or newer from python.org, then in PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local address printed by Streamlit. Run tests with `.\.venv\Scripts\python.exe -m pytest`.

## Example

Select the fictional sample, choose whitespace trimming and duplicate removal, then inspect the original and cleaned tabs and download the results. The sample starts with 5 rows, 2 blank cells and 1 duplicate; trimming and duplicate removal leave 4 rows.

## Structure

`app.py` contains the interface; `src/processing.py` contains import, quality and cleaning logic; `data/` contains fictional input; `tests/` holds automated checks; `docs/LEARNING_GUIDE.md` explains the code in Portuguese.

## Limitations

CSV is loaded into memory. The first row is treated as headers; CSV has no native types. Blank strings count as missing in the report; median filling requires conversion to numeric first and either empty-to-missing or numeric conversion. Numbers use a decimal point, without locale-specific thousands separators. Dates use day-first parsing and ambiguous formats should be inspected. CSV output cannot preserve native data types. Spreadsheet applications may interpret cells beginning with `=`, `+`, `-` or `@` as formulas: inspect untrusted exports before opening them there. No automatic semantic correction is attempted. CSV headers may be renamed by pandas when duplicated on import.

## Future work

Column-specific missing-value policies, configurable date formats and larger-file streaming.

## License

No license has been selected. All rights are reserved until the author chooses one. Do not assume permission to reuse or redistribute.
