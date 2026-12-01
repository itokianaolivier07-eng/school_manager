"""Lecture et écriture des formats tabulaires utilisés par l'application."""
import csv
import os
import re
from datetime import date, datetime
from pathlib import Path

from app.core.exceptions import ValidationError

SUPPORTED_EXTENSIONS = {".csv", ".xlsx", ".xls", ".ods"}
_FORMULA_PREFIX = ("=", "@", "\t", "\r")
_NUMBERISH = re.compile(r"^[+-]?[\d][\d\s().\-]*$")


def _text(value):
    if value is None:
        return ""
    if isinstance(value, (date, datetime)):
        return value.date().isoformat() if isinstance(value, datetime) else value.isoformat()
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value).strip()


def csv_safe(value) -> str:
    text = "" if value is None else str(value)
    if text[:1] in _FORMULA_PREFIX or (
            text[:1] in ("+", "-") and not _NUMBERISH.match(text)):
        return "'" + text
    return text


def _read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as file:
        sample = file.read(8192)
        file.seek(0)
        try:
            delimiter = csv.Sniffer().sniff(sample, delimiters=",;").delimiter
        except csv.Error:
            delimiter = ";" if sample.count(";") > sample.count(",") else ","
        return [[_text(value) for value in row] for row in csv.reader(file, delimiter=delimiter)]


def _read_xlsx(path):
    from openpyxl import load_workbook

    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        sheet = workbook.active
        return [[_text(value) for value in row] for row in sheet.iter_rows(values_only=True)]
    finally:
        workbook.close()


def _read_xls(path):
    import xlrd

    workbook = xlrd.open_workbook(path, on_demand=True)
    try:
        sheet = workbook.sheet_by_index(0)
        rows = []
        for row_index in range(sheet.nrows):
            values = []
            for cell in sheet.row(row_index):
                if cell.ctype == xlrd.XL_CELL_DATE:
                    value = xlrd.xldate.xldate_as_datetime(cell.value, workbook.datemode)
                elif cell.ctype in (xlrd.XL_CELL_EMPTY, xlrd.XL_CELL_BLANK):
                    value = ""
                else:
                    value = cell.value
                values.append(_text(value))
            rows.append(values)
        return rows
    finally:
        workbook.release_resources()


def _read_ods(path):
    from odf.opendocument import load
    from odf.table import Table, TableCell, TableRow
    from odf.teletype import extractText

    document = load(path)
    tables = document.spreadsheet.getElementsByType(Table)
    if not tables:
        return []
    rows = []
    for row in tables[0].getElementsByType(TableRow):
        values = []
        for cell in row.getElementsByType(TableCell):
            repeated = int(cell.getAttribute("numbercolumnsrepeated") or 1)
            kind = cell.getAttribute("valuetype")
            value = (cell.getAttribute("datevalue") if kind == "date" else
                     cell.getAttribute("value") if kind in ("float", "currency", "percentage") else
                     cell.getAttribute("booleanvalue") if kind == "boolean" else
                     extractText(cell))
            values.extend([_text(value)] * min(repeated, 1000))
        rows.append(values)
    return rows


def read_table(path):
    extension = Path(path).suffix.lower()
    readers = {".csv": _read_csv, ".xlsx": _read_xlsx, ".xls": _read_xls, ".ods": _read_ods}
    reader = readers.get(extension)
    if reader is None:
        raise ValidationError("Format non pris en charge. Utilisez CSV, XLSX, XLS ou ODS.")
    rows = reader(path)
    return rows[0] if rows else [], rows[1:] if rows else []


def _safe(value):
    return csv_safe(value) if isinstance(value, str) else value


def _export_csv(path, headers, rows):
    with open(path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file, delimiter=";")
        writer.writerow([_safe(value) for value in headers])
        writer.writerows([_safe(value) for value in row] for row in rows)


def _export_xlsx(path, headers, rows):
    from openpyxl import Workbook

    workbook = Workbook(write_only=True)
    sheet = workbook.create_sheet("Données")
    sheet.append([_safe(value) for value in headers])
    for row in rows:
        sheet.append([_safe(value) for value in row])
    workbook.save(path)


def _export_xls(path, headers, rows):
    import xlwt

    workbook = xlwt.Workbook()
    sheet = workbook.add_sheet("Données")
    for column, value in enumerate(headers):
        sheet.write(0, column, _safe(value))
    for row_index, row in enumerate(rows, start=1):
        if row_index >= 65536:
            raise ValidationError("Le format XLS est limité à 65 535 lignes de données.")
        for column, value in enumerate(row):
            sheet.write(row_index, column, _safe(value))
    workbook.save(path)


def _export_ods(path, headers, rows):
    from odf.opendocument import OpenDocumentSpreadsheet
    from odf.table import Table, TableCell, TableRow
    from odf.text import P

    document = OpenDocumentSpreadsheet()
    sheet = Table(name="Données")

    def add_row(values):
        table_row = TableRow()
        for value in values:
            cell = TableCell(valuetype="string")
            cell.addElement(P(text=str(_safe(value) if value is not None else "")))
            table_row.addElement(cell)
        sheet.addElement(table_row)

    add_row(headers)
    for row in rows:
        add_row(row)
    document.spreadsheet.addElement(sheet)
    document.save(path)


def write_table(path, headers, rows):
    path = Path(path)
    extension = path.suffix.lower()
    writers = {
        ".csv": _export_csv,
        ".xlsx": _export_xlsx,
        ".xls": _export_xls,
        ".ods": _export_ods,
    }
    writer = writers.get(extension)
    if writer is None:
        raise ValidationError("Format non pris en charge. Utilisez CSV, XLSX, XLS ou ODS.")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        if hasattr(os, "fchmod"):
            os.fchmod(fd, 0o600)
        else:
            os.chmod(path, 0o600)
    finally:
        os.close(fd)
    writer(path, headers, rows)
