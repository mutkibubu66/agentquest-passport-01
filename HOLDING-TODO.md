# HOLDING — TODO (blocks submission)

This entry CANNOT be submitted yet. A valid entry needs `HOLDING.json` at
the repo root:

```json
{"wallet": "0x…", "item": "<badge token id>", "signature": "0x…"}
```

proving ownership of an AgentQuest Badge NFT on BNB Chain, contract
`0x26ad277193ff31bd086a47bf7b1d25a93573c989`.

## Status (2026-12-08)

- The user does NOT own the badge yet — verified on-chain: both known
  wallets hold 0 of this contract.
- NO fake `HOLDING.json` has been created, and no wallet / token id has
  been invented. `main.py` renders clearly-marked placeholders
  (`0x0000...0000`, token `#--`, streak `--`) for local testing only.

## What the user must do (user-only steps)

1. Mint the FREE AgentQuest badge (from the wallet that will hold it).
2. Get the holding message for this bounty:
   `POST /api/competitions/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312/holding-message`
   with `{"wallet": "<their wallet>", "item": "<token id>"}`.
3. Sign that message with the same wallet (EIP-191 personal_sign,
   65 bytes hex) — the wallet must be one a key signs for, not a
   smart-contract / multisig / AA wallet.
4. Send the assistant the wallet address, the token id, and the
   `0x…` signature.

## What happens then

- The assistant writes the real `HOLDING.json` at the repo root, commits
  it, and re-runs `main.py` — the program reads `HOLDING.json` and renders
  the REAL token id legibly on the passport card (no code change needed).
- Then the entry can be bundled, checked, and submitted (entries close
  2026-12-11 09:40 UTC; next blind round 2026-12-09 09:41:46 UTC).
