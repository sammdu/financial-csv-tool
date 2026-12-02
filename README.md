# Financial CSV Tool

[`financial_csv_tool.py`](financial-csv-tool/scripts/financial_csv_tool.py) reshapes
CSV files, including transaction records and statements from banks, credit cards,
and vendors. Every transformation is supplied through command-line options.

- Skip report headers and footers to keep the data rows.
- Rename, split, join, fill, keep, or drop columns.
- Select rows by position, exact values, or dates.
- Summarize rows by group or expand amounts into debit and credit lines.
- Match a template header and require values in selected columns.

## Usage

Run with Python 3.12 or later. [Install uv](https://docs.astral.sh/uv/getting-started/installation/).

```sh
uv run financial_csv_tool.py INPUT [flags]
```

Pass a CSV file path as `INPUT`. Use `-o FILE` to name the output. By default,
the tool writes `<input stem>.transformed.csv` beside the source.

Try skipping the first two lines and the footer of `wrapped_statement.csv`.

```sh
uv run financial_csv_tool.py financial-csv-tool/evals/fixtures/wrapped_statement.csv --skip-lines-start 2 --skip-lines-end 1 -o statement.csv
```

Run `uv run financial_csv_tool.py --help` for all options.

## Select rows and columns

Keep rows 1 through 3, then filter for `Status=Active`. Write columns 1 and 3
to `active.csv`.

```sh
uv run financial_csv_tool.py items.csv --rows 1-3 --where "Status=Active" --keep 1,3 -o active.csv
```

Column positions refer to the final header, including a `--template` header.
Exact column names take precedence. Use separate flags to mix names and
positions, such as `--drop Notes --drop 3`.

## Transform columns

Split `Name` at a space and format the new `First` and `Last` columns.

```sh
uv run financial_csv_tool.py contacts.csv --split from=Name to=First,Last delim=" " format=First:title,Last:upper
```

## Group and expand rows

- `--group-by` chooses the column whose values group rows. Use `--group` to
  summarize numbers in each group.
- `--expand-by` chooses the column whose values select `--expand` rules.
  Omit `--expand-by` to apply every rule to every row.

Sum `Value` by `Category` and keep one row per group.

```sh
uv run financial_csv_tool.py items.csv --group-by Category --group "Total=Value" --group-collapse
```

Turn rows with `Type=Charge` into debit and credit lines.

```sh
uv run financial_csv_tool.py activity.csv --expand-by Type --expand "Charge=Amount=Expense:debit" --expand "Charge=Amount=Payable:credit"
```

## Agent skills

Install the [`financial-csv-tool` folder](financial-csv-tool/) in your agent's
skills directory. Give the agent the CSV path, desired output layout, and
relevant filters or grouping rules. The skill documents
[transform order and reconciliation](financial-csv-tool/SKILL.md).

[Project source on GitHub](https://github.com/sammdu/financial-csv-tool).
