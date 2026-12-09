#!/usr/bin/env python3
"""Pluck MCP + x402 starter demo — free, no wallet, no API key.

A minimal TikTok Shop / ecommerce agent workflow against the live
Pluck APIs (https://plucklive.com):

  1. Handshake with the official Pluck MCP server
     (https://plucklive.com/api/mcp, registry: com.plucklive/pluck)
     and list its 16 tools.
  2. Call three MCP tools live: extract a product page to Markdown,
     score a 3-second TikTok hook, and inspect a domain.
  3. Call the free /api/v1/* preview endpoints live.
  4. Show the x402 pay-per-call challenge for a paid endpoint
     (HTTP 402) WITHOUT paying — the demo decodes the
     PAYMENT-REQUIRED header and prints price, asset, network
     and payee, so you can see exactly what a paid call costs
     before deciding to pay.

Every live response is saved as JSON under samples/ next to this repo.

Usage:
    python3 examples/pluck_demo.py
    python3 examples/pluck_demo.py --url https://plucklive.com/for/skincare \\
        --hook "Stop buying bitter matcha"

Requires: Python 3.9+ (standard library only).
"""

import argparse
import base64
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "https://plucklive.com"
MCP_URL = BASE + "/api/mcp"
TIMEOUT = 30

REPO_ROOT = Path(__file__).resolve().parent.parent
SAMPLES_DIR = REPO_ROOT / "samples"


def save(name, data):
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    path = SAMPLES_DIR / name
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    return path


def mcp_request(method, params, req_id):
    payload = json.dumps(
        {"jsonrpc": "2.0", "id": req_id, "method": method, "params": params}
    ).encode()
    req = urllib.request.Request(
        MCP_URL,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_json(url):
    """GET a URL. Returns (status, headers, parsed-json-or-text)."""
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            body = resp.read().decode("utf-8")
            try:
                return resp.status, dict(resp.headers), json.loads(body)
            except json.JSONDecodeError:
                return resp.status, dict(resp.headers), body
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        try:
            return e.code, dict(e.headers), json.loads(body)
        except json.JSONDecodeError:
            return e.code, dict(e.headers), body


def main():
    parser = argparse.ArgumentParser(description="Pluck MCP + x402 live demo")
    parser.add_argument(
        "--url",
        default="https://plucklive.com/for/skincare",
        help="Product/store URL to extract and audit",
    )
    parser.add_argument(
        "--hook",
        default="Stop buying bitter matcha",
        help="3-second TikTok hook to score",
    )
    args = parser.parse_args()

    # 1. MCP handshake -------------------------------------------------
    init = mcp_request(
        "initialize",
        {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "pluck-mcp-x402-starter", "version": "1.0.0"},
        },
        req_id=1,
    )
    save("mcp-initialize.json", init)
    server = init["result"]["serverInfo"]
    print(f"MCP server: {server['name']} v{server['version']} "
          f"(protocol {init['result']['protocolVersion']})")

    # 2. List MCP tools -------------------------------------------------
    tools = mcp_request("tools/list", {}, req_id=2)
    save("mcp-tools-list.json", tools)
    names = [t["name"] for t in tools["result"]["tools"]]
    print(f"MCP tools: {len(names)} available: {', '.join(names)}")

    # 3. Call MCP tools live (free) -------------------------------------
    md = mcp_request(
        "tools/call",
        {"name": "extract_url_markdown", "arguments": {"url": args.url}},
        req_id=3,
    )
    md_data = json.loads(md["result"]["content"][0]["text"])
    save("mcp-tool-extract-url-markdown.json", md_data)
    print(f"extract_url_markdown: title={md_data['title']!r}")

    hook = mcp_request(
        "tools/call",
        {
            "name": "score_tiktok_hook",
            "arguments": {"hook": args.hook, "productTitle": "ceremonial matcha"},
        },
        req_id=4,
    )
    hook_data = json.loads(hook["result"]["content"][0]["text"])
    save("mcp-tool-score-hook.json", hook_data)
    print(f"score_tiktok_hook: score={hook_data['score']} "
          f"verdict={hook_data['verdict']} engine={hook_data['engine']}")

    dom = mcp_request(
        "tools/call",
        {"name": "inspect_domain_intel", "arguments": {"domain": "plucklive.com"}},
        req_id=5,
    )
    dom_data = json.loads(dom["result"]["content"][0]["text"])
    save("mcp-tool-domain-intel.json", dom_data)
    print(f"inspect_domain_intel: {dom_data['domain']} reachable="
          f"{dom_data['httpsReachable']} securityScore={dom_data['securityScore']}")

    # 4. Free /api/v1/* preview endpoints --------------------------------
    v1_url = BASE + "/api/v1/domain-intel?domain=plucklive.com"
    status, _, v1_dom = get_json(v1_url)
    save("v1-domain-intel.json", v1_dom)
    print(f"GET /api/v1/domain-intel: HTTP {status} "
          f"dnsProvider={v1_dom.get('dnsProvider')} "
          f"securityScore={v1_dom.get('securityScore')}")

    v1_hook_url = BASE + "/api/v1/score-hook?hook=" + urllib.parse.quote(args.hook)
    status, _, v1_hook = get_json(v1_hook_url)
    save("v1-score-hook.json", v1_hook)
    print(f"GET /api/v1/score-hook: HTTP {status} score={v1_hook.get('score')} "
          f"verdict={v1_hook.get('verdict')}")

    v1_shop = BASE + "/api/v1/shopify-extract?url=" + urllib.parse.quote(args.url)
    status, _, v1_shop_data = get_json(v1_shop)
    save("v1-shopify-extract.json", v1_shop_data)
    print(f"GET /api/v1/shopify-extract: HTTP {status} "
          f"title={v1_shop_data.get('title')!r}")

    # 5. x402 paid endpoint: show the 402 challenge, do NOT pay ---------
    status, headers, _ = get_json(
        BASE + "/api/x402/domain-intel?domain=plucklive.com"
    )
    challenge_b64 = headers.get("Payment-Required") or headers.get(
        "payment-required", ""
    )
    challenge = json.loads(base64.b64decode(challenge_b64).decode("utf-8"))
    save("x402-402-challenge-domain-intel.json", challenge)
    accept = challenge["accepts"][0]
    print(
        f"GET /api/x402/domain-intel: HTTP {status} (payment required, "
        f"not paid) price={int(accept['amount']) / 10**6} USDC "
        f"network={accept['network']} payTo={accept['payTo']}"
    )

    print(f"\nAll live responses saved to {SAMPLES_DIR}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
