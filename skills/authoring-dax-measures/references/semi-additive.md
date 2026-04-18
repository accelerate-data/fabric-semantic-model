# Semi-Additive DAX Patterns

Semi-additive measures are values that should not be summed across time — they represent point-in-time snapshots like account balances, inventory levels, or headcount.

## Pattern 1: Last Non-Blank (Most Common)

Use when you want the last known value within the selected time period.

```tmdl
/// Closing inventory balance — last known value in the period
measure 'Inventory Balance' =
		CALCULATE(
			SUM('Inventory'[Quantity]),
			LASTNONBLANK('Calendar'[Date], CALCULATE(COUNTROWS('Inventory')))
		)
	formatString: #,##0
	displayFolder: Inventory
```

## Pattern 2: Closing Balance Month

Use for financial balances that are reported at month end.

```tmdl
/// Account balance at the end of the month
measure 'Closing Balance' =
		CALCULATE(
			SUM('GeneralLedger'[Balance]),
			CLOSINGBALANCEMONTH('Calendar'[Date])
		)
	formatString: $ #,##0.00
	displayFolder: Finance\Balances
```

## Pattern 3: Opening Balance

```tmdl
/// Account balance at the start of the month
measure 'Opening Balance' =
		CALCULATE(
			SUM('GeneralLedger'[Balance]),
			OPENINGBALANCEMONTH('Calendar'[Date])
		)
	formatString: $ #,##0.00
	displayFolder: Finance\Balances
```

## Pattern 4: Average Daily Balance

Common in banking for interest calculations.

```tmdl
/// Average daily balance across the selected period
measure 'Avg Daily Balance' =
		AVERAGEX(
			VALUES('Calendar'[Date]),
			CALCULATE(SUM('Accounts'[Balance]))
		)
	formatString: $ #,##0.00
	displayFolder: Finance\Balances
```

## Pattern 5: Headcount (Snapshot)

```tmdl
/// Active employee headcount as of the last date in the period
measure Headcount =
		CALCULATE(
			COUNTROWS('Employee'),
			LASTNONBLANK(
				'Calendar'[Date],
				CALCULATE(COUNTROWS('Employee'))
			),
			'Employee'[Is Active] = TRUE()
		)
	formatString: #,##0
	displayFolder: HR
```

## Pattern 6: Stock / Inventory with Movements

When you have both snapshot and movement data:

```tmdl
/// Opening stock + receipts - issues = closing stock
measure 'Closing Stock' =
		VAR OpeningStock =
			CALCULATE(
				[Inventory Balance],
				PREVIOUSMONTH('Calendar'[Date])
			)
		VAR Receipts =
			CALCULATE(
				SUM('StockMovements'[Quantity]),
				'StockMovements'[Movement Type] = "Receipt"
			)
		VAR Issues =
			CALCULATE(
				SUM('StockMovements'[Quantity]),
				'StockMovements'[Movement Type] = "Issue"
			)
		RETURN OpeningStock + Receipts - Issues
	formatString: #,##0
	displayFolder: Inventory
```

## Semi-Additive with Time Intelligence

Combine semi-additive with YoY comparison:

```tmdl
/// Closing balance for the same period last year
measure 'Closing Balance PY' =
		CALCULATE(
			[Closing Balance],
			SAMEPERIODLASTYEAR('Calendar'[Date])
		)
	formatString: $ #,##0.00
	displayFolder: Finance\Balances

/// Year-over-year change in closing balance
measure 'Closing Balance YoY' =
		VAR Current = [Closing Balance]
		VAR PY = [Closing Balance PY]
		RETURN
			IF(NOT ISBLANK(PY), Current - PY)
	formatString: $ #,##0.00
	displayFolder: Finance\Balances
```

## When to Use Each Pattern

| Scenario | Pattern | Function |
|----------|---------|----------|
| Account balance | Closing Balance | `CLOSINGBALANCEMONTH` |
| Inventory level | Last Non-Blank | `LASTNONBLANK` |
| Headcount | Last Non-Blank + filter | `LASTNONBLANK` + `CALCULATE` |
| Interest calculation | Average Daily | `AVERAGEX` + `VALUES` |
| Financial opening | Opening Balance | `OPENINGBALANCEMONTH` |
| Period change | Opening + Closing | Combine both |
