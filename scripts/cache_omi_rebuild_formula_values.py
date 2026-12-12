#!/usr/bin/env python3
"""Populate OMI REBUILD formula result caches without changing formulas or source sheets."""
from __future__ import annotations

import argparse
import json
import os
import re
import tempfile
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

from scripts.master_omi_ooxml import xlsx_sheet_part

MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
Q = lambda name: f"{{{MAIN}}}{name}"
FORMULA_RE = re.compile(
    r"""^IFERROR\(INDEX\('Market Intelligence CURRENT'!\$([A-Z]+):\$([A-Z]+),MATCH\(\$A(\d+),'Market Intelligence CURRENT'!\$([A-Z]+):\$([A-Z]+),0\)\),"N/A"\)$"""
)
CELL_RE = re.compile(r'<c\b(?P<attrs>[^>]*)>(?P<body>.*?)</c>', re.S)
VALUE_RE = re.compile(r'<v(?:\s[^>]*)?>(.*?)</v>|<v\s*/>', re.S)


def _col_number(letters: str) -> int:
    result = 0
    for char in letters:
        result = result * 26 + ord(char.upper()) - 64
    return result


def _col_letters(number: int) -> str:
    result = ""
    while number:
        number, remainder = divmod(number - 1, 26)
        result = chr(65 + remainder) + result
    return result


def _shared_strings(archive: ZipFile) -> list[str]:
    if "xl/sharedStrings.xml" not in archive.namelist():
        return []
    root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
    return [
        "".join(node.text or "" for node in item.findall(f".//{Q('t')}"))
        for item in root.findall(Q("si"))
    ]


def _read_value(cell: ET.Element | None, shared: list[str]) -> tuple[str, str | None]:
    if cell is None:
        return "n", None
    kind = cell.attrib.get("t", "n")
    if kind == "inlineStr":
        inline = cell.find(Q("is"))
        value = "" if inline is None else "".join(
            node.text or "" for node in inline.findall(f".//{Q('t')}")
        )
        return "str", value
    value_node = cell.find(Q("v"))
    raw = None if value_node is None else value_node.text
    if kind == "s":
        if raw is None:
            raise ValueError("MASTER_OMI_BLOCKED_SHARED_STRING_INDEX_MISSING")
        return "str", shared[int(raw)]
    if kind in ("str", "e"):
        return kind, raw
    if kind == "b":
        return "b", raw or "0"
    if kind == "n":
        return "n", raw
    raise ValueError(f"MASTER_OMI_BLOCKED_UNSUPPORTED_SOURCE_CELL_TYPE={kind}")


def _cell_map(row: ET.Element) -> dict[int, ET.Element]:
    result = {}
    for cell in row.findall(Q("c")):
        match = re.match(r"([A-Z]+)\d+$", cell.attrib.get("r", ""))
        if match:
            result[_col_number(match.group(1))] = cell
    return result


def _cache_value(source_cell: ET.Element | None, shared: list[str]) -> tuple[str, str]:
    kind, value = _read_value(source_cell, shared)
    if kind == "e":
        return "str", "N/A"
    if value is None or value == "":
        # Excel INDEX over a genuinely empty source cell returns numeric zero.
        return "n", "0"
    if kind == "b":
        return "b", "1" if value in ("1", "true", "TRUE") else "0"
    if kind == "n":
        return "n", value
    return "str", value


