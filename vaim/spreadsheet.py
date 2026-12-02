from io import BytesIO
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile

from defusedxml.common import DefusedXmlException
from openpyxl import load_workbook
from openpyxl.utils.exceptions import InvalidFileException

PREVIEW_ROWS = 100
PREVIEW_COLUMNS = 30
PREVIEW_CELL_LENGTH = 500


class SpreadsheetError(ValueError):
    pass


def cell_text(value):
    value = "" if value is None else str(value)
    return value[:PREVIEW_CELL_LENGTH] + "…" if len(value) > PREVIEW_CELL_LENGTH else value


def read_sheet(data, sheet_index):
    try:
        with BytesIO(data) as stream:
            workbook = load_workbook(stream, read_only=True, data_only=True, keep_links=False)
            try:
                sheets = [sheet for sheet in workbook.worksheets if sheet.sheet_state == "visible"]
                names = [sheet.title for sheet in sheets]
                if not 0 <= sheet_index < len(sheets):
                    return names, []
                sheet = sheets[sheet_index]
                cells = sheet.iter_rows(
                    max_row=min(sheet.max_row or PREVIEW_ROWS, PREVIEW_ROWS),
                    max_col=min(sheet.max_column or PREVIEW_COLUMNS, PREVIEW_COLUMNS),
                    values_only=True,
                )
                rows = [[cell_text(value) for value in row] for row in cells]
                return names, rows
            finally:
                workbook.close()
    except (BadZipFile, ParseError, DefusedXmlException, InvalidFileException, IndexError,
            KeyError, OSError, TypeError, ValueError) as exc:
        raise SpreadsheetError from exc
