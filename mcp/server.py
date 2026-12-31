#!/usr/bin/env python3
"""Peg Record for AI agents: a read-only MCP server over the files in ../data. Python 3.10+, no other dependency.

It reads local files, opens no network connection and changes nothing. It speaks the current protocol (2026-07-28, no
handshake) and the older ones that start with `initialize`. Try it: python3 server.py < requests.jsonl"""
import json
import re
import sys
from pathlib import Path

DATA = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "data")
MODERN, OLD = "2026-07-28", ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
ME = {"name": "peg-record", "title": "Peg Record", "version": "1"}
ABOUT = ("The federal record of US dollar stablecoin issuers: OCC applications, waiver requests, trust banks, every dated change, on-chain supply, and for some coins the totals of the issuer's reserve reports. "
         "Give the date and the link with every fact, and the 'credit' line once: the licence of the data asks for it. A name that is not found is not thereby 'not permitted': repeat the 'limits' field when you report one. This is not advice.")
P = "io.modelcontextprotocol/"
DAY = {"type": "string", "description": "a date as YYYY-MM-DD"}


class Wrong(Exception):
    """The caller's argument cannot be used. The message says what would work."""


def record():
    return json.loads((DATA / "latest.json").read_text(encoding="utf-8"))


def words(name):
    if not isinstance(name, str) or len(name.strip()) < 2:
        raise Wrong("Give a 'name' of at least two letters, for example \"Circle\".")
    return re.compile(rf"(?<!\w){re.escape(name.strip())}(?!\w)", re.I)


def symbol(d, a):
    s, known = str(a.get("symbol", "")).strip().upper(), [c["symbol"] for c in d["coins"] + d["coins_not_confirmed"]]
    if s not in [k.upper() for k in known]:
        raise Wrong(f"Unknown coin {s or '(none given)'}. Known: {', '.join(known)}. For any other, use find_company with the issuer's name.")
    return s


def federal_status(d, a):
    """How many have applied to the OCC to issue a payment stablecoin, how many are approved, and the OCC's own statement."""
    return {"status": d["status"], "lists_not_read_today": d["unread"]}


def list_applications(d, a):
    """Every application and waiver request seen on the OCC's tables, with status, first and last day seen, and source."""
    return {"applications": [r for r in d["applications"] if str(a.get("table", "")).lower() in r["table"].lower()], "status_changes": d["status_changes"]}


def list_changes(d, a):
    """The dated log of changes in the federal record, newest first, including our own corrections."""
    since = a.get("since", "0000-00-00")
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", str(since)):
        raise Wrong("'since' must be a date as YYYY-MM-DD.")
    return {"changes": [c for c in sorted(d["changes"], key=lambda c: c["date"], reverse=True) if c["date"] >= since]}


def check_coin(d, a):
    """For one stablecoin: the company its source names, and what each OCC list shows for that name."""
    s = symbol(d, a)
    coin = next((c for c in d["coins"] if c["symbol"].upper() == s), None)
    return {"coin": coin} if coin else {"symbol": s, "result": "The issuer of this coin is not confirmed from a source we could read, so nothing was looked up. That is unknown, not a finding."}


def find_company(d, a):
    """Look for a company name, as whole words, in the OCC's applications and trust banks and in the change log."""
    rx = words(a.get("name"))
    return {"applications": [r for r in d["applications"] if rx.search(r["applicant"])], "trust_banks": [r for r in d["trust_banks"] if rx.search(r["name"])],
            "changes": [c for c in d["changes"] if rx.search(c["text"])], "lists_not_read_today": d["unread"]}


def on_chain_supply(d, a):
    """The last token supply read from the blockchains for one stablecoin, with contract, block and time. Not a total of all chains."""
    s = symbol(d, a)
    return {"supply": [r for r in d["supply_now"] if r["symbol"].upper() == s], "note": "Only the chains listed are read. An empty list means supply is not read for this coin."}


def reserve_reports(d, a):
    """For one stablecoin: what each reserve report read here states, newest first: tokens outstanding and reserve assets on the report's date, with the link to the issuer's file. Read for few coins."""
    s = symbol(d, a)
    rows = json.loads((DATA / "reserve_reports.json").read_text(encoding="utf-8"))
    return {"reports": [r for r in rows if r["symbol"].upper() == s],
            "note": "These are the issuer's own figures, as its report states them. This record has not checked the reserves. An empty list means this coin's reports are not read here: that is unknown, not none."}


