import csv
import subprocess
import sys
import unittest
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory


SCRIPT = Path(__file__).resolve().parents[1] / "financial_csv_tool.py"


def run_tool(source, arguments):
    return subprocess.run(
        [sys.executable, str(SCRIPT), "-"] + arguments,
        input=source,
        text=True,
        capture_output=True,
    )


class TransformationTests(unittest.TestCase):
    def test_split_preserves_literal_space_delimiter(self):
        result = run_tool(
            "Name\naDA lovelace\n",
            ["--split", "from=Name", "to=First,Last", "delim= ", "format=First:title,Last:upper"],
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), ["Name,First,Last", "aDA lovelace,Ada,LOVELACE"])

    def test_group_sum_preserves_cents(self):
        result = run_tool(
            "Group,Amount\nx,100000000000000.00\nx,0.01\nx,-100000000000000.00\n",
            ["--group-by", "Group", "--group", "Total=Amount", "--group-collapse", "--keep", "Total"],
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), ["Total", "0.01"])

    def test_select_rows_before_filtering(self):
        result = run_tool(
            'Report\nGroup,Memo\n\nkeep,"first\nmemo"\nkeep,discard\nskip,third\nkeep,fourth\nTotal\n',
            ["--skip-lines-start", "1", "--skip-lines-end", "1", "--rows", "4", "--rows", "1,3", "--where", "Group=keep"],
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            list(csv.reader(StringIO(result.stdout))),
            [["Group", "Memo"], ["keep", "first\nmemo"], ["keep", "fourth"]],
        )

    def test_select_transformed_columns_in_template_order(self):
        with TemporaryDirectory() as directory:
            template = Path(directory) / "template.csv"
            template.write_text("Derived,Label,Amount,Missing\n")
            arguments = [
                "--template", str(template), "--rename", "Name=Label",
                "--coalesce", "Derived=literal:fixed", "--keep", "1,3-4",
            ]
            result = run_tool("Name,Amount\nx,1\n", arguments + ["--require", "1,3"])
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.splitlines(), ["Derived,Amount,Missing", "fixed,1,"])

            missing = run_tool("Name,Amount\nx,1\n", arguments + ["--require", "4"])
            self.assertEqual(missing.returncode, 1, missing.stderr)
            self.assertIn("blank required values: Missing=1", missing.stderr)
