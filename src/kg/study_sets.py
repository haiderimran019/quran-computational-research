"""Frozen verse groups and matching helpers shared by the Phase 6 studies (see prereg/).

Nothing here looks at an outcome. Do not edit after the pre-registrations are committed.
"""
from __future__ import annotations

import re

import pandas as pd

from .common import ROOT, norm

# "Core nature": concrete natural things. Left out on purpose: sky/earth alone (mostly the formula 'the
# heavens and the earth'), worlds, numbers, heart/hearing/sight, life/death, fire, months and years.
CORE = {
    "cosmology_astronomy": ["celestial_body", "celestial_motion", "celestial_phenomenon",
                            "celestial_structure", "cosmic_origin"],
    "earth_science": ["mountain", "water", "water_body", "water_chemistry", "soil", "seismic"],
    "botany": None, "zoology": None, "meteorology": None,
    "human_biology": ["embryology"], "time_cycles": ["day_night"],
    "materials_chemistry": ["biological_substance"],
}
# Legal control: verses holding a root of family, trade, worship or criminal law (Buckwalter, QAC)
LEGAL_ROOTS = set("Tlq wrv nkH Swm rbw byE Hjj wSy rDE xmr srq zny fdy".split())


def verse_groups() -> pd.DataFrame:
    """One row per verse: group = nature / legal / plain / other, plus length in words."""
    m = pd.read_csv(ROOT / "data/processed/natural_world_mentions.csv")
    core = [d in CORE and (CORE[d] is None or s in CORE[d]) for d, s in zip(m.domain, m.subdomain)]
    nature, any_nature = set(zip(m[core].surah, m[core].ayah)), set(zip(m.surah, m.ayah))
    w = pd.read_csv(ROOT / "data/processed/unified_morphology_word_dataset.csv", low_memory=False)
    legal = set(zip(*w[w.root.isin(LEGAL_ROOTS)][["surah", "ayah"]].values.T))
    v = w.groupby(["surah", "ayah"]).size().reset_index(name="n_words")
    v["group"] = ["nature" if x in nature else "other" if x in any_nature else "legal" if x in legal else "plain"
                  for x in zip(v.surah, v.ayah)]
    return v


def core_roots() -> set[str]:
    m = pd.read_csv(ROOT / "data/processed/natural_world_mentions.csv")
    core = [d in CORE and (CORE[d] is None or s in CORE[d]) for d, s in zip(m.domain, m.subdomain)]
    return set(m[core].root.dropna())


def term_regex(terms) -> re.Pattern:
    """Whole words only, allowing a one-letter Arabic prefix (w, f, b, l, k)."""
    return re.compile(r"(?<!\S)[وفبلك]?(?:" + "|".join(terms) + r")(?!\S)")


def science_terms() -> dict[str, list[str]]:
    d = pd.read_csv(ROOT / "prereg/lists/science_terms.csv")
    d["term"] = d.term.map(norm)
    return d.groupby("list").term.apply(list).to_dict()


if __name__ == "__main__":
    v = verse_groups()
    print(v.group.value_counts().to_dict(), "| median words:", v.groupby("group").n_words.median().to_dict())
    print("core roots:", len(core_roots()), "| terms:", {k: len(x) for k, x in science_terms().items()})
    c = pd.read_csv(ROOT / "prereg/lists/sense_claims.csv")
    for x in c.sense_words:
        re.compile(x)
    # every claimed root must really be in its verse
    from .common import root_ar, root_key
    w = pd.read_csv(ROOT / "data/processed/unified_morphology_word_dataset.csv", low_memory=False)
    have = {(s, a, root_key(root_ar(r))) for s, a, r in zip(w.surah, w.ayah, w.root) if isinstance(r, str)}
    print("claims:", len(c), "| root not in verse:",
          [(i, y, r) for i, y, r in zip(c.id, c.verse, c.root) if (*map(int, y.split(":")), root_key(r)) not in have])
