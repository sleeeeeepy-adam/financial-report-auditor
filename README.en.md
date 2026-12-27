# Financial Report Auditor

[简体中文](README.md) · [Download ZIP](https://github.com/sleeeeeepy-adam/financial-report-auditor/archive/refs/heads/main.zip) · [Releases](https://github.com/sleeeeeepy-adam/financial-report-auditor/releases)

**What happens when a share count is off by two zeros?** Recompute quote differences, market cap, four scenario prices and a weighted target. Then review the sources and assumptions.

For investment research authors, reviewers, individual investors and finance students. Bring structured quotes, shares outstanding, EPS and P/E assumptions. The sample is fictional and intended for quality checks only. It provides no investment advice.

![At $40 per share, entering 2,500 million shares instead of 25 million multiplies the calculated market cap by 100. Restoring the share count passes.](docs/demo.en.svg)

## Try it in 30 seconds

Extract the full ZIP and open a terminal in the folder containing `demo.py`. Use Python 3.12+ with the standard library. No account, API key, model or agent is required. Substitute `python3` or `py -3.12` if needed.

```sh
python -B demo.py
```

The [synthetic case](examples/case.json) measures shares in millions. The demo changes `shares_millions` from `"25"` to `"2500"` while leaving reported market cap at $1 billion. The calculated value becomes $100 billion, a $99 billion gap. The `market cap (millions)` check reports the difference as `99000.00`.

The demo uses the real checker in a temporary copy. Expect **PASS → FAIL → PASS** (checker exits `0 → 1 → 0`). The demo itself exits `0` when all three outcomes match. It restores only the sample copy and leaves your originals alone.

## Where it fits

|Question|How to check|
|---|---|
|Do both quotes, the share count and market cap agree?|Use the [input conventions](references/model.md) and align timestamps and share units.|
|Do the tail, bear, base and bull cases add up?|Check EPS times P/E, scenario ordering, weights and the weighted target. The sample gives `47.20`.|
|Are the sources independent and the assumptions credible?|Apply the [review worksheet](references/review.md) to original disclosures. Different labels may point to the same provider.|

The script supports single-currency P/E scenarios with positive EPS. Use a separate model for losses, multiple currencies or discounted cash flow. It does not parse full PDFs, fetch quotes or recommend trades.

## Check your own work

From the full repository root, inspect the sample JSON and run the checker directly.

```sh
python -B scripts/check.py examples/case.json
```

Copy [case.json](examples/case.json) outside the checkout. Supply quotes, shares, scenarios and weights as decimal strings. Set your own tolerances. Replace the last argument with your copy’s path.

Inspect `timezone_name` first. Without a timezone database only the name format is checked. Confirm the trading day, source independence and underlying assumptions separately.

The checker returns `0 PASS` for the configured checks, `1 FAIL` for a discrepancy and `2 INVALID` for an input, path or execution problem.

## Models and agents

The checker runs locally in Python. The instructions are plain text. With GPT, Claude, Gemini, DeepSeek or Qwen, use a client that can read the selected files and run Python if you want executed results. A text-only chat can discuss the material you share. No model-specific performance or automatic activation was tested.

Put [SKILL.md](SKILL.md), `scripts/`, `references/` and `examples/` directly inside `financial-report-auditor/`. Check for an existing skill of the same name first. Avoid copying `.git` or nesting the ZIP’s version folder.

|Client|Expected project path|How to find it|
|---|---|---|
|[Codex CLI](https://learn.chatgpt.com/docs/build-skills)|`.agents/skills/financial-report-auditor/SKILL.md`|`/skills` or `$financial-report-auditor`|
|[Claude Code](https://code.claude.com/docs/en/skills)|`.claude/skills/financial-report-auditor/SKILL.md`|`/financial-report-auditor`|
|[Gemini CLI](https://geminicli.com/docs/cli/skills/)|`.gemini/skills/financial-report-auditor/SKILL.md`|`/skills reload` then `/skills list`|

**Verification scope** — Codex CLI `0.180.0-alpha.5.1` on Windows listed this skill in an isolated project via [skills/list](https://learn.chatgpt.com/docs/app-server). The Python checks ran separately. Claude Code and Gemini CLI paths follow their documentation. These clients, Cursor and Trae have no end-to-end test here. Gemini CLI also recognizes `.agents/skills/`, so use only one location.

**After installing in Codex CLI**, run this from your test project root.

```sh
python -B .agents/skills/financial-report-auditor/scripts/check.py .agents/skills/financial-report-auditor/examples/case.json
```

Example prompt

> $financial-report-auditor Recompute market cap and the four scenarios in the sample case.json. Include the command, exit code and differences. Separate arithmetic errors from source gaps and debatable assumptions.

## Privacy and contributing

Use trusted local UTF-8 JSON. The checker does not use the network, edit your source files or run commands found in its input. Agents may send context to a provider. Limit access to the files you intend to share. Keep private inputs outside the checkout. Paths, identifiers, figures and hashes may appear in logs.

Run `python -B -m unittest discover -s tests -v` from the full repository. When changing rules, test both accepted and rejected inputs. For feedback, include the version, a minimal synthetic example, command, expected and actual exit codes. Keep credentials, private reports and customer data out of public issues. [Report vulnerabilities privately](https://github.com/sleeeeeepy-adam/financial-report-auditor/security/advisories/new).

[MIT](LICENSE) covers the code and documentation we can license. Check rights to inputs and third-party material separately.
