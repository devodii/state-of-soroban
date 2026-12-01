from datetime import date, datetime

from pydantic import BaseModel


class RepoRef(BaseModel):
    repo: str
    kinds: list[str]
    stars: int
    pushed: date | None
    fork: bool


class ContractEntry(BaseModel):
    networks: list[str]
    repos: int
    kinds: dict[str, int]
    top: list[RepoRef]


class Shard(BaseModel):
    generated_at: datetime
    contracts: dict[str, ContractEntry]


class Index(BaseModel):
    generated_at: datetime
    contracts: int
    repos: int
    shards: dict[str, int]
    networks: dict[str, int]
