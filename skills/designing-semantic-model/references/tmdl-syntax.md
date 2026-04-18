# TMDL Syntax Reference

Complete syntax reference for every TMDL object type.

## Database

```tmdl
database 'Adventure Works'
	compatibilityLevel: 1567
```

The `compatibilityLevel` should be 1567 or higher for Fabric semantic models.

## Model

```tmdl
model Model
	culture: en-US
	defaultPowerBIDataSourceVersion: powerBI_V3

ref table Calendar
ref table Customer
ref table Product
ref table Sales
```

The `ref` declarations control table ordering in the model. List dimensions before facts for logical grouping.

## Tables

### Import/DirectLake Table

```tmdl
/// Stores individual sales transactions with amounts and quantities
table Sales
	lineageTag: {guid}

	partition 'Sales-Partition' = entity
		mode: directLake
		source
			entityName: sales
			schemaName: dbo
			expressionSource: DatabaseQuery

	/// Unique identifier for each sale
	column 'Sales Key'
		dataType: int64
		isHidden
		isKey
		sourceColumn: SalesKey
		summarizeBy: none

	/// Reference to the product sold
	column 'Product Key'
		dataType: int64
		isHidden
		sourceColumn: ProductKey
		summarizeBy: none

	/// Date when the sale occurred
	column 'Order Date'
		dataType: dateTime
		sourceColumn: OrderDate
		summarizeBy: none

	/// Quantity of items sold
	column Quantity
		dataType: int64
		sourceColumn: Quantity
		summarizeBy: sum

	/// Unit price of the product
	column 'Unit Price'
		dataType: decimal
		sourceColumn: UnitPrice
		summarizeBy: none

	/// Revenue from this transaction
	column Amount
		dataType: decimal
		sourceColumn: Amount
		summarizeBy: sum

	/// Total revenue across all sales
	measure 'Total Revenue' = SUM(Sales[Amount])
		formatString: $ #,##0.00
		displayFolder: Revenue

	/// Total number of items sold
	measure 'Total Quantity' = SUM(Sales[Quantity])
		formatString: #,##0
		displayFolder: Volume
```

### Calculated Table

```tmdl
table 'Date Lookup' = CALENDAR(DATE(2020,1,1), DATE(2030,12,31))

	column [Date]
		dataType: dateTime
		isKey
		summarizeBy: none
```

### M Partition (Import Mode)

```tmdl
table Product

	partition 'Product-Partition' = m
		mode: import
		source =
			let
				Source = Sql.Database("server", "database"),
				dbo_Product = Source{[Schema="dbo",Item="Product"]}[Data]
			in
				dbo_Product
```

## Columns

### Standard Column Properties

```tmdl
column 'Column Name'
	dataType: string          # string, int64, double, dateTime, decimal, boolean
	sourceColumn: SourceCol   # Source column name in the partition query
	isHidden                  # Hide from report authors (boolean shortcut)
	isKey                     # Mark as primary key
	isNullable: false         # Disallow nulls
	summarizeBy: none         # none, sum, min, max, count, average
	sortByColumn: 'Sort Col'  # Sort this column by another column
	displayFolder: Attributes # Group in display folder
	dataCategory: Country     # Semantic category hint
```

### Common Data Categories

`Address`, `City`, `Continent`, `Country`, `County`, `Image`, `ImageUrl`, `Latitude`, `Longitude`, `Organization`, `Place`, `PostalCode`, `Product`, `StateOrProvince`, `WebUrl`

### Calculated Column

```tmdl
column 'Full Name' = [First Name] & " " & [Last Name]
	dataType: string
	summarizeBy: none
```

## Measures

### Simple Measure

```tmdl
/// Total revenue from all sales transactions
measure 'Total Revenue' = SUM(Sales[Amount])
	formatString: $ #,##0.00
	displayFolder: Revenue
```

### Complex Measure with VAR/RETURN

```tmdl
/// Year-over-year revenue growth percentage
measure 'Revenue YoY %' =
		VAR CurrentYear = [Total Revenue]
		VAR PriorYear = CALCULATE([Total Revenue], SAMEPERIODLASTYEAR('Calendar'[Date]))
		VAR Result =
			IF(
				NOT ISBLANK(PriorYear),
				DIVIDE(CurrentYear - PriorYear, PriorYear)
			)
		RETURN Result
	formatString: 0.00%
	displayFolder: Revenue\Time Intelligence
```

