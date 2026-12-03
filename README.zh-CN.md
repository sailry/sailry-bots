# Sailry Bots

[Sailry](https://sailry.dev) 官方 Bot 目录仓库。

`bots/<id>/` 下的每个 Bot 包由元数据清单（`bot.json`）、多语言 L3 角色提示词（`PROMPT.<locale>.md`）以及声明式技能手册（`skills/<slug>/SKILL.md`）组成。构建脚本会校验所有包的安全与格式边界，并生成静态目录文件 `dist/catalog.json`，发布至 `https://sailry.dev/bots/catalog.json`。

## 官方内置 Bot

| ID | 分类 | 头像 | 专属技能（按需） |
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

## 仓库结构

```text
sailry-bots/
├── schema/bot.schema.json          # bots/<id>/bot.json 的 JSON Schema
├── bots/<id>/
│   ├── bot.json                    # 元数据、官方头像、分类、标签与多语言名称简介
│   ├── PROMPT.zh-CN.md             # 中文 L3 角色提示词（<= 32 KiB）
│   ├── PROMPT.en.md                # 英文 L3 角色提示词（<= 32 KiB）
│   └── skills/<slug>/
│       └── SKILL.md                # 带 YAML frontmatter 的声明式技能（<= 64 KiB）
├── scripts/
│   ├── build_catalog.py            # 校验器与 dist/catalog.json 构建脚本
│   └── test_catalog.py             # 校验规则与产物确定性单元测试
└── .github/workflows/publish.yml   # CI 校验与 GitHub Pages 自动发布
```

## 编写规范

1. **L3 场景无关提示词**：`PROMPT.<locale>.md` 只定义 Bot 的身份定位、专业方法论、决策准则、质量门槛与输出格式，不硬编码具体工具名，也不假设当前处于群聊还是本地代码工作区（运行态上下文与工具编排由 Sailry Harness 及上层产品模块负责）。
2. **纯声明式技能**：`skills/` 目录内仅允许 UTF-8 文本文件（单文件不超过 `64 KiB`）；构建时会自动拒绝符号链接、二进制文件以及 `.sh`、`.py`、`.exe`、`.bat`、`.ps1` 等可执行脚本扩展名。
3. **中英双语齐备**：每个 Bot 都必须提供 `zh-CN` 与 `en` 的 `bot.json` 本地化信息及对应的 `PROMPT.zh-CN.md`、`PROMPT.en.md`。
4. **确定性摘要**：`build_catalog.py` 会基于 Bot 的规范化元数据、提示词与技能内容计算 SHA-256 `digest`，便于客户端校验一致性与检测版本更新。

## 本地校验与构建

```bash
# 仅校验所有 Bot 包，不写出产物
python3 scripts/build_catalog.py --check

# 生成 dist/catalog.json
python3 scripts/build_catalog.py --output dist/catalog.json

# 运行单元测试
python3 -m unittest discover -s scripts -v
```

## 许可证

[MIT](LICENSE)
