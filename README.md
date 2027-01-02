# Peg Record: federal record of dollar stablecoin issuers

The same as pages: https://railsandreserves.com/peg-record/ (built from `docs/`)

Who has applied to the OCC to issue a dollar stablecoin, and every change of status, with its date and source. Read every night, each row with a link, the time it was read and the fingerprint of the copy.

**On January 1, 2027:** Seven have applied to the OCC. None is approved.

| Received | Applicant | Status | First seen here |
|---|---|---|---|
| 2026-12-28 | Fidelity Digital Assets, National Association | Pending | 2026-12-30 |
| 2026-12-23 | MoonPay USA LLC | Pending | 2026-12-30 |
| 2026-12-22 | SoFi Bank, National Association | Pending | 2026-12-30 |
| 2026-12-22 | Paxos Trust Company, NA | Pending | 2026-12-30 |
| 2026-12-21 | Brale Inc. | Pending | 2026-12-30 |
| 2026-12-18 | Anzens, Inc. | Pending | 2026-12-19 |
| 2026-12-16 | 1MONEY USA, INC. | Pending | 2026-12-19 |

An independent publication. Not a government record, not a rating, not advice. No company named here has endorsed this record; names and marks belong to their owners.

## Files

| File | What it holds |
|---|---|
| `data/latest.json` | Everything below in one object. This address stays the same. |
| `data/applications.csv`, `data/applications.json` | One row per application or waiver request on the OCC's three tables, with first and last day seen. |
| `data/status_changes.csv`, `data/status_changes.json` | One row per dated change of status, with the status before it. |
| `data/changes.csv`, `data/changes.json` | The change log: what changed, when it was noticed, and our corrections. |
| `data/trust_banks.csv`, `data/trust_banks.json` | The OCC's list of active national trust banks. |
| `data/rules.csv`, `data/rules.json` | Federal Register documents about payment stablecoins. |
| `data/supply.csv`, `data/supply.json` | Token supply read from the blockchains each night, with contract and block. |
| `data/reserve_reports.csv`, `data/reserve_reports.json` | What each reserve report read here states: tokens outstanding and reserve assets on the report's date, with the link to the issuer's file. |
| `data/dates.csv`, `data/dates.json` | Dates the law, a regulator's own document or a Federal Register document sets: when a rule takes effect, when a report is due, when comments close. |
| `data/checks.csv`, `data/checks.json` | One row per check of the limits on the Limits page: when it ran, how many files it read and what it found. |
| `data/coins.json` | For each coin: the company its source names, and what the lists show. |
| `data/manifest.json` | SHA-256 of each file. |
| `feed.xml` | Every change as an Atom feed. |
| `calendar.ics` | The dates, for a calendar program. |
| `mcp/server.py` | A read-only server so an AI agent can query these files. |

`data/latest.json` is the one address to build on: its `schema` field changes if the layout ever does.

## Reading it correctly

- “Not found” is not “not permitted”. It means only that the name was not on these OCC lists when they were read. Other federal regulators, the states, national banks that are not trust banks, and the law's separate route for foreign issuers are not read here. Stablecoins are not backed, guaranteed or insured by the US government, and a row here does not say otherwise.
- `first_seen_on` is the first night a row was in a copy we hold, not the day the OCC posted it. `date_received` is the OCC's own date.
- `on_the_table_now` is `yes`, `no`, `unknown` (the table could not be read that night) or `being checked against the source` (a person is comparing it with the source).
- `on_the_list_now`, for a trust bank, is `yes` or `being checked against the source`. When a list could not be read on a night, its rows are those of the last good reading and `unread` in `latest.json` names it.
- A row that leaves a table stays here with the status `No longer on the table` in `status_changes`. The OCC's table does not say why a row left.
- `source_sha256` is the fingerprint of the copy we read. The page may since have changed; the copy is not in this repository.
- Wrong entries are never deleted: they carry `corrected_on`, and the correction is an entry of its own.
- `reserve_reports` holds an issuer's two totals as its own report states them, with the link to the report, for USDC only. The reserve figures of other issuers and state lists are not here.

## What this record does not do

- It is not a government record. No agency writes it, checks it or stands behind it.
- It does not speak for any company, coin or regulator named in it, and none of them has endorsed or sponsored it. Their names and marks belong to their owners, and are used only to say what a public record shows.
- It gives no rating, score, grade or ranking, and it does not call any coin or company safe, sound or risky.
- It gives no advice: not legal, investment, tax or accounting advice. It does not tell anyone to buy, sell, hold, use or avoid a coin. It is one publisher's reading of public documents, not a lawyer's opinion.
- It does not call any coin a payment stablecoin, and it does not call any coin approved, compliant, legal or licensed. It repeats what an official table showed on a date, in that table's own words.
- It does not say that any coin is backed, guaranteed or insured by the US government, or covered by deposit insurance.
- It does not say that a coin is permitted or not permitted. “Not found” means only that a name was not on the lists read that day.
- Nobody can pay to be in it, to be left out of it or to change a row. It carries no advertising, no sponsor and no paid link.
- It does not hold, send, exchange or sell money or coins. No page asks for a wallet, a key, a password or a payment. The only thing a page may ask you to type is an email address.
- It reads public pages and public blockchain nodes only. It never logs in, and it obeys each site's robots file. A website known to forbid reading by a program in its terms is put on a list of sites the program never contacts.
- It shows a reserve figure only as the issuer's own report states it, with a link to that report, and only for the coins named on its Reserves page. It shows no reserve figure of any other coin, it offers no copy of a report, and it does not publish the lists kept by states.
- Its pages set no cookie, run no counter and load nothing from another site. The company that hosts them keeps its own server logs, as any web host does.
- It does not promise to be complete, current or free of mistakes. It reads the lists named on the Method page once a night. When a list cannot be read, the page says so, and when we get a row wrong, the mistake and its correction both stay in the change log.

Before every update a program reads each file against this list, and one line against it stops the update. `data/checks.csv` is the log of those checks. The list is not legal advice and makes nothing lawful.

## For AI agents

`mcp/server.py` needs Python 3.10 or later and nothing else. It only reads the files in `data/`.

```json
{"mcpServers": {"peg-record": {"command": "python3", "args": ["/path/to/peg-record/mcp/server.py"]}}}
```

## Cite it

> Peg Record, federal record of dollar stablecoin issuers, version 2027-01-01.

`CITATION.cff` has the same for GitHub and reference managers.

## Licence

The data, the feed and the pages are under CC BY 4.0: anyone may copy, share and build on them, also in products, if they name Peg Record, link here and say what they changed. The agent server is under the MIT licence. See `LICENSE`, `mcp/LICENSE` and, for the font, `docs/assets/archivo/OFL.txt`.

To name us, copy this line:

```text
Source: Peg Record, https://railsandreserves.com/peg-record/, CC BY 4.0
```

The licence does not cover the name Peg Record: do not suggest that your work is ours or that we endorse it. Words quoted from others stay theirs, and the font has its own licence. The facts come from government records, blockchains and issuers' published reports, and nobody owns them: what is ours is the selection, the dated history and the wording.

## Corrections

To report a mistake or suggest a source, open an issue at https://github.com/railsandreserves/peg-record/issues/new/choose.