### KPI

```tmdl
measure 'Revenue Target' = [Total Revenue] * 1.1
	formatString: $ #,##0.00

kpi 'Revenue KPI'
	targetExpression = [Revenue Target]
	statusExpression =
		VAR x = DIVIDE([Total Revenue], [Revenue Target])
		RETURN
			IF(x < 0.8, -1, IF(x < 1, 0, 1))
```

## Relationships

```tmdl
/// Sales to Product relationship
relationship {generate-a-guid}
	fromColumn: Sales.'Product Key'
	toColumn: Product.'Product Key'

/// Sales to Calendar (order date) - active
relationship {generate-a-guid}
	fromColumn: Sales.'Order Date'
	toColumn: Calendar.Date

/// Sales to Calendar (ship date) - inactive role-playing
relationship {generate-a-guid}
	fromColumn: Sales.'Ship Date'
	toColumn: Calendar.Date
	isActive: false
	crossFilteringBehavior: oneDirection
```

### Relationship Properties

```tmdl
relationship {guid}
	fromColumn: FactTable.'FK Column'
	toColumn: DimTable.'PK Column'
	fromCardinality: many                # many (default), one
	toCardinality: one                   # one (default), many
	crossFilteringBehavior: oneDirection  # oneDirection (default), bothDirections, automatic
	isActive: true                       # true (default), false
	securityFilteringBehavior: oneDirection
	joinOnDateBehavior: datePartOnly     # for date relationships
```

## Roles (Row-Level Security)

```tmdl
/// Restricts data to the user's assigned region
role 'Regional Manager'
	modelPermission: read

	tablePermission Store = 'Store'[Region] = USERPRINCIPALNAME()
```

### Multiple Table Permissions

```tmdl
role 'Department Head'
	modelPermission: read

	tablePermission Employee = 'Employee'[Department] = "Engineering"
	tablePermission Budget = 'Budget'[Department] = "Engineering"
```

## Perspectives

```tmdl
perspective 'Executive Summary'

	perspectiveTable Sales
		perspectiveMeasure 'Total Revenue'
		perspectiveMeasure 'Revenue YoY %'

	perspectiveTable Customer
		perspectiveColumn 'Customer Name'
		perspectiveColumn Region

	perspectiveTable Calendar
		perspectiveColumn Date
		perspectiveColumn Year
		perspectiveColumn Month
```

## Expressions (Shared/Named)

```tmdl
expression DatabaseQuery =
		let
			Source = Sql.Database("myserver.database.fabric.microsoft.com", "my-lakehouse"),
			Navigation = Source{[Schema = "dbo"]}[Data]
		in
			Navigation
	lineageTag: {guid}

/// Server parameter
expression Server = "myserver.database.fabric.microsoft.com" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]
```

## Calculation Groups

```tmdl
table 'Time Calculation'
	calculationGroup

	column 'Time Calculation'
		dataType: string
		isHidden
		sourceColumn: Name
		sortByColumn: Ordinal
		summarizeBy: none

	column Ordinal
		dataType: int64
		isHidden
		sourceColumn: Ordinal
		summarizeBy: none

	calculationItem Current = SELECTEDMEASURE()
		ordinal: 0

	calculationItem YTD = TOTALYTD(SELECTEDMEASURE(), 'Calendar'[Date])
		ordinal: 1

	calculationItem PY =
			CALCULATE(
				SELECTEDMEASURE(),
				SAMEPERIODLASTYEAR('Calendar'[Date])
			)
		ordinal: 2

	calculationItem 'YoY %' =
			VAR CurrentValue = SELECTEDMEASURE()
			VAR PYValue = CALCULATE(SELECTEDMEASURE(), SAMEPERIODLASTYEAR('Calendar'[Date]))
			RETURN DIVIDE(CurrentValue - PYValue, PYValue)
		formatStringDefinition = "0.00%"
		ordinal: 3
```

## Hierarchies

```tmdl
table Product

	hierarchy 'Product Hierarchy'

		level Category
			column: Category

		level Subcategory
			column: Subcategory

		level 'Product Name'
			column: 'Product Name'
```

## Cultures (Translations)

```tmdl
culture en-US
	linguisticMetadata =
		{
			"Version": "1.0.0",
			"Language": "en-US"
		}
```

## Annotations

```tmdl
table Sales
	annotation PBI_NavigationStepName = Navigation
	annotation TabularEditor_TableGroup = Facts
```
