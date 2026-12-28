# Outsourced skills

Other people's skills. Git ignores the copies in `skills/`; this list and the manifest stay visible. Skills written for this project sit one folder up.

Install or restore them with:

```bash
uv run python -m src.scripts.install_skills
```

The script holds the exact reviewed commit of each one. To update a skill, review the newer version first, then change its commit there. Restart Claude Code afterwards.

| Command | Source | Licence | Use here |
|---|---|---|---|
| `/outsource:ponytail` | [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) | MIT | Keeps code small. Its hooks are left out because they read session logs to keep a cost ledger. |
| `/outsource:hallmark` | [Nutlope/hallmark](https://github.com/Nutlope/hallmark) | MIT | Design direction for the Test Runner website |
| `/outsource:astryx` | [meta/astryx](https://github.com/meta/astryx) | MIT | Component library for the Test Runner website |
| `/outsource:hairline-create`, `/outsource:hairline-adopt` | [lucasmarkes/hairline](https://github.com/lucasmarkes/hairline) | MIT | Line illustrations for empty states |
| `/outsource:unslop` | [heydamir/unslop](https://github.com/heydamir/unslop) | CC BY 4.0 | Final review of the website |

**21st** is a connected service, not a skill. `.mcp.json` points to its read-only address and it signs in through the browser. Use it for layout ideas only; components come from Astryx.
