import tempfile
import unittest
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from scripts.master_omi_ooxml import xlsx_sheet_part


TRANSITIONAL_MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
TRANSITIONAL_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
STRICT_MAIN = "http://purl.oclc.org/ooxml/spreadsheetml/main"
STRICT_REL = "http://purl.oclc.org/ooxml/officeDocument/relationships"
PACKAGE_REL = "http://schemas.openxmlformats.org/package/2006/relationships"


def make_workbook(path: Path, main_ns: str, office_rel_ns: str, target: str):
    workbook_xml = (
        f'<workbook xmlns="{main_ns}" xmlns:r="{office_rel_ns}">'
        '<sheets><sheet name="Market Intelligence" sheetId="3" r:id="rId3" />'
        '</sheets></workbook>'
    )
    relationships_xml = (
        f'<Relationships xmlns="{PACKAGE_REL}">'
        '<Relationship Id="rId3" Type="worksheet" '
        f'Target="{target}" />'
        '</Relationships>'
    )
    with ZipFile(path, "w", ZIP_DEFLATED) as archive:
        archive.writestr("xl/workbook.xml", workbook_xml)
        archive.writestr("xl/_rels/workbook.xml.rels", relationships_xml)
        archive.writestr("xl/worksheets/sheet3.xml", "<worksheet />")


class XlsxSheetPartTests(unittest.TestCase):
    def test_transitional_namespace_and_absolute_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "transitional.xlsx"
            make_workbook(
                path, TRANSITIONAL_MAIN, TRANSITIONAL_REL,
                "/xl/worksheets/sheet3.xml"
            )
            with ZipFile(path) as archive:
                self.assertEqual(
                    xlsx_sheet_part(archive, "Market Intelligence"),
                    "xl/worksheets/sheet3.xml",
                )

    def test_strict_namespace_and_relative_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "strict.xlsx"
            make_workbook(
                path, STRICT_MAIN, STRICT_REL,
                "worksheets/sheet3.xml"
            )
            with ZipFile(path) as archive:
                self.assertEqual(
                    xlsx_sheet_part(archive, "Market Intelligence"),
                    "xl/worksheets/sheet3.xml",
                )

    def test_missing_sheet_is_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "missing.xlsx"
            make_workbook(
                path, STRICT_MAIN, STRICT_REL,
                "worksheets/sheet3.xml"
            )
            with ZipFile(path) as archive:
                with self.assertRaisesRegex(
                    RuntimeError,
                    "MASTER_OMI_BLOCKED_SHEET_PART_NOT_FOUND=Not Present",
                ):
                    xlsx_sheet_part(archive, "Not Present")


if __name__ == "__main__":
    unittest.main()
