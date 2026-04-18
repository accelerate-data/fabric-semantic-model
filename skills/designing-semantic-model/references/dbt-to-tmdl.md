# dbt to TMDL Mapping Guide

Map dbt project artifacts to TMDL semantic model definitions.

## Source Files

| dbt Artifact | What to Extract | TMDL Target |
|-------------|----------------|-------------|
| `manifest.json` | Model names, columns, descriptions, tests | Tables, columns, descriptions |
| `schema.yml` / `_schema.yml` | Model/column descriptions, tests, constraints | Descriptions, relationships |
| `sources.yml` | Source definitions, freshness | Named expressions |
| Model SQL files (`.sql`) | Transformation logic, ref() dependencies | Partition expressions, lineage |
| `dbt_project.yml` | Project name, version | Database name |

## Model → Table Mapping

Each dbt model becomes a TMDL table. The mapping depends on the model's materialization and where it lands.

### dbt Model Types to TMDL

| dbt Model Config | TMDL Partition Mode | Notes |
|-----------------|-------------------|-------|
| `materialized: table` in Lakehouse | `mode: directLake` | Best option for Fabric |
| `materialized: view` in Warehouse | `mode: import` with SQL query | Views work but DirectLake is preferred |
| `materialized: incremental` | `mode: directLake` | The lakehouse table is incrementally updated by dbt |

### Example Mapping

**dbt schema.yml:**
```yaml
models:
  - name: fct_sales
    description: "Individual sales transactions"
    columns:
      - name: sales_id
        description: "Unique sale identifier"
        data_tests:
          - unique
          - not_null
      - name: product_id
        description: "FK to product dimension"
        data_tests:
          - relationships:
              to: ref('dim_product')
              field: product_id
      - name: amount
        description: "Sale amount in USD"
```

**Generated TMDL:**
```tmdl
/// Individual sales transactions
table Sales

	partition 'Sales-Partition' = entity
		mode: directLake
		source
			entityName: fct_sales
			schemaName: dbo
			expressionSource: DatabaseQuery

	/// Unique sale identifier
	column 'Sales ID'
		dataType: int64
		isHidden
		isKey
		sourceColumn: sales_id
		summarizeBy: none

	/// FK to product dimension
	column 'Product ID'
		dataType: int64
		isHidden
		sourceColumn: product_id
		summarizeBy: none

	/// Sale amount in USD
	column Amount
		dataType: decimal
		sourceColumn: amount
		summarizeBy: sum
```

## Column Name Transformation

dbt typically uses `snake_case`. TMDL convention is `PascalCase with spaces`.

| dbt Column | TMDL Column Name | TMDL sourceColumn |
|-----------|-----------------|-------------------|
| `order_date` | `Order Date` | `order_date` |
| `product_name` | `Product Name` | `product_name` |
| `customer_id` | `Customer ID` | `customer_id` |
| `total_amount` | `Total Amount` | `total_amount` |
| `is_active` | `Is Active` | `is_active` |

The `sourceColumn` always keeps the original dbt/database column name. The TMDL `column` name is the user-facing display name.

## dbt Data Type to TMDL Data Type

| dbt / SQL Type | TMDL dataType |
|---------------|--------------|
| `INTEGER`, `INT`, `BIGINT` | `int64` |
| `FLOAT`, `DOUBLE`, `REAL` | `double` |
| `DECIMAL`, `NUMERIC`, `MONEY` | `decimal` |
| `VARCHAR`, `TEXT`, `STRING`, `CHAR` | `string` |
| `DATE`, `DATETIME`, `TIMESTAMP` | `dateTime` |
| `BOOLEAN`, `BOOL`, `BIT` | `boolean` |
| `BINARY`, `VARBINARY` | `binary` |

## Relationship Extraction from dbt Tests

dbt `relationships` tests directly map to TMDL relationships:

**dbt test:**
```yaml
- name: product_id
  data_tests:
    - relationships:
        to: ref('dim_product')
        field: product_id
```

**TMDL relationship:**
```tmdl
relationship {guid}
	fromColumn: Sales.'Product ID'
	toColumn: Product.'Product ID'
```

### Rules:
1. The model with the `relationships` test is the **from** (many) side
2. The `to: ref('model')` is the **to** (one) side
3. The `field` is the join column on the referenced model
4. If `unique` test exists on the `to` column, confirm it's a valid one-side key

## dbt Metrics → TMDL Measures

If the dbt project uses the dbt metrics layer (semantic layer), map metrics to TMDL measures:

| dbt Metric Property | TMDL Equivalent |
|--------------------|----------------|
| `name` | Measure name |
| `description` | `///` description |
| `type: simple` (count) | `COUNTROWS('Table')` |
| `type: simple` (sum) | `SUM('Table'[Column])` |
| `type: simple` (average) | `AVERAGE('Table'[Column])` |
| `type: derived` | Combine referenced measures with DAX |
| `type: ratio` | `DIVIDE([Numerator], [Denominator])` |
| `filter` | Wrap in `CALCULATE(measure, filter)` |
| `window` | Use time intelligence DAX functions |

## Table Name Transformation

| dbt Convention | TMDL Convention | Example |
|---------------|----------------|---------|
| `fct_sales` | `Sales` | Drop prefix, PascalCase, singular |
| `dim_product` | `Product` | Drop prefix, PascalCase, singular |
| `stg_raw_orders` | Skip | Staging models should not be in the semantic model |
| `int_daily_revenue` | Skip or include | Intermediate models rarely belong in semantic models |
| `dim_date` | `Calendar` | Use `Calendar` or `Date` as conventional name |

### Which dbt models to include:
- **Include**: `mart_*`, `fct_*`, `dim_*` — final consumption-layer models
- **Exclude**: `stg_*`, `int_*`, `base_*` — transformation-layer models
- **Case by case**: `rpt_*` — report-specific models might be TMDL measures instead

## dbt Sources → TMDL Expressions

If the semantic model connects to the same source as dbt, map the dbt source to a TMDL named expression:

```tmdl
expression DatabaseQuery =
		let
			Source = Sql.Database("{lakehouse-sql-endpoint}", "{lakehouse-name}"),
			Navigation = Source{[Schema = "dbo"]}[Data]
		in
			Navigation
```

## Automation Workflow

1. **Read** the dbt project: `manifest.json` or `schema.yml` files
2. **Filter** to mart/fact/dim models only
3. **Transform** names: snake_case → PascalCase, drop prefixes
4. **Generate** TMDL table files with columns, types, descriptions
5. **Extract** relationships from dbt tests
6. **Generate** relationships.tmdl
7. **Create** starter measures from dbt metrics or numeric columns
8. **Generate** model.tmdl with refs and database.tmdl
9. **Run** `/validate` to check the output
