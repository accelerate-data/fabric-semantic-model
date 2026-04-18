# Star Schema Patterns

Common star schema patterns for different business domains and data sources.

## Universal Patterns

### Date/Calendar Dimension (Required)

Every semantic model needs a date dimension. Generate it as a calculated table or import from a dedicated date table.

**TMDL Pattern:**

```tmdl
/// Master calendar table for time intelligence calculations
table Calendar

	partition Calendar-Partition = m
		mode: import
		source =
			let
				StartDate = #date(2020, 1, 1),
				EndDate = #date(2030, 12, 31),
				DateList = List.Dates(StartDate, Duration.Days(EndDate - StartDate) + 1, #duration(1,0,0,0)),
				ToTable = Table.FromList(DateList, Splitter.SplitByNothing(), {"Date"}, null, ExtraValues.Error),
				ChangedType = Table.TransformColumnTypes(ToTable, {{"Date", type date}})
			in
				ChangedType

	column Date
		dataType: dateTime
		isKey
		sourceColumn: Date
		summarizeBy: none
		dataCategory: Date

	column Year
		dataType: int64
		sourceColumn: Year
		summarizeBy: none

	column 'Month Number'
		dataType: int64
		isHidden
		sourceColumn: MonthNumber
		summarizeBy: none

	column Month
		dataType: string
		sourceColumn: Month
		sortByColumn: 'Month Number'
		summarizeBy: none

	column Quarter
		dataType: string
		sourceColumn: Quarter
		summarizeBy: none

	column 'Day of Week'
		dataType: string
		sourceColumn: DayOfWeek
		summarizeBy: none

	column 'Is Weekend'
		dataType: boolean
		sourceColumn: IsWeekend
		summarizeBy: none

	hierarchy 'Date Hierarchy'

		level Year
			column: Year

		level Quarter
			column: Quarter

		level Month
			column: Month

		level Date
			column: Date
```

### Junk Dimension

Combine low-cardinality flags/indicators into a single dimension instead of separate tables:

```tmdl
/// Combines order status flags into a single dimension
table 'Order Status'

	column 'Status Key'
		dataType: int64
		isHidden
		isKey
		sourceColumn: StatusKey
		summarizeBy: none

	column 'Payment Status'
		dataType: string
		sourceColumn: PaymentStatus
		summarizeBy: none

	column 'Fulfillment Status'
		dataType: string
		sourceColumn: FulfillmentStatus
		summarizeBy: none

	column 'Is Returned'
		dataType: boolean
		sourceColumn: IsReturned
		summarizeBy: none
```

## Retail / E-Commerce

**Fact tables:** `Sales`, `Inventory`, `Returns`
**Dimensions:** `Product`, `Store`, `Customer`, `Calendar`, `Promotion`

Key relationships:
- Sales → Product (Product Key)
- Sales → Store (Store Key)
- Sales → Customer (Customer Key)
- Sales → Calendar (Order Date, Ship Date as role-playing)
- Sales → Promotion (Promotion Key)
- Inventory → Product, Store, Calendar (snapshot date)

## Finance / Accounting

**Fact tables:** `GeneralLedger`, `Budget`, `Forecast`
**Dimensions:** `Account`, `CostCenter`, `Calendar`, `Entity`, `Scenario`

Key patterns:
- Account dimension with parent-child hierarchy (chart of accounts)
- Scenario dimension to switch between Actual/Budget/Forecast
- Semi-additive measures for balance sheet (use LASTNONBLANK or CLOSINGBALANCEMONTH)
- Multi-currency with exchange rate fact table

## SaaS / Product Analytics

**Fact tables:** `Events`, `Subscriptions`, `Usage`
**Dimensions:** `User`, `Product`, `Plan`, `Calendar`

Key patterns:
- New vs returning user tracking
- MRR/ARR calculations
- Cohort analysis
- Feature usage aggregation

## Healthcare

**Fact tables:** `Encounters`, `Claims`, `Procedures`
**Dimensions:** `Patient`, `Provider`, `Facility`, `Diagnosis`, `Calendar`

Key patterns:
- Many-to-many relationships via bridge tables (patient-diagnosis)
- Length of stay calculations (events in progress pattern)
- Readmission rate measures

## Manufacturing / Supply Chain

**Fact tables:** `Production`, `Shipments`, `QualityInspections`
**Dimensions:** `Product`, `Facility`, `Supplier`, `Calendar`

Key patterns:
- Inventory snapshots (semi-additive)
- Lead time calculations
- Defect rate measures
- On-time delivery %

## General Design Rules

1. **Grain first**: Define the grain of each fact table before adding columns. One row = one transaction/event/snapshot.
2. **Surrogate keys**: Use integer surrogate keys for relationships, not natural/business keys.
3. **Degenerate dimensions**: Transaction numbers, invoice IDs stay in the fact table — no separate dimension needed.
4. **Late-arriving dimensions**: Plan for unknown members (-1 key) to handle facts that arrive before their dimensions.
5. **Slowly changing dimensions**: For Type 2 SCD, add `Valid From`, `Valid To`, `Is Current` columns to the dimension. Only relate the fact to the current record unless historical tracking is needed.
6. **Bridge tables**: Use for many-to-many relationships. Keep the bridge table hidden and create measures that handle the fan-out correctly.
