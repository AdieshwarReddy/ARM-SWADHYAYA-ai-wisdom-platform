"""Leakage-free train/validation/test partitioner grouped by paraphrase_group_id."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class DatasetSplits:
    """Strictly separated train, validation, and test partitions."""

    train: list[dict]
    val: list[dict]
    test: list[dict]


def load_annotations(path: Path) -> list[dict]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def _group_bucket(group_id: str, seed: int = 42) -> int:
    digest = hashlib.sha256(f"{seed}:{group_id}".encode("utf-8")).hexdigest()
    return int(digest[:8], 16) % 100


def split_without_paraphrase_leakage(
    records: list[dict],
    seed: int = 42,
) -> DatasetSplits:
    """Assign entire paraphrase groups deterministically to train (~65%), val (~15%), or test (~20%)."""
    group_ids = sorted({r["paraphrase_group_id"] for r in records})
    group_to_split: dict[str, str] = {}

    # Deterministic ranked hash ensures balanced group counts even on ~17 groups.
    ranked = sorted(group_ids, key=lambda gid: _group_bucket(gid, seed))
    n = len(ranked)
    n_test = max(3, round(n * 0.22))
    n_val = max(2, round(n * 0.18))

    for idx, gid in enumerate(ranked):
        if idx < n_test:
            group_to_split[gid] = "test"
        elif idx < n_test + n_val:
            group_to_split[gid] = "val"
        else:
            group_to_split[gid] = "train"

    train, val, test = [], [], []
    for rec in records:
        target = group_to_split[rec["paraphrase_group_id"]]
        if target == "train":
            train.append(rec)
        elif target == "val":
            val.append(rec)
        else:
            test.append(rec)

    verify_no_leakage(train, val, test)
    return DatasetSplits(train=train, val=val, test=test)


def verify_no_leakage(train: list[dict], val: list[dict], test: list[dict]) -> None:
    """Assert zero paraphrase_group_id or normalized query overlap across partitions."""
    t_g = {r["paraphrase_group_id"] for r in train}
    v_g = {r["paraphrase_group_id"] for r in val}
    te_g = {r["paraphrase_group_id"] for r in test}
    assert t_g.isdisjoint(v_g) and t_g.isdisjoint(te_g) and v_g.isdisjoint(te_g), (
        "Paraphrase group leakage detected across splits!"
    )

    t_q = {r["user_query"].strip().lower() for r in train}
    v_q = {r["user_query"].strip().lower() for r in val}
    te_q = {r["user_query"].strip().lower() for r in test}
    assert t_q.isdisjoint(v_q) and t_q.isdisjoint(te_q) and v_q.isdisjoint(te_q), (
        "Exact query leakage detected across splits!"
    )

