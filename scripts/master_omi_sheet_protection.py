"""OOXML-level worksheet protection without rewriting cell/formula payloads."""
from __future__ import annotations

import os
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


_PROTECTION = b'<sheetProtection sheet="1" objects="1" scenarios="1"/>'


def protect_xlsx_sheets(workbook_path: str | Path) -> dict:
    """Protect every worksheet XML part while preserving the existing worksheet payload.

    Insert sheetProtection after sheetData. This avoids a second openpyxl save,
    which could invalidate cached formula values or rewrite the locked canonical sheet.
    """
    path = Path(workbook_path)
    if not path.is_file() or path.stat().st_size == 0:
        raise FileNotFoundError(f"Workbook missing or empty: {path}")

    temp_path = path.with_name(path.name + ".protection-tmp")
    newly_protected = []
    already_protected = []
    with ZipFile(path, "r") as source:
        sheet_parts = sorted(
            name for name in source.namelist()
            if name.startswith("xl/worksheets/") and name.endswith(".xml")
        )
        if not sheet_parts:
            raise ValueError("Workbook contains no worksheet XML parts")

        replacements = {}
        for part in sheet_parts:
            payload = source.read(part)
            existing = re.search(rb"<sheetProtection\\b[^>]*>", payload)
            if existing:
                tag = existing.group(0)
                if re.search(rb'\\bsheet\\s*=\\s*"1"', tag):
                    already_protected.append(part)
                    continue
                if re.search(rb'\\bsheet\\s*=\\s*"[^"]*"', tag):
                    protected_tag = re.sub(rb'\\bsheet\\s*=\\s*"[^"]*"', b'sheet="1"', tag, count=1)
                else:
                    protected_tag = tag[:-1] + b' sheet="1">'
                replacements[part] = payload[:existing.start()] + protected_tag + payload[existing.end():]
                newly_protected.append(part)
                continue
            marker = b"</sheetData>"
            position = payload.find(marker)
            if position < 0:
                raise ValueError(f"Worksheet is missing sheetData: {part}")
            insert_at = position + len(marker)
            replacements[part] = payload[:insert_at] + _PROTECTION + payload[insert_at:]
            newly_protected.append(part)

        with ZipFile(temp_path, "w", ZIP_DEFLATED) as target:
            for info in source.infolist():
                data = replacements.get(info.filename)
                if data is None:
                    data = source.read(info.filename)
                target.writestr(info, data)

    os.replace(temp_path, path)
    return {
        "status": "PASS",
        "worksheet_parts": len(sheet_parts),
        "protected_parts": len(newly_protected) + len(already_protected),
        "newly_protected_parts": len(newly_protected),
        "already_protected_parts": len(already_protected),
        "parts": sheet_parts,
    }
