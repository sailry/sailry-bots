# Sailry Bots

Official Bot catalog for [Sailry](https://sailry.dev).

Each Bot package in `bots/<id>/` defines a scene-agnostic specialist persona (`bot.json`, localized `PROMPT.<locale>.md` instructions, and declarative `skills/<slug>/SKILL.md` playbooks). The catalog builder validates every package and compiles a single static manifest at `dist/catalog.json`, published to `https://sailry.dev/bots/catalog.json`.

## Included Bots

| ID | Category | Avatar | Optional Private Skill |
| :--- | :--- | :--- | :--- |
| `general-assistant` | `general` | `ow-bear-panda` | — |
| `fullstack-engineer` | `development` | `ow-fox-orange` | — |
| `frontend-engineer` | `development` | `ow-cat-tabby` | `frontend-design-craft` |
| `backend-engineer` | `development` | `ow-bear-polar` | `sql-and-migration-safety` |
| `bug-hunter` | `development` | `ow-hedgehog-cinnamon` | `systematic-debugging` |
| `code-reviewer` | `review` | `ow-dog-husky` | `high-signal-code-review` |
| `tech-architect` | `review` | `ow-owl-barn` | — |
| `security-auditor` | `review` | `ow-ferret-sable` | `security-boundary-audit` |
| `ui-designer` | `design` | `ow-cat-siamese` | `ui-design-craft` |
| `product-manager` | `design` | `ow-dog-shiba` | `spec-grill-and-criteria` |
| `qa-engineer` | `automation` | `ow-beaver-american` | `targeted-test-design` |
| `ops-triage` | `automation` | `ow-penguin-emperor` | `incident-and-feedback-triage` |
| `researcher-writer` | `research` | `ow-deer-fawn` | — |

## Repository Structure

```text
sailry-bots/
├── schema/bot.schema.json          # JSON Schema for bots/<id>/bot.json
├── bots/<id>/
│   ├── bot.json                    # Metadata, avatar, category, tags, locales
│   ├── PROMPT.zh-CN.md             # Chinese L3 persona prompt (<= 32 KiB)
│   ├── PROMPT.en.md                # English L3 persona prompt (<= 32 KiB)
│   └── skills/<slug>/
│       └── SKILL.md                # Declarative skill with YAML frontmatter (<= 64 KiB)
├── scripts/
│   ├── build_catalog.py            # Validator and dist/catalog.json generator
│   └── test_catalog.py             # Unit tests for schema, safety, and determinism
└── .github/workflows/publish.yml   # CI validation and GitHub Pages publication
```

## Authoring Rules

1. **L3 scene-agnostic prompts**: `PROMPT.<locale>.md` defines who the Bot is, how it reasons, its quality bar, and how it structures answers. Do not hardcode specific runtime tool names or assume a chatroom versus a local repository environment—runtime context and tool routing are supplied by Sailry Harness and product modules.
2. **Strictly declarative skills**: Everything under `skills/` must be UTF-8 plain text (`<= 64 KiB` per file). Symlinks, binary files, and executable script extensions (`.sh`, `.py`, `.exe`, `.bat`, `.ps1`, etc.) are rejected at build time.
3. **Bilingual parity**: Every Bot must ship both `zh-CN` and `en` metadata in `bot.json` along with matching `PROMPT.zh-CN.md` and `PROMPT.en.md` files.
4. **Deterministic digests**: `build_catalog.py` computes a canonical SHA-256 `digest` over each Bot's metadata, prompts, and skills so clients can verify integrity and detect updates reliably.

## Local Validation and Build

```bash
# Validate all bots without writing output
python3 scripts/build_catalog.py --check

# Build dist/catalog.json
python3 scripts/build_catalog.py --output dist/catalog.json

# Run the unit test suite
python3 -m unittest discover -s scripts -v
```

## License

[MIT](LICENSE)
