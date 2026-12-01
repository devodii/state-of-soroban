# Roadmap, days 3 to 6 (written 2026-12-01)

The goal is one product that makes the Stellar Expert explorer something people cannot do without. A browser extension called **stellar-expert-xray** (its own repo, `devodii/stellar-expert-xray`) adds small icons straight onto the page, next to every contract link, and shows facts from our data in a popover on hover. It is not a popup. It works on the page.

Everything in the plan reads the same static registry, so each day compounds on the one before.

## Status (2026-12-01)

Day 3 is built and released.

- Repo: https://github.com/devodii/stellar-expert-xray (public, CI green: lint, typecheck, tests, extension build, Storybook build).
- Release: v0.1.0, an attested zip you load unpacked. The downloaded zip was tested in Chrome against the live explorer.
- Registry: https://devodii.github.io/stellar-expert-xray/registry/ (128 shards, snapshot of 14,209 contracts from 6,153 repos).
- What it does today: a chip with the repo count beside every contract with references, a hover popover, a card at the top of contract pages, and function calls formatted as an indented tree with a raw switch. Works on contract, transaction and account pages, testnet and mainnet, light and dark, and follows in-app navigation without a reload.
- Every choice, and every bug found on the live site, is logged in the repo's `decisions.md`.

Next: Day 4 (the pull request check), Day 5 (the same overlay on github.com), Day 6 (the open dataset and the handover note). Open before then: refreshing the registry without the local database, and widening coverage by scouting contract IDs the index has not seen.

## Why this, from our data

- 4,014 of 9,210 Soroban repos link to stellar.expert (29,220 links), so it is where developers already are.
- 2,284 mainnet and 9,411 testnet contract IDs are referenced by public repos (14,209 IDs in all, from 6,153 repos). 332 mainnet IDs are referenced by two or more repos and the most shared one by 136.
- Only 13 repos link its contract validation page, and only 7% of the mainnet IDs we see are near a repo that uses the explorer's build workflow. This is not the same as "unverified", we never checked the explorer's own status.
- Nothing is wrong enough in the explorer itself to fix, so we add context around it. Details in `docs/data/stellar-expert-usage.csv`.

## The days

| Day | Build | Where it lives | Reads |
|---|---|---|---|
| 3 | The registry plus the explorer overlay, an icon beside every contract link with a popover on hover | Chrome extension on stellar.expert | The registry, and Inferara Dev Tools by address for decompiling |
| 4 | A pull request check that looks at contract IDs in a diff and warns on IDs we have never seen and IDs placed in a file for the wrong network | GitHub Action | The registry |
| 5 | The same overlay on github.com, next to contract IDs in READMEs, code and pull requests, because 54% of mainnet references live in docs | Same extension, new surface | The registry |
| 6 | Publish the registry as an open dataset with a schema and a handover note for Inferara | GitHub Pages | The registry |

After day 6 the overlay grows to the other pages: assets, liquidity pools, accounts. The hub idea is that every entity on the page gets a small icon with facts only we can know.

## Rules decided for the overlay (do not break these)

- Facts only. Say "referenced by N public repos" and how (docs, frontend, Rust, config). Never say owner, never score, never rank, never judge. Same promise as better-scf.
- No probe results and no vulnerability flags on a public page. That would disclose findings, including two mainnet contracts nobody has been told about yet, and the probes only reach about a third of a contract.
- Anyone can make a repo that names any contract ID, so a repo list is a claim and not proof. Show it as references, sorted by evidence, never as the builder.
- Take the network from the explorer URL (`/explorer/public/` or `/explorer/testnet/`). Our own network label per reference is noisy, the most referenced contract appears under four labels.
- Audit links only when a contract can be matched to a portal report with proof, never by repo name guessing.
- Do not use the Stellar Expert API as a data source (project rule). The extension only reads the page it is on.

## How the page is hooked

The explorer renders every contract link as `a.account-address` with the full ID in the `title` attribute and `href="/explorer/{network}/contract/C..."`. The page is a single page app, so the extension watches for route changes and new nodes. Hook on the href and title, not on layout. Use a shadow DOM for our UI. The explorer sets its theme as CSS variables (`--color-bg`, `--color-text`, `--color-primary`, switched by `data-theme="day|night"`), and custom properties pass through a shadow root, so the overlay follows their theme with no copied colours. Their ui-framework and explorer are MIT licensed (studied in `~/Desktop/raven-work/stellar-expert`, never pushed).

## Data

- Source of truth is the `registry` stage here (`uv run state-of-soroban run --only registry`). It writes `out/registry/` as 128 shards named by the second and third characters of the contract ID, about 28 KB each, plus `index.json`.
- Shard entry per contract: networks seen, repo count, counts by kind of reference, and the top five repos (not forks first, then stars) with kinds, stars, last push.
- The registry is a snapshot built from the local database. Nightly refresh on GitHub is not possible until the indexer runs on Actions, so snapshots are pushed by hand for now.
- Coverage grows in two ways. First by feeding more discovery into the same index. Second by scouting for IDs the index has not seen, through the projects that already track Stellar repos such as Stellar Light, and through GitHub code search for the contract ID. Anything found is added to the next snapshot, the extension never calls them live.

## Conventions for the extension repo

Copy better-scf: pnpm workspace with `apps/*` and `packages/*`, WXT with React and SCSS modules, Storybook for every component, Biome plus Prettier, changesets, release as a GitHub release you load unpacked, a privacy page that lists exactly what leaves the device, and a "what it will never do" section. Components are `Name/Name.tsx`, `Name.module.scss`, `Name.stories.tsx`, `index.ts`. Handover target is Inferara, so keep it small and documented.

## Open questions

- Where the registry is hosted so Inferara can own it (a data repo with Pages is the likely answer).
- Whether Stellar Light has a way to look up contracts or only repos.
- What the popover shows for a contract with no references (probably nothing, no empty card).
