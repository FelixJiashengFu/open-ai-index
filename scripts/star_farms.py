"""
Star-farm detector.

A star floor stops empty repositories, but not one product page uploaded to hundreds of accounts that
all end up with nearly the same number of stars. Keyword lists only catch the last campaign, so this
module looks for the shape such a campaign leaves in the catalog instead. The result describes a
group: it is a reason to leave the repos out of a catalog, not proof about any single account.

1. Template clusters. Repos that share one description template, or one exact topic set, are grouped.
   A cluster is a farm when it is big (>= MIN_CLUSTER repos), spread over many accounts
   (>= MIN_OWNERS), young as a group, and its star counts are implausibly uniform
   (75th / 25th percentile <= MAX_STAR_SPREAD). Organic look-alikes, such as plugins for one host
   application, fail the last test by a wide margin: their stars spread over orders of magnitude.
2. Marker topics. A topic used almost only by farm repos (>= MARKER_PURITY of its uses) marks the
   campaign. Another repo of the same period that carries two markers joins the farm, as does one
   marker on an account that mass-produces marked repos.

Curated seeds, JOSS papers and trusted AI organisations are never flagged. Neither is a repo created
long before the campaign started, so a vendor's genuine older SDK survives its own marketing.
"""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from datetime import date
from typing import Any, Iterable

MIN_CLUSTER = 12
MIN_OWNERS = 8
MAX_STAR_SPREAD = 1.6
MIN_TOPICS_FOR_SET = 6
TEMPLATE_PREFIX = 48
MARKER_MIN_USES = 15
MARKER_PURITY = 0.75
FLOOD_OWNER_REPOS = 10  # one marker is enough for an account with this many marked repos
CAMPAIGN_LEAD_DAYS = 60

_WORD_RE = re.compile(r"[^\W\d_]+", re.UNICODE)


def description_template(desc: str) -> str:
    """Letters-only prefix, so "307 models ... $0.0085" and "309 models ... $0.0090" share a template."""
    words = " ".join(_WORD_RE.findall((desc or "").lower()))
    return words[:TEMPLATE_PREFIX] if len(words) >= TEMPLATE_PREFIX else ""


def _quantile(sorted_vals: list[int], q: float) -> float:
    if not sorted_vals:
        return 0.0
    pos = q * (len(sorted_vals) - 1)
    lo = int(pos)
    hi = min(lo + 1, len(sorted_vals) - 1)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (pos - lo)


def _ordinal(iso: str) -> int | None:
    try:
        return date.fromisoformat((iso or "")[:10]).toordinal()
    except ValueError:
        return None


def _is_farm(cluster: list[dict[str, Any]]) -> bool:
    if len(cluster) < MIN_CLUSTER:
        return False
    owners = {r["full_name"].split("/", 1)[0].lower() for r in cluster}
    if len(owners) < MIN_OWNERS:
        return False
    stars = sorted(int(r.get("stars") or 0) for r in cluster)
    q1, q3 = _quantile(stars, 0.25), _quantile(stars, 0.75)
    return q3 <= max(1.0, q1) * MAX_STAR_SPREAD


def detect_star_farms(
    records: Iterable[dict[str, Any]],
    protected: set[str] | None = None,
    trusted_owners: set[str] | None = None,
) -> tuple[set[str], list[dict[str, Any]]]:
    """Return (lower-cased names of farm repos, one report entry per campaign).

    `records` are GitHub records with full_name, desc, stars, topics and created_date.
    """
    protected = {p.lower() for p in (protected or set())}
    trusted = {o.lower() for o in (trusted_owners or set())}
    pool = [
        r
        for r in records
        if r["full_name"].lower() not in protected and r["full_name"].split("/", 1)[0].lower() not in trusted
    ]

    topics_of = {r["full_name"].lower(): {str(t).lower() for t in r.get("topics") or []} for r in pool}
    topic_uses = Counter(t for ts in topics_of.values() for t in ts)
    common = {t for t, n in topic_uses.items() if n >= MARKER_MIN_USES}
    by_template: dict[str, list[dict[str, Any]]] = defaultdict(list)
    by_topics: dict[frozenset[str], list[dict[str, Any]]] = defaultdict(list)
    for r in pool:
        tpl = description_template(r.get("desc") or r.get("description") or "")
        if tpl:
            by_template[tpl].append(r)
        # Rare topics, such as a slug of the repo's own name, do not define the set
        shared = frozenset(topics_of[r["full_name"].lower()] & common)
        if len(shared) >= MIN_TOPICS_FOR_SET:
            by_topics[shared].append(r)

    farm: dict[str, dict[str, Any]] = {}
    for cluster in list(by_template.values()) + list(by_topics.values()):
        if _is_farm(cluster):
            for r in cluster:
                farm[r["full_name"].lower()] = r
    if not farm:
        return set(), []

    # Grow each campaign through its marker topics until nothing new joins
    markers: set[str] = set()
    farm_uses: Counter[str] = Counter()
    for _ in range(6):
        farm_uses = Counter(t for k in farm for t in topics_of[k])
        markers = {t for t, n in farm_uses.items() if n >= MARKER_MIN_USES and n / topic_uses[t] >= MARKER_PURITY}
        # Campaign start per marker: the 5th percentile of creation dates, so one old repo does not move it
        starts: dict[str, int] = {}
        for t in markers:
            days = sorted(d for k, r in farm.items() if t in topics_of[k] and (d := _ordinal(r.get("created_date") or "")) is not None)
            if days:
                starts[t] = int(_quantile(days, 0.05))
        by_owner = Counter(r["full_name"].split("/", 1)[0].lower() for r in pool if topics_of[r["full_name"].lower()] & markers)
        before = set(farm)
        for r in pool:
            key = r["full_name"].lower()
            hits = topics_of[key] & markers
            if not hits:
                continue
            created = _ordinal(r.get("created_date") or "")
            known = [starts[t] for t in hits if t in starts]
            in_campaign = created is None or not known or created >= min(known) - CAMPAIGN_LEAD_DAYS
            if not in_campaign:
                farm.pop(key, None)
            elif len(hits) >= 2 or by_owner[key.split("/", 1)[0]] >= FLOOD_OWNER_REPOS:
                farm[key] = r
        if set(farm) == before:
            break

    # Report one entry per campaign: repos are grouped by their most widespread marker topic
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in farm.values():
        hits = topics_of[r["full_name"].lower()] & markers
        label = max(sorted(hits), key=lambda t: farm_uses[t]) if hits else description_template(r.get("desc") or "") or "unlabelled"
        groups[label].append(r)
    report = []
    for label, items in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        stars = sorted(int(r.get("stars") or 0) for r in items)
        report.append({
            "marker": label,
            "repos": len(items),
            "owners": len({r["full_name"].split("/", 1)[0].lower() for r in items}),
            "stars_p25": round(_quantile(stars, 0.25), 1),
            "stars_p75": round(_quantile(stars, 0.75), 1),
            "samples": sorted(r["full_name"] for r in items)[:3],
        })
    return set(farm), report
