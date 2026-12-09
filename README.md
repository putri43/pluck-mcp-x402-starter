# Pluck MCP + x402 Starter

A clean, working starter repo for building a TikTok Shop / ecommerce agent
on [Pluck](https://plucklive.com) — the MCP server, the free preview APIs,
and the pay-per-call x402 endpoints, with real live output captured on
2026-12-09. No wallet, no API key, and no payment needed to run the demo.

> Built as an open-source example for a Pluck Taskmarket bounty.

## What Pluck is

Pluck turns any Shopify or product URL into a grounded 24/7 interactive AI
shopping host and scores 3-second TikTok Shop hooks. Agents talk to it three
ways — see the [agent hub](https://plucklive.com/agents):

- **MCP server** (Streamable HTTP, no auth): `https://plucklive.com/api/mcp`
- **Free preview APIs**: `https://plucklive.com/api/v1/*`
- **Pay-per-call x402 APIs**: `https://plucklive.com/api/x402/*`
  ($0.002–$0.05 in Base USDC, or Tempo OUSD/USDC.e via MPP)

## Quickstart — MCP in Claude Code / Cursor

```bash
claude mcp add --transport http pluck https://plucklive.com/api/mcp
```

Or paste into Claude Desktop / Cursor / Codex (`examples/mcp.json`):

```json
{"mcpServers": {"pluck": {"url": "https://plucklive.com/api/mcp"}}}
```

The server exposes 16 tools: `extract_url_markdown`,
`detect_store_tech_stack`, `classify_buyer_intent`, `audit_seo_geo_meta`,
`verify_email`, `inspect_domain_intel`, `inspect_github_repo`,
`extract_reddit_thread`, `extract_shopify_product`, `check_tiktok_compliance`,
`score_tiktok_hook`, `generate_tiktok_script`, `generate_objection_replies`,
`audit_product_url`, `ask_product_host`, `list_live_drops`.

## Quickstart — run the demo agent script

Python 3.9+, standard library only, no dependencies:

```bash
python3 examples/pluck_demo.py
# with your own product URL and hook:
python3 examples/pluck_demo.py --url https://plucklive.com/for/skincare \
    --hook "Stop buying bitter matcha"
```

The script runs a small TikTok Shop agent workflow live against
plucklive.com and saves every response as JSON under `samples/`:

1. MCP handshake + `tools/list` (16 tools).
2. Three live MCP tool calls: extract a product page to Markdown, score a
   TikTok hook (Google Jev engine), inspect a domain.
3. Free `/api/v1/*` preview calls: domain intel, hook score,
   Shopify product extract.
4. The x402 challenge for a paid endpoint — it shows the HTTP 402
   response and decodes the `PAYMENT-REQUIRED` header (price, network,
   payee) **without paying anything**.

Example output (real, 2026-12-09):

```text
MCP server: pluck-mcp v1.2.0 (protocol 2025-06-18)
MCP tools: 16 available: extract_url_markdown, detect_store_tech_stack, ...
extract_url_markdown: title='Pluck for Skincare & Serums | Interactive AI TikTok Shop Host'
score_tiktok_hook: score=1.83 verdict=strong engine=gemini-decision-1
inspect_domain_intel: plucklive.com reachable=True securityScore=50
GET /api/v1/domain-intel: HTTP 200 dnsProvider=3-get.njalla.fo securityScore=50
GET /api/v1/score-hook: HTTP 200 score=1.62 verdict=strong
GET /api/v1/shopify-extract: HTTP 200 title='Pluck for Skincare & Serums | ...'
GET /api/x402/domain-intel: HTTP 402 (payment required, not paid) price=0.002 USDC network=eip155:8453 payTo=0xF6e3166Bf52751813215A0e2BF2f96B6f7DdD328
All live responses saved to samples/
```

## Pay-per-call endpoints (x402, Base USDC)

| Endpoint | Price | Returns |
| --- | --- | --- |
| `GET /api/x402/url-markdown?url=...` | $0.002 | Clean Markdown, title, headings, price, JSON-LD |
| `GET /api/x402/email-verify?email=...` | $0.002 | MX lookup, syntax, disposable/role check |
| `GET /api/x402/domain-intel?domain=...` | $0.002 | DNS, SPF/DMARC, HTTPS security headers |
| `GET /api/x402/github-repo?repo=owner/name` | $0.003 | Stars, forks, license, topics, latest release |
| `GET /api/x402/reddit-thread?url=...` | $0.004 | Post + top 15 comments as JSON |
| `GET /api/x402/store-tech-stack?url=...` | $0.003 | Platform, payment rails, pixels, apps |
| `POST /api/x402/classify-intent` | $0.003 | Shopper intent (ready_to_buy, price_objection, ...) |
| `GET /api/x402/seo-meta-audit?url=...` | $0.005 | SEO + AI/GEO readiness score 0–100 |
| `GET /api/x402/shopify-extract?url=...` | $0.005 | Price, variants, stock, images, facts |
| `GET /api/x402/tiktok-compliance?script=...` | $0.005 | TikTok Shop policy violation screener |
| `GET /api/x402/score-hook?hook=...` | $0.01 | 0–3 TikTok retention score + verdict |
| `GET /api/x402/tiktok-script?product=...` | $0.02 | 3 hooks + timed 30s shot-by-shot script |
| `GET /api/x402/objection-replies?product=...&objection=...` | $0.02 | 5 buyer objection replies (EN + FR) |
| `POST /api/x402/score-hooks-batch` | $0.02 | Score + rank up to 10 hooks |
| `GET /api/x402/competitor-audit?url=...` | $0.03 | CRO score, trust signals, checkout blockers |
| `GET /api/x402/product-pack?url=...` | $0.05 | Grounded AI shopping host spec sheet |

Pay per call with Base USDC (x402 v2) via `@agentcash/cli` or
`@x402/fetch`, with Tempo MPP via `mppx`, or skip wallets with a $5
one-time Pluck Pro key (`x-pluck-key` header). Inspect any challenge
free before paying:

```bash
curl -i "https://plucklive.com/api/x402/domain-intel?domain=plucklive.com"
# HTTP 402 + PAYMENT-REQUIRED header with the exact price and payee
```

Full spec: <https://plucklive.com/openapi.json> ·
Discovery: <https://plucklive.com/.well-known/x402.json> ·
Agent card: <https://plucklive.com/.well-known/agent-card.json>

## Repo layout

```text
examples/pluck_demo.py   # runnable stdlib-only demo (the agent workflow)
examples/mcp.json        # Claude Desktop / Cursor MCP config
samples/*.json           # real JSON captured live from plucklive.com, 2026-12-09
LICENSE                  # MIT
```

## License

MIT — see [LICENSE](LICENSE).
