# Fabric Semantic Model Plugin

Build, validate, and manage Microsoft Fabric semantic models using TMDL with AI-assisted DAX authoring and model design.

## Overview

This plugin provides Claude Code with the knowledge and tools to create production-quality Fabric semantic models. All skills follow a **dbt-first** approach: they scan the working directory for a dbt project and use it as the primary source for table schemas, column metadata, descriptions, and relationships. The Power BI remote MCP is available as a fallback when no dbt project exists.

## Components

### MCP Servers

| Server | Purpose | Setup |
|--------|---------|-------|
| **powerbi-remote** | Query schemas, generate and execute DAX, retrieve model definitions — works on any OS via HTTP | Remote endpoint at `https://api.fabric.microsoft.com/v1/mcp/powerbi` — requires Power BI admin to enable the MCP tenant setting |
| **fabric-mcp** | Fabric API docs, item schemas, best-practice context (offline, no live connection) | `npx @microsoft/fabric-mcp@latest` (requires Node.js) |

### Skills

| Skill | Triggers | Content |
|-------|----------|---------|
| **designing-semantic-model** | "design a Fabric semantic model", "create TMDL", "scaffold a model", "dbt to TMDL" | dbt-first scaffolding: reads dbt schema YAML from the branch, maps mart-layer models to TMDL tables, generates DirectLake partitions, relationships, and starter measures |
| **authoring-dax-measures** | "write DAX measure", "time intelligence", "YTD", "semi-additive", "parent-child", "ranking" | Reads dbt context for column metadata, then generates DAX measures using best-practice patterns: time intelligence, semi-additive, parent-child, rankings, segmentation, budget/actual, currency conversion |
| **validating-semantic-model** | "validate my model", "check my TMDL", "review my Fabric model", "lint TMDL" | 40+ validation checks across structure, relationships, measures, columns, naming, performance, RLS, plus dbt alignment checks (drift detection, missing columns, type mismatches) |

## Setup

### Prerequisites

1. **dbt project in the branch** (primary input):
   - Standard dbt project layout with `dbt_project.yml`, `models/` directory
   - Schema YAML files under `models/marts/` (or equivalent) with column descriptions and tests
   - Skills auto-detect `fct_*` and `dim_*` models, skip `stg_*` and `int_*`

2. **Power BI Remote MCP Server** (optional, fallback):
   - HTTP endpoint — works on macOS, Linux, Windows
   - Your Power BI admin must enable tenant setting: *"Users can use the Power BI Model Context Protocol server endpoint (preview)"*
   - You need Build permissions on the target semantic model

3. **Fabric MCP Server** (optional, for API context):
   - Requires Node.js LTS
   - Runs automatically via `npx @microsoft/fabric-mcp@latest`

## Usage

All skills trigger automatically from natural language, or can be invoked directly:

- "Create a Fabric semantic model from my dbt project" → triggers **designing-semantic-model**
- "Add YTD measures for Total Revenue" → triggers **authoring-dax-measures**
- "Validate my TMDL model against dbt" → triggers **validating-semantic-model**

## License

MIT
