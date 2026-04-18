# Parent-Child Hierarchy DAX Patterns

Handle ragged/unbalanced hierarchies like chart of accounts, organizational structures, and product category trees.

## The Problem

Parent-child hierarchies have variable depth and are stored as self-referencing tables (each row has a ParentKey pointing to another row in the same table). DAX requires flattened hierarchies for optimal performance.

## Pattern 1: Flatten with PATH Functions

### Step 1: Add Calculated Columns to the Hierarchy Table

```tmdl
table Account

	/// The full path from root to this node
	column Path = PATH('Account'[Account Key], 'Account'[Parent Key])
		dataType: string
		isHidden
		summarizeBy: none

	/// Depth of this node in the hierarchy
	column Depth = PATHLENGTH('Account'[Path])
		dataType: int64
		isHidden
		summarizeBy: none

	/// Level 1 ancestor (root)
	column 'Level 1' =
			VAR LevelKey = PATHITEM('Account'[Path], 1, INTEGER)
			RETURN LOOKUPVALUE('Account'[Account Name], 'Account'[Account Key], LevelKey)
		dataType: string
		summarizeBy: none

	/// Level 2 ancestor
	column 'Level 2' =
			VAR LevelKey = PATHITEM('Account'[Path], 2, INTEGER)
			RETURN
				IF(
					NOT ISBLANK(LevelKey),
					LOOKUPVALUE('Account'[Account Name], 'Account'[Account Key], LevelKey)
				)
		dataType: string
		summarizeBy: none

	/// Level 3 ancestor
	column 'Level 3' =
			VAR LevelKey = PATHITEM('Account'[Path], 3, INTEGER)
			RETURN
				IF(
					NOT ISBLANK(LevelKey),
					LOOKUPVALUE('Account'[Account Name], 'Account'[Account Key], LevelKey)
				)
		dataType: string
		summarizeBy: none

	/// Level 4 (leaf or near-leaf)
	column 'Level 4' =
			VAR LevelKey = PATHITEM('Account'[Path], 4, INTEGER)
			RETURN
				IF(
					NOT ISBLANK(LevelKey),
					LOOKUPVALUE('Account'[Account Name], 'Account'[Account Key], LevelKey)
				)
		dataType: string
		summarizeBy: none

	/// Whether this node is a leaf (no children)
	column 'Is Leaf' =
			VAR CurrentKey = 'Account'[Account Key]
			RETURN
				ISEMPTY(FILTER('Account', 'Account'[Parent Key] = CurrentKey))
		dataType: boolean
		isHidden
		summarizeBy: none
```

### Step 2: Create the Hierarchy

```tmdl
	hierarchy 'Account Hierarchy'

		level 'Level 1'
			column: 'Level 1'

		level 'Level 2'
			column: 'Level 2'

		level 'Level 3'
			column: 'Level 3'

		level 'Level 4'
			column: 'Level 4'
```

## Pattern 2: Aggregate with PATHCONTAINS

Roll up values to any level in the hierarchy:

```tmdl
/// Amount that includes all descendant accounts
measure 'Total Amount (Hierarchy)' =
		SUMX(
			FILTER(
				ALL('Account'),
				PATHCONTAINS('Account'[Path], SELECTEDVALUE('Account'[Account Key]))
			),
			[Amount]
		)
	formatString: $ #,##0.00
	displayFolder: Finance
```

## Pattern 3: Chart of Accounts (Sign Convention)

Accounting hierarchies need sign flipping (debits vs credits):

```tmdl
table Account

	/// Sign multiplier: +1 for debit-normal, -1 for credit-normal
	column 'Sign Multiplier' =
			SWITCH(
				'Account'[Account Type],
				"Asset", 1,
				"Expense", 1,
				"Liability", -1,
				"Equity", -1,
				"Revenue", -1,
				1
			)
		dataType: int64
		isHidden
		summarizeBy: none
```

```tmdl
/// Balance with correct sign convention applied
measure Balance =
		SUMX(
			'GeneralLedger',
			'GeneralLedger'[Amount] * RELATED('Account'[Sign Multiplier])
		)
	formatString: $ #,##0.00
	displayFolder: Finance
```

## Pattern 4: Organizational Hierarchy

```tmdl
table Employee

	column 'Manager Path' = PATH('Employee'[Employee ID], 'Employee'[Manager ID])
		dataType: string
		isHidden
		summarizeBy: none

	/// Count of direct and indirect reports
	column 'Total Reports' =
			VAR EmpID = 'Employee'[Employee ID]
			RETURN
				COUNTROWS(
					FILTER(
						ALL('Employee'),
						PATHCONTAINS('Employee'[Manager Path], EmpID)
					)
				) - 1
		dataType: int64
		summarizeBy: none
```

## Performance Notes

1. **Calculated columns required**: PATH functions must be in calculated columns, not measures. This means they're computed at refresh time.
2. **Max depth**: Determine the maximum depth of the hierarchy and create that many Level columns. Common depths: Chart of Accounts (4-6), Org Chart (5-8), Product Categories (3-4).
3. **DirectLake limitation**: Calculated columns are not supported in DirectLake mode. For DirectLake models, flatten the hierarchy in the lakehouse/warehouse using dbt or SQL views before importing.
