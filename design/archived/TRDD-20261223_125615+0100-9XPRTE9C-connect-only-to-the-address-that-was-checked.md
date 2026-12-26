---
trdd-id: 9XPRTE9C
title: Connect only to the address that was checked
column: complete
status: archived
created: 2026-12-23T12:56:15+0100
updated: 2026-12-26T04:04:43+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:56:15+0100
priority: 3
implementation-commits: [2e7fce2]
---

# Connect only to the address that was checked

## Problem
Severity low. Finding F-02 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED (address check) / READ-ONLY (rest). SSRF check residuals
sources.py:185-196. `check_public` passes `http://[64:ff9b::7f00:1]/` and `[64:ff9b::a9fe:a9fe]` (NAT64 forms of 127.0.0.1 and 169.254.169.254; reachable only on a NAT64 network). READ-ONLY: the name is resolved again at connect time (DNS rebinding), and with `HTTP(S)_PROXY` set the proxy does its own resolution.

## Design
connect to the validated address; refuse 64:ff9b::/96.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:56:15+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:24:39+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:24:44+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:04:43+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Before: a second DNS answer of 127.0.0.1 was connected to, and http://[64:ff9b::7f00:1]/ passed the check. Now the connection goes to the addresses that were checked, and a NAT64 address is judged by the IPv4 address inside it (64:ff9b:1::/48 is refused). test_fetch.CheckedAddress: the rebinding and NAT64 tests failed before; the other two guard normal fetching and a local proxy.
It left open: Differs from the card's design: 64:ff9b::/96 is not refused as a whole, because that would refuse every IPv4-only site on an IPv6 network. Through a proxy the proxy still looks the name up. A successful HTTPS fetch was not tried: the tests only show that HTTPS to an inside address is refused.
Another reader fetched real pages over HTTPS with Python 3.15 and 3.9: the certificate is checked against the host name, and a wrong and an expired one are refused.
On Python 3.9 the 6to4 form of 127.0.0.1 passed the check; fixed, with a test.
The test for the 6to4 form was run with Python 3.9 against the code of before and fails there.
