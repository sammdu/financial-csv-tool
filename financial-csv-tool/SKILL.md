---
name: financial-csv-tool
description: Filter, reshape, and group CSV data. Use for general CSV transformations or financial tasks such as splitting signed amounts and generating debit and credit lines.
---

# Financial CSV Tool

Run `uv run scripts/financial_csv_tool.py INPUT [flags]` from the skill directory.
Use `--help` for flag syntax and defaults. Supply source columns and output
layouts through flags. Confirm the accounting treatment when generating entries.

## Processing order

The tool applies these steps in order regardless of flag order.

1. Parse input using the delimiter, physical line skips, and cell trimming.
2. Select source records with `--rows`, then filter exact input values with `--where`.
3. Group original columns with `--group-by`, `--group`, and `--group-collapse`.
4. `--rename`
5. `--split`
6. `--map`
7. `--date`
8. Date-range filtering
9. `--coalesce`, then `--concat`
10. Entry layout with `--expand` and with grouping without `--group-collapse`
11. Column selection (`--template`, `--keep`, `--drop`) and `--require` checks

- Grouping uses original column names. If `--rename` changes a group key, expansion
  follows the new name.
- Later transforms use the renamed columns and fields from earlier steps. For
  example, a `--concat` source can be an output from `--date`.
- `--map "OUT=COL" "SOURCE=OUTPUT"` requires a mapping for every retained source
  value. Repeat the source-to-output pairs in the same flag.
- `--concat-sep "OUT=SEP"` sets the separator for the named output. The default is a
  space. Use `--concat-sep "OUT="` to join fields directly.
- Date-range filtering runs after grouping. Filter dates in a separate pass before
  grouping when totals must cover only the selected dates.

## Positional selection

- Positions start at 1. Use single numbers, inclusive ranges, or comma-separated lists.
- `--rows` counts parsed records after physical line skips and blank-row removal.
  Repeat the flag to select more records. Output retains source order.
- `--keep`, `--drop`, and `--require` accept exact column names and positions.
  Positions follow the template header when supplied and the transformed header
  otherwise. Use separate flags to mix names and position lists.
- `--keep` sets the output order. `--require` checks populated values even for columns
  omitted from the output.

## Group and expand

- Use `--group-by` to collect related rows and `--group` to calculate values with
  `--group-type`. Add `--group-collapse` to keep the first row with its group totals.
- Grouping without collapse or explicit expansion lays out the first row and
  continuation lines using the existing account, debit, and credit columns.
  `--expand-columns` supplies the shared columns for continuation lines.
- Use `--expand` rules of the form `AMOUNT_COL[,COL...]=ACCOUNT:side` to generate
  entry lines. With `--expand-by COL`, prefix each rule with `VALUE=` for specific
  values or `*=` for all values. Matching rules combine. Rows with zero or no
  matching amounts emit no lines. Add `--expand-negative-reverses` to swap debit
  and credit for negative amounts.

## Input and output

- `--skip-lines-start` and `--skip-lines-end` count physical preamble and trailer lines.
  Blank data rows are dropped automatically.
- Input `-` or omitted input reads standard input. Output goes to stdout unless `-o` is given.
- A file input without `-o` writes `<input stem>.transformed.csv` next to the input.
- Output uses the input delimiter.
- Retain the source columns needed for reconciliation. Use `--keep`, `--drop`, or
  `--template` when the output needs a specific header.

## Examples

Skip the preamble and footer in `evals/fixtures/wrapped_statement.csv` and split
`Amount`. The two records contain `125.40` in `Deposit` and `7.25` in `Withdrawal`.

```sh
uv run scripts/financial_csv_tool.py evals/fixtures/wrapped_statement.csv --skip-lines-start 2 --skip-lines-end 1 --date "Posting Date=Date" --split from=Amount to=Deposit,Withdrawal by=sign
```

Map `Charge` to a journal entry and emit matching debit and credit lines.

```sh
uv run scripts/financial_csv_tool.py activity.csv --where "Type=Charge" --map "Entry Type=Type" "Charge=Journal Entry" --expand-by Type --expand "Charge=Amount=Expense:debit" --expand "Charge=Amount=Payable:credit"
```

## Verification

Check which input rows were used and explain count changes from filtering, grouping,
or expansion. For financial CSVs, reconcile amount columns to the cent and report
excluded rows with their totals.
When producing journal entries, verify that debits and credits balance per entry.