def populate_formula_caches(workbook_path: str | Path) -> dict[str, object]:
    path = Path(workbook_path)
    if not path.is_file() or path.stat().st_size == 0:
        raise FileNotFoundError(path)

    with ZipFile(path, "r") as archive:
        source_part = xlsx_sheet_part(archive, "Market Intelligence CURRENT")
        rebuild_part = xlsx_sheet_part(archive, "OMI REBUILD")
        shared = _shared_strings(archive)
        source_xml = archive.read(source_part)
        rebuild_xml = archive.read(rebuild_part)

    source_root = ET.fromstring(source_xml)
    source_rows = source_root.findall(f".//{Q('sheetData')}/{Q('row')}")
    if not source_rows:
        raise ValueError("MASTER_OMI_BLOCKED_CURRENT_MI_EMPTY")

    header_cells = _cell_map(source_rows[0])
    id_column = None
    for col, cell in header_cells.items():
        kind, value = _read_value(cell, shared)
        if kind == "str" and value == "Fixture ID":
            id_column = col
            break
    if id_column is None:
        raise ValueError("MASTER_OMI_BLOCKED_CURRENT_MI_FIXTURE_ID_HEADER_MISSING")

    source_by_id: dict[str, dict[int, ET.Element]] = {}
    for row in source_rows[1:]:
        cells = _cell_map(row)
        kind, fixture_id = _read_value(cells.get(id_column), shared)
        fixture_id = str(fixture_id or "").strip()
        if not fixture_id:
            raise ValueError("MASTER_OMI_BLOCKED_CURRENT_MI_FIXTURE_ID_BLANK")
        if fixture_id in source_by_id:
            raise ValueError(f"MASTER_OMI_BLOCKED_CURRENT_MI_DUPLICATE_FIXTURE_ID={fixture_id}")
        source_by_id[fixture_id] = cells

    rebuild_root = ET.fromstring(rebuild_xml)
    rebuild_rows = rebuild_root.findall(f".//{Q('sheetData')}/{Q('row')}")
    cache_by_ref: dict[str, tuple[str, str]] = {}
    for row in rebuild_rows[1:]:
        row_number = int(row.attrib.get("r", "0"))
        cells = _cell_map(row)
        kind, fixture_id = _read_value(cells.get(1), shared)
        fixture_id = str(fixture_id or "").strip()
        if not fixture_id or fixture_id not in source_by_id:
            raise ValueError(f"MASTER_OMI_BLOCKED_REBUILD_FIXTURE_ID_NOT_IN_CURRENT_MI={fixture_id}")
        for cell in row.findall(Q("c")):
            formula_node = cell.find(Q("f"))
            if formula_node is None:
                continue
            formula = formula_node.text or ""
            match = FORMULA_RE.fullmatch(formula)
            if not match:
                raise ValueError(f"MASTER_OMI_BLOCKED_REBUILD_FORMULA_PATTERN={cell.attrib.get('r')}:{formula}")
            source_col_a, source_col_b, formula_row, id_col_a, id_col_b = match.groups()
            if source_col_a != source_col_b or id_col_a != id_col_b:
                raise ValueError(f"MASTER_OMI_BLOCKED_REBUILD_FORMULA_RANGE_MISMATCH={cell.attrib.get('r')}")
            if int(formula_row) != row_number or _col_number(id_col_a) != id_column:
                raise ValueError(f"MASTER_OMI_BLOCKED_REBUILD_FORMULA_ID_REFERENCE_MISMATCH={cell.attrib.get('r')}")
            source_cell = source_by_id[fixture_id].get(_col_number(source_col_a))
            cache_by_ref[cell.attrib["r"]] = _cache_value(source_cell, shared)

    if not cache_by_ref:
        raise ValueError("MASTER_OMI_BLOCKED_REBUILD_FORMULAS_NOT_FOUND")

    patched_count = 0

    def patch_cell(match: re.Match[str]) -> str:
        nonlocal patched_count
        attrs = match.group("attrs")
        body = match.group("body")
        ref_match = re.search(r'\br="([^"]+)"', attrs)
        if not ref_match:
            return match.group(0)
        ref = ref_match.group(1)
        if ref not in cache_by_ref:
            return match.group(0)
        if "<f" not in body:
            raise ValueError(f"MASTER_OMI_BLOCKED_REBUILD_CACHE_TARGET_NOT_FORMULA={ref}")
        kind, value = cache_by_ref[ref]
        attrs = re.sub(r'\s+t="[^"]*"', "", attrs)
        attrs += f' t="{kind}"'
        encoded = escape(value)
        new_body, count = VALUE_RE.subn(lambda _: f"<v>{encoded}</v>", body, count=1)
        if count == 0:
            new_body = body + f"<v>{encoded}</v>"
        patched_count += 1
        return f"<c{attrs}>{new_body}</c>"

    patched_xml, _ = CELL_RE.subn(patch_cell, rebuild_xml.decode("utf-8"))
    if patched_count != len(cache_by_ref):
        raise ValueError(
            f"MASTER_OMI_BLOCKED_REBUILD_CACHE_PATCH_COUNT expected={len(cache_by_ref)} actual={patched_count}"
        )

    fd, temp_name = tempfile.mkstemp(prefix=path.stem + ".cache.", suffix=".xlsx", dir=path.parent)
    os.close(fd)
    temp_path = Path(temp_name)
    try:
        with ZipFile(path, "r") as source_archive, ZipFile(temp_path, "w") as target_archive:
            for info in source_archive.infolist():
                data = source_archive.read(info.filename)
                if info.filename == rebuild_part:
                    data = patched_xml.encode("utf-8")
                target_archive.writestr(info, data)
        with ZipFile(temp_path, "r") as check_archive:
            check_xml = ET.fromstring(check_archive.read(rebuild_part))
            formula_count = 0
            cache_count = 0
            for cell in check_xml.findall(f".//{Q('sheetData')}/{Q('row')}/{Q('c')}"):
                if cell.find(Q("f")) is not None:
                    formula_count += 1
                    value_node = cell.find(Q("v"))
                    if value_node is not None and value_node.text is not None:
                        cache_count += 1
            if formula_count != len(cache_by_ref) or cache_count != formula_count:
                raise ValueError(
                    f"MASTER_OMI_BLOCKED_REBUILD_CACHE_VALIDATION formulas={formula_count} cached={cache_count} expected={len(cache_by_ref)}"
                )
        os.replace(temp_path, path)
    finally:
        if temp_path.exists():
            temp_path.unlink()

    return {
        "status": "PASS",
        "source_fixture_ids": len(source_by_id),
        "source_fixture_id_column": _col_letters(id_column),
        "formula_cells": len(cache_by_ref),
        "cached_formula_values": patched_count,
        "source_sheet_part": source_part,
        "rebuild_sheet_part": rebuild_part,
        "protected_source_sheet_modified": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("workbook", type=Path)
    args = parser.parse_args()
    print(json.dumps(populate_formula_caches(args.workbook), indent=2))


if __name__ == "__main__":
    main()
