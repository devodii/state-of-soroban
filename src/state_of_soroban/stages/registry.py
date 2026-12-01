import logging
import shutil
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

from state_of_soroban.config import ROOT
from state_of_soroban.registry.feed import ContractEntry, Index, RepoRef, Shard
from state_of_soroban.runner import Context, stage
from state_of_soroban.sql_loader import load_sql
from state_of_soroban.workflow import Stage

log = logging.getLogger("state_of_soroban")


@stage("registry.contracts")
async def contracts(context: Context, _: Stage) -> None:
    config = context.workflow.registry
    suffixes = {kind: tuple(values) for kind, values in config.suffixes.items()}

    def kind_of(path: str) -> str:
        lowered = path.lower()
        return next(
            (kind for kind, values in suffixes.items() if lowered.endswith(values)),
            "other",
        )

    rows = await context.pool.fetch(load_sql("registry_refs"))
    by_contract: dict[str, dict[str, RepoRef]] = defaultdict(dict)
    networks: dict[str, set[str]] = defaultdict(set)
    for row in rows:
        networks[row["contract_id"]].add(row["network"])
        reference = by_contract[row["contract_id"]].setdefault(
            row["repo"],
            RepoRef(
                repo=row["repo"],
                kinds=[],
                stars=row["stars"] or 0,
                pushed=row["pushed"],
                fork=row["is_fork"],
            ),
        )
        for kind in sorted({kind_of(path) for path in row["paths"]}):
            if kind not in reference.kinds:
                reference.kinds.append(kind)

    shards: dict[str, dict[str, ContractEntry]] = defaultdict(dict)
    repo_names: set[str] = set()
    for contract_id, references in by_contract.items():
        ranked = sorted(
            references.values(),
            key=lambda ref: (ref.fork, -ref.stars, ref.repo),
        )
        kinds: dict[str, int] = defaultdict(int)
        for reference in ranked:
            for kind in reference.kinds:
                kinds[kind] += 1
        repo_names.update(reference.repo for reference in ranked)
        shards[contract_id[1:3]][contract_id] = ContractEntry(
            networks=sorted(networks[contract_id]),
            repos=len(ranked),
            kinds=dict(sorted(kinds.items())),
            top=ranked[: config.top_repos],
        )

    out = Path(ROOT / config.out_dir)
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    now = datetime.now(UTC)
    for key, entries in shards.items():
        (out / f"{key}.json").write_text(
            Shard(generated_at=now, contracts=entries).model_dump_json() + "\n"
        )
    counts: dict[str, int] = defaultdict(int)
    for values in networks.values():
        for network in values:
            counts[network] += 1
    index = Index(
        generated_at=now,
        contracts=len(by_contract),
        repos=len(repo_names),
        shards={key: len(entries) for key, entries in sorted(shards.items())},
        networks=dict(sorted(counts.items())),
    )
    (out / "index.json").write_text(index.model_dump_json(indent=2) + "\n")
    context.items += len(by_contract)
    log.info(
        "registry: %s contracts from %s repos in %s shards, written to %s",
        len(by_contract),
        len(repo_names),
        len(shards),
        out,
    )
