"""Namespace-tolerant OOXML worksheet relationship resolution.

Excel workbooks may use either Transitional or Strict OOXML namespaces.
Resolve worksheet parts by local XML names so namespace URI differences do
not prevent locating a named sheet. Targets are resolved relative to
xl/workbook.xml and checked against the actual ZIP members.
"""
from __future__ import annotations

import posixpath
from zipfile import ZipFile
from xml.etree import ElementTree as ET


def _local_name(qualified_name: str) -> str:
    """Return an XML element/attribute local name independent of namespace."""
    return qualified_name.rsplit("}", 1)[-1]


def _attribute_by_local_name(element: ET.Element, wanted: str) -> str | None:
    for key, value in element.attrib.items():
        if _local_name(key) == wanted:
            return value
    return None


def xlsx_sheet_part(archive: ZipFile, sheet_name: str) -> str:
    """Return the ZIP member for a named workbook sheet.

    Supports Transitional and Strict spreadsheet/office-document namespaces,
    absolute package targets (/xl/...), and normal workbook-relative targets
    (worksheets/sheetN.xml). The returned member is guaranteed to exist.
    """
    workbook_root = ET.fromstring(archive.read("xl/workbook.xml"))
    relationships_root = ET.fromstring(
        archive.read("xl/_rels/workbook.xml.rels")
    )

    relationships: dict[str, str] = {}
    for relation in relationships_root.iter():
        if _local_name(relation.tag) != "Relationship":
            continue
        relation_id = _attribute_by_local_name(relation, "Id")
        target = _attribute_by_local_name(relation, "Target")
        if relation_id and target:
            relationships[relation_id] = target

    members = set(archive.namelist())
    for sheet in workbook_root.iter():
        if _local_name(sheet.tag) != "sheet":
            continue
        if _attribute_by_local_name(sheet, "name") != sheet_name:
            continue

        relation_id = _attribute_by_local_name(sheet, "id")
        if not relation_id or relation_id not in relationships:
            raise RuntimeError(
                f"MASTER_OMI_BLOCKED_SHEET_RELATIONSHIP_MISSING={sheet_name}"
            )

        target = relationships[relation_id].replace("\\", "/")
        if target.startswith("/"):
            part = target.lstrip("/")
        elif target.startswith("xl/"):
            # Accept package-root paths used by some workbook generators.
            part = target
        else:
            part = posixpath.normpath(posixpath.join("xl", target))

        if part == ".." or part.startswith("../") or part not in members:
            raise RuntimeError(
                f"MASTER_OMI_BLOCKED_SHEET_PART_TARGET_MISSING={sheet_name}:{part}"
            )
        return part

    raise RuntimeError(f"MASTER_OMI_BLOCKED_SHEET_PART_NOT_FOUND={sheet_name}")
