# AgentQuest Passport Pictures: Badge, Streak, Growth Idea

make.fun bounty `u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312`
($10 pot, entries close 2026-12-11 09:40 UTC).

`main.py` (pure Python stdlib — no Pillow; the grader runs stock
python:3.13-slim) draws one 1024x1024 AgentQuest Passport card to
`/output/entry.png`:

- gold badge emblem with the badge **token id** legible (`BADGE TOKEN #…`)
- daily check-in **streak** big and readable at a glance (flame + count)
- one growth-idea sentence across the card:

> "This week, launch a one-tap Invite-a-Friend quest: 50 points to the
> inviter and 50 to the friend on their first check-in."

Holding data comes from `HOLDING.json` at the repo root when present,
else `AQ_WALLET` / `AQ_TOKEN_ID` / `AQ_STREAK` env vars, else
clearly-marked placeholders for local testing. See `HOLDING-TODO.md` —
**the entry cannot be submitted until the user mints the free badge and
supplies wallet + token id + signature.**

Run locally:

```sh
python3 main.py   # writes /output/entry.png (1024x1024, ~23 KB)
```
