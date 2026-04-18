# Common KPIs and Business Measure Patterns

## Cumulative / Running Total

```tmdl
/// Running total of revenue across the selected time period
measure 'Revenue Running Total' =
		CALCULATE(
			[Total Revenue],
			FILTER(
				ALL('Calendar'[Date]),
				'Calendar'[Date] <= MAX('Calendar'[Date])
			)
		)
	formatString: $ #,##0.00
	displayFolder: Revenue
```

### Cumulative within Year (resets each year)

```tmdl
/// Cumulative revenue that resets at the start of each year
measure 'Revenue Cumulative (Annual)' =
		CALCULATE(
			[Total Revenue],
			FILTER(
				ALL('Calendar'),
				'Calendar'[Date] <= MAX('Calendar'[Date])
					&& 'Calendar'[Year] = MAX('Calendar'[Year])
			)
		)
	formatString: $ #,##0.00
	displayFolder: Revenue
```

## Ranking

### Simple Rank

```tmdl
/// Rank of the current product by revenue (1 = highest)
measure 'Revenue Rank' =
		IF(
			NOT ISBLANK([Total Revenue]),
			RANKX(
				ALL('Product'),
				[Total Revenue],
				,
				DESC,
				DENSE
			)
		)
	formatString: #,##0
	displayFolder: Rankings
```

### Dynamic Top N

```tmdl
/// Shows revenue only for the top 10 products, blanks the rest
measure 'Revenue Top 10' =
		IF([Revenue Rank] <= 10, [Total Revenue])
	formatString: $ #,##0.00
	displayFolder: Rankings
```

## ABC Classification

Classify items by their cumulative contribution to total.

```tmdl
/// Classifies products as A (top 70%), B (next 20%), C (bottom 10%)
measure 'ABC Class' =
		VAR CurrentRevenue = [Total Revenue]
		VAR TotalAllProducts =
			CALCULATE([Total Revenue], ALL('Product'))
		VAR CumulativeShare =
			DIVIDE(
				CALCULATE(
					[Total Revenue],
					FILTER(
						ALL('Product'),
						[Total Revenue] >= CurrentRevenue
					)
				),
				TotalAllProducts
			)
		RETURN
			IF(
				NOT ISBLANK(CurrentRevenue),
				SWITCH(
					TRUE(),
					CumulativeShare <= 0.7, "A",
					CumulativeShare <= 0.9, "B",
					"C"
				)
			)
	formatString: 0
	displayFolder: Classifications
```

## New and Returning Customers

```tmdl
/// Date of each customer's first purchase
measure 'Customer First Purchase' =
		CALCULATE(
			MIN('Sales'[Order Date]),
			ALLEXCEPT('Sales', 'Customer')
		)
	formatString: 0
	displayFolder: Customers

/// Count of customers making their first purchase in the selected period
measure 'New Customers' =
		VAR CurrentPeriodStart = MIN('Calendar'[Date])
		RETURN
			CALCULATE(
				DISTINCTCOUNT('Sales'[Customer Key]),
				FILTER(
					ALL('Sales'),
					'Sales'[Order Date] >= CurrentPeriodStart
						&& CALCULATE(
							MIN('Sales'[Order Date]),
							ALLEXCEPT('Sales', 'Sales'[Customer Key])
						) >= CurrentPeriodStart
				)
			)
	formatString: #,##0
	displayFolder: Customers

/// Count of customers who purchased before and again in the selected period
measure 'Returning Customers' =
		VAR CurrentPeriodStart = MIN('Calendar'[Date])
		RETURN
			CALCULATE(
				DISTINCTCOUNT('Sales'[Customer Key]),
				FILTER(
					ALL('Sales'),
					'Sales'[Order Date] >= CurrentPeriodStart
						&& CALCULATE(
							MIN('Sales'[Order Date]),
							ALLEXCEPT('Sales', 'Sales'[Customer Key])
						) < CurrentPeriodStart
				)
			)
	formatString: #,##0
	displayFolder: Customers
```

## Dynamic Segmentation

