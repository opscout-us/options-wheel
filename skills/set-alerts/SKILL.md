---
name: set-alerts
description: Turns an options-wheel rule into OpScout Monitors that alert the person when a cash-secured put, covered call or target entry opportunity meets it, or when a stock reaches a price. Also runs one-off checks without saving anything. Use when someone wants to be alerted to a put or covered call with a given strike distance, expiration window and minimum annualized return, to a way to buy a stock at or below a target price, or to a stock price level. Needs the OpScout connector and an OpScout subscription. Education, not financial advice.
license: MIT
compatibility: Needs the OpScout MCP server (https://api.opscout.us/mcp), signing in with an OpScout account, and an OpScout subscription for Monitors and checks.
metadata:
  author: opscout.us
  version: "1.0.0"
---

# Set alerts

OpScout is a tool, not an adviser. It watches the conditions the person sets and alerts them. It places no trades and does not recommend securities.

## 0. Check the connector

If OpScout tools such as `create_cash_secured_put_monitor` are not among your tools, tell the person in a few lines, then stop:

- In Claude: add a custom connector with the address `https://api.opscout.us/mcp`, then sign in with the Google account used for OpScout. No API key. Steps: https://opscout.us/claude?utm_source=skill&utm_medium=set-alerts&utm_campaign=options-wheel
- The OpScout app for iPhone: https://apps.apple.com/app/id6813309125
- Monitors and checks need an OpScout subscription.

## 1. Pick the Monitor

| The person wants | Tool | Main fields |
|---|---|---|
| A put to sell that pays enough | `create_cash_secured_put_monitor` | `ticker`, `strategyConfig.minAnnualizedReturnPct` (required); strike: `strikeMode` relative with `relativeStrikePct` (at least this far below the stock), or absolute with `absoluteStrike`; expiration: `expirationMode` `dte_window` with `minDte`/`maxDte`, or `expiration_dates` |
| A covered call on shares they own | `create_covered_call_monitor` | the same fields, with the strike above the stock |
| To own a stock at or below a target | `create_target_entry_monitor` | `targetEntryPrice` or `targetEntryPercentBelowLastClose`, `minAnnualizedReturnPct`, optional expiration window |
| A stock price level | `create_price_monitor` | `direction` above or below, `price` or `percentFromLastClose` |

Optional on every Monitor: `deliveryChannels` (push when omitted; SMS, phone, WhatsApp and Discord must be set up in the OpScout app first), and `repeatMode` once or repeat.

Take the numbers from the conversation, from wheel-math or target-entry. A percentage level is worked out from the last close OpScout keeps: call `get_stock_reference` and tell the person the price it gives is the last close, with its date, not a live quote.

## 2. Confirm before creating

Creating a Monitor writes to the person's OpScout account. Before calling a create tool, show the Monitor in one plain sentence and wait for a yes. For example: "A Cash-Secured Put Monitor on KO: strike at least 5% below the stock, 20 to 45 days out, at least 12% annualized, alerts by push. Create it?"

## 3. After creating

Report what the tool returned: the Monitor and when it is first checked (`nextCheckAt`). OpScout checks Monitors on a schedule during US market hours, not the moment one is created. `list_monitors` shows them all, and `update_..._monitor` or `remove_monitor` changes or removes one when the person asks.

## Checks that save nothing

- `check_target_entry`: one stock, once, on the last close. Pass `live: true` only when the person asks for live data. Live checks are limited per hour and only run during the US regular session.
- `screen_target_entry`: one target entry rule across several stocks.

Neither creates a Monitor or sends an alert. Report a match as a fact about the data, not as a reason to trade.

## Rules

- Never create, change or remove a Monitor without the person's yes.
- Say "OpScout found a contract that meets your rule", never "you should sell this".
- Education, not financial advice.
