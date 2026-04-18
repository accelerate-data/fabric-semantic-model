# Fabric Semantic Model

Plugin repository for Microsoft Fabric semantic model skills used by Claude Code and Codex.

This repository is a single plugin source repo, not a marketplace repo.

- Claude and Codex marketplaces should point to this repo as the plugin source.
- The canonical skill content lives in [`skills/`](./skills).

## Skills

- `designing-semantic-model` — design Microsoft Fabric semantic models and scaffold TMDL from dbt-first project context.
- `authoring-dax-measures` — author DAX measures for Fabric and Power BI semantic models using TMDL syntax.
- `validating-semantic-model` — validate TMDL semantic models for structure, relationships, measures, naming, performance, and dbt alignment.

## Layout

```text
.
├── .claude-plugin/plugin.json      # Claude plugin manifest
├── .codex-plugin/plugin.json       # Codex plugin manifest
├── skills/
│   ├── authoring-dax-measures/
│   ├── designing-semantic-model/
│   └── validating-semantic-model/
├── tests/evals/
│   ├── packages/                   # One eval package per skill
│   ├── prompts/                    # Eval prompts
│   ├── assertions/                 # Shared assertion helpers
│   └── scripts/                   # Eval runner scripts
└── README.md
```

## Use In Claude

Install through a Claude plugin marketplace pointing to this repo, or symlink locally:

```bash
mkdir -p ~/.claude/skills

ln -s /absolute/path/to/fabric-semantic-model/skills/designing-semantic-model \
  ~/.claude/skills/designing-semantic-model
```

Enable the pre-commit hook:

```bash
git config core.hooksPath .githooks
chmod +x .githooks/pre-commit
```

## Use In Codex

Install through a Codex plugin marketplace pointing to this repo, or symlink locally:

```bash
mkdir -p ~/.codex/skills

ln -s /absolute/path/to/fabric-semantic-model/skills/designing-semantic-model \
  ~/.codex/skills/designing-semantic-model
```

## Eval Harness

Promptfoo evals live under [`tests/evals/`](./tests/evals).

```bash
cd tests/evals
npm install
npm run eval
```

Individual skill suite:

```bash
cd tests/evals
npm run eval:designing-semantic-model
```

## Development Notes

- Keep all skill directories under `skills/`.
- Keep skill assets, references, and scripts inside the owning skill directory.
- Avoid cross-repo relative paths — a plugin install is expected to be self-contained.
- Bump the version in `.claude-plugin/plugin.json` with every PR (enforced by CI).
