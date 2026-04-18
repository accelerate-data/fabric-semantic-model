# Time Intelligence DAX Patterns

Complete time intelligence pattern library. All examples assume a `Calendar` table with a `Date` column marked as the date table key.

## Prerequisites

The date table must:
1. Have a continuous date range (no gaps)
2. Have a column of `dateTime` data type marked with `isKey`
3. Cover the full range of dates in all fact tables
4. Be related to fact tables via date columns

## Standard Time-Related Calculations

### Year-to-Date (YTD)

```tmdl
/// Revenue accumulated from the start of the year to the current date
measure 'Revenue YTD' =
		TOTALYTD([Total Revenue], 'Calendar'[Date])
	formatString: $ #,##0.00
	displayFolder: Revenue\Time Intelligence
```

### Quarter-to-Date (QTD)

```tmdl
/// Revenue accumulated from the start of the quarter to the current date
measure 'Revenue QTD' =
		TOTALQTD([Total Revenue], 'Calendar'[Date])
	formatString: $ #,##0.00
	displayFolder: Revenue\Time Intelligence
```

### Month-to-Date (MTD)

```tmdl
/// Revenue accumulated from the start of the month to the current date
measure 'Revenue MTD' =
		TOTALMTD([Total Revenue], 'Calendar'[Date])
	formatString: $ #,##0.00
	displayFolder: Revenue\Time Intelligence
```

### Same Period Last Year

```tmdl
/// Revenue for the same period in the prior year
measure 'Revenue PY' =
		CALCULATE(
			[Total Revenue],
			SAMEPERIODLASTYEAR('Calendar'[Date])
		)
	formatString: $ #,##0.00
	displayFolder: Revenue\Time Intelligence
```

### Year-over-Year Change

```tmdl
/// Absolute change in revenue compared to the same period last year
measure 'Revenue YoY' =
		VAR CurrentPeriod = [Total Revenue]
		VAR PriorYear = [Revenue PY]
		RETURN
			IF(
				NOT ISBLANK(PriorYear),
				CurrentPeriod - PriorYear
			)
	formatString: $ #,##0.00
	displayFolder: Revenue\Time Intelligence
```

### Year-over-Year Percentage Change

```tmdl
/// Percentage change in revenue compared to the same period last year
measure 'Revenue YoY %' =
		VAR CurrentPeriod = [Total Revenue]
		VAR PriorYear = [Revenue PY]
		RETURN
			IF(
				NOT ISBLANK(PriorYear),
				DIVIDE(CurrentPeriod - PriorYear, PriorYear)
			)
	formatString: 0.00%
	displayFolder: Revenue\Time Intelligence
```

### YTD Prior Year

```tmdl
/// Year-to-date revenue for the prior year
measure 'Revenue PYTD' =
		CALCULATE(
			[Revenue YTD],
			SAMEPERIODLASTYEAR('Calendar'[Date])
		)
	formatString: $ #,##0.00
	displayFolder: Revenue\Time Intelligence
```

### YTD Year-over-Year %

```tmdl
/// Percentage change between current YTD and prior year YTD
measure 'Revenue YTD YoY %' =
		VAR CurrentYTD = [Revenue YTD]
		VAR PriorYTD = [Revenue PYTD]
		RETURN
			IF(
				NOT ISBLANK(PriorYTD),
				DIVIDE(CurrentYTD - PriorYTD, PriorYTD)
			)
	formatString: 0.00%
	displayFolder: Revenue\Time Intelligence
```

## Month-Related Calculations

### Previous Month

```tmdl
/// Revenue for the previous month
measure 'Revenue PM' =
		CALCULATE(
			[Total Revenue],
			DATEADD('Calendar'[Date], -1, MONTH)
		)
	formatString: $ #,##0.00
	displayFolder: Revenue\Time Intelligence
```

### Month-over-Month Change %

```tmdl
/// Percentage change from the previous month
measure 'Revenue MoM %' =
		VAR CurrentMonth = [Total Revenue]
		VAR PriorMonth = [Revenue PM]
		RETURN
			IF(
				NOT ISBLANK(PriorMonth),
				DIVIDE(CurrentMonth - PriorMonth, PriorMonth)
			)
	formatString: 0.00%
	displayFolder: Revenue\Time Intelligence
```

## Rolling / Moving Calculations

### Rolling 3-Month Average

```tmdl
/// Average monthly revenue over the last 3 months
measure 'Revenue 3M Avg' =
		AVERAGEX(
			DATESINPERIOD('Calendar'[Date], MAX('Calendar'[Date]), -3, MONTH),
			[Total Revenue]
		)
	formatString: $ #,##0.00
	displayFolder: Revenue\Time Intelligence
```

### Rolling 12-Month Total

```tmdl
/// Total revenue over the trailing 12 months
measure 'Revenue R12M' =
		CALCULATE(
			[Total Revenue],
			DATESINPERIOD('Calendar'[Date], MAX('Calendar'[Date]), -12, MONTH)
		)
	formatString: $ #,##0.00
	displayFolder: Revenue\Time Intelligence
```

## DATEADD for N-Period Shifts

### Generic Prior Period (parameterizable)

```tmdl
/// Revenue shifted by N months back
measure 'Revenue N Months Ago' =
		CALCULATE(
			[Total Revenue],
			DATEADD('Calendar'[Date], -[Month Offset], MONTH)
		)
	formatString: $ #,##0.00
	displayFolder: Revenue\Time Intelligence
```

## Fiscal Year Patterns

For non-calendar fiscal years, use the optional year-end parameter:

### Fiscal YTD (July fiscal year end)

```tmdl
/// Fiscal year-to-date revenue (July fiscal year end)
measure 'Revenue FYTD' =
		TOTALYTD([Total Revenue], 'Calendar'[Date], "6/30")
	formatString: $ #,##0.00
	displayFolder: Revenue\Fiscal
```

## Complete Time Intelligence Family Template

When generating time intelligence for a base measure, create this full set:

```
[Base Measure]           — The base calculation
[Base Measure] YTD       — Year-to-date
[Base Measure] QTD       — Quarter-to-date
[Base Measure] MTD       — Month-to-date
[Base Measure] PY        — Prior year same period
[Base Measure] YoY       — Year-over-year absolute change
[Base Measure] YoY %     — Year-over-year percentage change
[Base Measure] PYTD      — Prior year YTD
[Base Measure] YTD YoY % — YTD year-over-year percentage change
[Base Measure] PM        — Prior month
[Base Measure] MoM %     — Month-over-month percentage change
```

Group all in `displayFolder: {Base Category}\Time Intelligence`.
