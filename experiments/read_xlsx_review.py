"""Read an .xlsx workbook using only Python's standard library."""

from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


NS = {"a": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
REL_NS = {"r": "http://schemas.openxmlformats.org/package/2006/relationships"}
DOC_REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


def column_number(cell_reference: str) -> int:
    letters = re.match(r"[A-Z]+", cell_reference).group(0)
    value = 0
    for letter in letters:
        value = value * 26 + ord(letter) - ord("A") + 1
    return value


def read_workbook(
    path: Path,
    selected_sheet: str | None = None,
    start_row: int = 1,
    end_row: int | None = None,
) -> None:
    with zipfile.ZipFile(path) as archive:
        shared_strings = []
        if "xl/sharedStrings.xml" in archive.namelist():
            shared_root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
            shared_strings = [
                "".join(node.text or "" for node in item.findall(".//a:t", NS))
                for item in shared_root.findall("a:si", NS)
            ]

        workbook = ET.fromstring(archive.read("xl/workbook.xml"))
        relationships = ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
        targets = {
            relationship.get("Id"): relationship.get("Target")
            for relationship in relationships.findall("r:Relationship", REL_NS)
        }

        for sheet in workbook.findall(".//a:sheet", NS):
            name = sheet.get("name")
            if selected_sheet is not None and name != selected_sheet:
                continue
            target = targets[sheet.get(DOC_REL)].lstrip("/")
            if not target.startswith("xl/"):
                target = f"xl/{target}"
            sheet_root = ET.fromstring(archive.read(target))

            print(f"\n=== SHEET: {name} ===")
            for row in sheet_root.findall(".//a:sheetData/a:row", NS):
                row_number = int(row.get("r"))
                if row_number < start_row or (end_row is not None and row_number > end_row):
                    continue
                values: dict[int, str] = {}
                for cell in row.findall("a:c", NS):
                    ref = cell.get("r")
                    cell_type = cell.get("t")
                    value_node = cell.find("a:v", NS)
                    inline_nodes = cell.findall(".//a:is/a:t", NS)

                    if cell_type == "s" and value_node is not None:
                        value = shared_strings[int(value_node.text)]
                    elif cell_type == "inlineStr":
                        value = "".join(node.text or "" for node in inline_nodes)
                    elif value_node is not None:
                        value = value_node.text or ""
                    else:
                        value = ""

                    values[column_number(ref)] = value.replace("\n", " ").strip()

                if values:
                    max_column = max(values)
                    ordered = [values.get(index, "") for index in range(1, max_column + 1)]
                    if any(ordered):
                        print(f"{row_number}\t" + "\t".join(ordered))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sheet_name = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != "*" else None
    row_start = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    row_end = int(sys.argv[4]) if len(sys.argv) > 4 else None
    read_workbook(Path(sys.argv[1]), sheet_name, row_start, row_end)
