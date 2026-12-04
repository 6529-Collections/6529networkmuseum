# Repository guidance

Read `README.md`, `docs/record-model.md`, `docs/accession-standard.md`, and `docs/stream-interoperability.md` before changing records.

Read `INDEX.md` before starting work. Before ending any substantive research or design turn, save conclusions and unresolved questions to a canonical file or dated `notes/wip/` file and update `INDEX.md`. Do not rely on task context as the only copy of working reasoning.

- The Museum displays every work it holds. Give each held work public display derivatives and a public page with zoom, full-screen viewing, and a link to the token's media. Rights records state copyright and terms for reuse and credit. Never make display depend on them, hold a derivative back pending permission, or list display as an open question. See [RIGHTS.md](RIGHTS.md#display-of-the-collection).
- Never infer accession from wallet custody, a transfer, an airdrop, or a Wave `WINNER` label.
- Never infer governance adoption from a vote total; record the live API status and observation time.
- Treat corrections as append-only amendments with `supersedes`; do not silently rewrite a historical assertion.
- Keep public and restricted records separate. This repository is public-record safe even if its GitHub visibility changes.
- Use stable Museum identifiers. Do not encode artist, collection, chain, or wallet information in accession numbers.
- Use CAIP-19-shaped citations for on-chain objects and preserve title/custody/rights as separate facts.
- Match 6529Stream's record envelope and museum profiles wherever the same concept exists. Record any unavoidable divergence in `docs/stream-interoperability.md`.
- Run `python scripts/bootstrap_validate.py` before committing until the indexed complete schema and manifest tooling lands. Once present, run the complete validator and manifest check as well.
- Treat `docs/implementation-roadmap.md` and `notes/wip/orchestration-ledger.md` as the durable task handoff. Append material status changes before ending a work session.
- Keys and Gates is currently selected but unminted. Do not assign a contract, token ID, custody event, or accession number until primary mint evidence exists.
- The Casey Reas seven-work group is a completed donation requiring accession documentation; record any incomplete accession gate explicitly instead of downgrading the donation to a proposal.
- OpenSea rarity metrics are not admissible. Generative trait analysis must use the Museum's published NextGen-compatible method, source snapshot, configuration, and deterministic result set.

## Writing

Before writing or editing any text, run `6529-writer guide --voice <voice>` and follow it; run `6529-writer check --diff origin/main` before you hand over.

- [`.6529-writer.json`](.6529-writer.json) sets the voice of each file. Public records under `records/**/public/` and the institutional-practice publications are curatorial. `AGENTS.md`, `.github/`, `.claude/` and `tests/` are developer. Every other page is technical.
- Install the release the repository pins: `pip install "git+https://github.com/6529-Collections/6529-writer@v0.10.0"`.
- The `Writing` check on pull requests is advisory. It is not a required check.