Create segments based on measure values:

```tmdl
/// Groups customers into spending tiers based on total revenue
measure 'Customer Segment' =
		VAR CustomerRevenue = [Total Revenue]
		RETURN
			SWITCH(
				TRUE(),
				ISBLANK(CustomerRevenue), BLANK(),
				CustomerRevenue >= 10000, "Platinum",
				CustomerRevenue >= 5000, "Gold",
				CustomerRevenue >= 1000, "Silver",
				"Bronze"
			)
	formatString: 0
	displayFolder: Classifications
```

## Budget / Actual Comparison

```tmdl
/// Actual revenue
measure 'Actual Revenue' = SUM('Sales'[Amount])
	formatString: $ #,##0.00
	displayFolder: Budget

/// Budgeted revenue
measure 'Budget Revenue' = SUM('Budget'[Amount])
	formatString: $ #,##0.00
	displayFolder: Budget

/// Variance: Actual minus Budget
measure 'Revenue Variance' =
		[Actual Revenue] - [Budget Revenue]
	formatString: $ #,##0.00
	displayFolder: Budget

/// Variance as a percentage of budget
measure 'Revenue Variance %' =
		DIVIDE([Revenue Variance], [Budget Revenue])
	formatString: 0.00%
	displayFolder: Budget

/// Budget attainment: Actual as % of Budget
measure 'Budget Attainment' =
		DIVIDE([Actual Revenue], [Budget Revenue])
	formatString: 0.00%
	displayFolder: Budget
```

## Currency Conversion

```tmdl
/// Revenue converted to the reporting currency using daily exchange rates
measure 'Revenue (Reporting Currency)' =
		SUMX(
			'Sales',
			'Sales'[Amount] *
			LOOKUPVALUE(
				'ExchangeRates'[Rate],
				'ExchangeRates'[Currency Code], RELATED('Currency'[Currency Code]),
				'ExchangeRates'[Date], 'Sales'[Order Date]
			)
		)
	formatString: $ #,##0.00
	displayFolder: Revenue\Multi-Currency
```

## Ratios and Margins

```tmdl
/// Gross margin percentage
measure 'Gross Margin %' =
		DIVIDE([Total Revenue] - [Total Cost], [Total Revenue])
	formatString: 0.00%
	displayFolder: Margins

/// Average order value
measure 'Avg Order Value' =
		DIVIDE([Total Revenue], DISTINCTCOUNT('Sales'[Order ID]))
	formatString: $ #,##0.00
	displayFolder: Revenue

/// Revenue per customer
measure 'Revenue per Customer' =
		DIVIDE([Total Revenue], DISTINCTCOUNT('Sales'[Customer Key]))
	formatString: $ #,##0.00
	displayFolder: Revenue

/// Conversion rate
measure 'Conversion Rate' =
		DIVIDE(
			DISTINCTCOUNT('Sales'[Customer Key]),
			DISTINCTCOUNT('Leads'[Lead ID])
		)
	formatString: 0.00%
	displayFolder: Sales Metrics
```

## Events in Progress

For tracking active events (e.g., open support tickets, active subscriptions):

```tmdl
/// Count of subscriptions active on each date
measure 'Active Subscriptions' =
		CALCULATE(
			COUNTROWS('Subscription'),
			FILTER(
				'Subscription',
				'Subscription'[Start Date] <= MAX('Calendar'[Date])
					&& (
						ISBLANK('Subscription'[End Date])
						|| 'Subscription'[End Date] >= MIN('Calendar'[Date])
					)
			)
		)
	formatString: #,##0
	displayFolder: Subscriptions
```

## Distinct Count across Related Tables

```tmdl
/// Count of distinct products sold (across the Sales fact)
measure 'Products Sold' =
		DISTINCTCOUNT('Sales'[Product Key])
	formatString: #,##0
	displayFolder: Product Metrics

/// Count of distinct customers with purchases
measure 'Active Customers' =
		DISTINCTCOUNT('Sales'[Customer Key])
	formatString: #,##0
	displayFolder: Customer Metrics
```
