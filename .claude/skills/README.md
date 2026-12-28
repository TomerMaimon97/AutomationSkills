# Skills

## Ours

See `CLAUDE.md` for how the skills and agents fit together.

## Third-party

Copied in unchanged after a source review, so everyone gets the same version. Update by reviewing and copying a newer commit.

| Skill | Source | Licence | Commit | Use here |
|---|---|---|---|---|
| ponytail | [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) | MIT | `c0184881` | Keeps code small. Its hooks are left out because they read session logs to keep a cost ledger. |
| hallmark | [Nutlope/hallmark](https://github.com/Nutlope/hallmark) | MIT | `04977e15` | Design direction for the executor website. The optional lint hook is not installed. |
| astryx | [meta/astryx](https://github.com/meta/astryx) | MIT | `7974268e` | Component library for the executor website |
| hairline-create, hairline-adopt | [lucasmarkes/hairline](https://github.com/lucasmarkes/hairline) | MIT | `034f4bf9` | Line illustrations for empty states |
| unslop | [heydamir/unslop](https://github.com/heydamir/unslop) | CC BY 4.0, Damir Sokolovsky | `86c7e48a` | Final review of the website |

**21st** is a connected service, not a skill. `.mcp.json` points to its read-only address and it signs in through the browser. Use it for layout ideas only; components come from Astryx.
