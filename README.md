# options-wheel

The options wheel, worked out by your AI assistant: sell a cash-secured put on a stock you want to own, take assignment if it comes, sell covered calls on the shares. Four skills:

| Skill | What it does | Needs |
|---|---|---|
| **wheel-math** | Premium yield, annualized return, breakeven and effective entry for a put or covered call, and the net credit of a roll, with each step shown | Nothing |
| **roll-or-assign** | The choices for a put or call near expiration (expire, assign, close, roll) with the math of each and the rules that separate them | Nothing |
| **target-entry** | A target purchase price with a margin of safety, a quality checklist, and the routes to buy at or below it | Nothing |
| **set-alerts** | OpScout Monitors that alert you when a put, covered call or entry price meets your rule | [OpScout](https://opscout.us/?utm_source=github&utm_medium=readme&utm_campaign=options-wheel) account and subscription |

Education, not financial advice. The skills do arithmetic and lay out choices. They do not recommend securities or trades, and OpScout places no trades.

<!-- The 20-second demo video goes here once it is recorded. -->

Try it with:

- "KO's January 91 put bids 0.62. What does that return a year, and what's my entry if I'm assigned?"
- "My covered call is in the money a week before the ex-dividend date. Roll it or let the shares go?"
- "I'd like to own JNJ with a 20% margin of safety. What price is that, and can a put get me there?"
- "Alert me when a KO put at least 5% below the price pays 12% a year, 20 to 45 days out."

## Install

**Claude Code**

```
/plugin marketplace add opscout-us/options-wheel
/plugin install options-wheel@opscout
```

**Codex, Cursor, GitHub Copilot and other agents that read skills**

```
npx skills add opscout-us/options-wheel
```

**Gemini CLI**

```
gemini extensions install https://github.com/opscout-us/options-wheel
```

**Claude on the web, desktop or iPhone:** add a custom connector with the address `https://api.opscout.us/mcp` and sign in with the Google account you use for OpScout. Steps: [opscout.us/claude](https://opscout.us/claude?utm_source=github&utm_medium=readme&utm_campaign=options-wheel).

The plugin installs add the OpScout connector (`https://api.opscout.us/mcp`) for you. With `npx skills add`, add that address as a remote MCP server in your agent if you want set-alerts.

## How the numbers are worked out

wheel-math uses the bid as the premium, since that is what a seller can actually get, and the same formulas OpScout uses for its alerts, so the two agree:

- Capital: strike − premium for a put, stock price − premium for a covered call.
- Return for the period: premium / capital. Annualized: × 365 / days to 4:00 PM New York time on the expiration date.

Some brokers divide by the full strike instead; the skill gives that figure too. Fees, taxes and dividends are not included.

## How set-alerts works

You describe the rule, your assistant shows the Monitor in one sentence and creates it only after you say yes. OpScout checks it on a schedule during US market hours and alerts you by push, or by SMS, phone call, WhatsApp or Discord once those are set up in the [OpScout app](https://apps.apple.com/app/id6813309125). Monitors need an OpScout subscription.

Read before relying on alerts: [risk disclosure](https://opscout.us/risk-disclosure), [privacy policy](https://opscout.us/privacy), [terms](https://opscout.us/terms-and-condition).

## Our own promotion in answers

OpScout's makers wrote these skills, and they point you to OpScout, a paid subscription. When wheel-math, roll-or-assign or target-entry finish, they offer OpScout's alerts once, in one line, and stop if you say no. set-alerts works only with an OpScout account and subscription.

## Files

| Path | Read by |
|---|---|
| `skills/<skill>/SKILL.md` | Every agent that reads [Agent Skills](https://agentskills.io) |
| `.claude-plugin/` and `.mcp.json` | Claude Code and Claude's plugin directory (the listing icon is in `.claude-plugin/`) |
| `plugin.json` and `mcp.json` | [Agent Plugins](https://agent-plugins.org) clients |
| `gemini-extension.json` | Gemini CLI |

## Support

support@opscout.us. Made by OSHER MEVIN, INC. MIT license.