COIN = {"symbol": {"type": "string", "description": "the coin's ticker, for example USDC"}}
TOOLS = {federal_status: ({}, []), list_applications: ({"table": {"type": "string", "description": "part of a table's name: \"payment stablecoin\", \"waiver\" or \"digital-asset\""}}, []),
         list_changes: ({"since": DAY}, []), check_coin: (COIN, ["symbol"]), find_company: ({"name": {"type": "string", "description": "the company's name or part of it"}}, ["name"]), on_chain_supply: (COIN, ["symbol"]),
         reserve_reports: (COIN, ["symbol"])}
BY = {f.__name__: f for f in TOOLS}


def tools():
    return [{"name": f.__name__, "title": f.__name__.replace("_", " ").capitalize(), "description": f.__doc__, "inputSchema": {"type": "object", "properties": p, "required": r, "additionalProperties": False},
             "annotations": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False}} for f, (p, r) in TOOLS.items()]


def call(params):
    f, args = BY.get(params.get("name")), params.get("arguments") or {}
    if not f:
        raise LookupError(f"Unknown tool: {params.get('name')}")
    try:
        extra = set(args) - set(TOOLS[f][0])
        if extra:
            raise Wrong(f"Unknown argument: {', '.join(sorted(extra))}. This tool takes: {', '.join(TOOLS[f][0]) or 'nothing'}.")
        d = record()
        out = {"as_of": d["as_of"], "limits": d["limits"], "credit": d["license"]["credit"], **f(d, args)}
    except Wrong as x:
        return {"content": [{"type": "text", "text": str(x)}], "isError": True}
    except (OSError, ValueError, KeyError) as x:
        return {"content": [{"type": "text", "text": f"The data files could not be read ({type(x).__name__}). Expected latest.json in the data folder."}], "isError": True}
    return {"content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False)}], "structuredContent": out, "isError": False}


def answer(m, era):
    """One message in, one reply out, or None for a notification. era remembers whether the client opened with a handshake."""
    fail = lambda code, text, **data: {"jsonrpc": "2.0", "id": m.get("id") if isinstance(m, dict) else None, "error": {"code": code, "message": text, **({"data": data} if data else {})}}
    if not isinstance(m, dict) or not isinstance(m.get("method"), str):
        return fail(-32600, "Not a JSON-RPC request")
    if "id" not in m:
        return None
    method, params = m["method"], m.get("params") or {}
    meta = params.get("_meta") or {}
    asked = meta.get(P + "protocolVersion")
    ok = lambda result: {"jsonrpc": "2.0", "id": m["id"], "result": result}
    if method == "initialize":
        era["old"] = True
        v = params.get("protocolVersion")
        return ok({"protocolVersion": v if v in OLD else OLD[0], "capabilities": {"tools": {}}, "serverInfo": ME, "instructions": ABOUT})
    if asked is None and not era.get("old") and method != "ping":
        return fail(-32602, f"Missing _meta field {P}protocolVersion. Supported: {MODERN}, or open with initialize for {', '.join(OLD)}", supported=[MODERN])
    if asked is not None and asked != MODERN:
        return fail(-32022, "Unsupported protocol version", supported=[MODERN], requested=asked)
    if asked and P + "clientCapabilities" not in meta:
        return fail(-32602, f"Missing _meta field {P}clientCapabilities")
    fresh = {"ttlMs": 3600000, "cacheScope": "public"} if asked else {}
    full = lambda result: ok({"resultType": "complete", **result, "_meta": {P + "serverInfo": ME}} if asked else result)
    if method == "server/discover" and asked:
        return full({"supportedVersions": [MODERN], "capabilities": {"tools": {}}, "instructions": ABOUT, **fresh})
    if method == "tools/list":
        return full({"tools": tools(), **fresh})
    if method == "tools/call":
        try:
            return full(call(params))
        except LookupError as x:
            return fail(-32602, x.args[0])
    if method == "ping":
        return full({})
    return fail(-32601, f"Method not found: {method}")


def main():
    era = {}
    for s in (sys.stdin, sys.stdout):
        s.reconfigure(encoding="utf-8")
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            m = json.loads(line)
        except ValueError:
            m, out = None, {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Not valid JSON"}}
        else:
            try:
                out = answer(m, era)
            except Exception:      # valid JSON with a list or a text where an object belongs: say so, and go on with the next request
                out = {"jsonrpc": "2.0", "id": m.get("id") if isinstance(m, dict) else None, "error": {"code": -32602, "message": "Invalid params: a field of this request is of the wrong kind"}}
        if out:
            print(json.dumps(out, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
