"""Study S3 (prereg/S3_modern_senses_old_books.md): are "scientific" word senses in the early books?"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

from .common import PRIVATE, RAW, RESULTS, ROOT, SEED, norm, root_ar, root_key, save_json
from .spelling import words_with_modern
from .study_sets import term_regex

EARLY_DICTS = ["ayn", "sihah", "maqayis"]
SEEN = {"51:47", "21:30", "23:14", "78:7", "21:33", "15:22", "57:25", "24:43", "41:11"}
WINDOW = 15


def run(reps_a: int = 10000, reps_b: int = 5000) -> dict:
    claims = pd.read_csv(ROOT / "prereg/lists/sense_claims.csv")
    claims["sense_rx"] = [term_regex(x.split("|")) for x in claims.sense_words]
    claims["key"] = [root_key(r) for r in claims.root]          # already Arabic letters
    w = words_with_modern()
    w["key"] = [root_key(root_ar(r)) if isinstance(r, str) else None for r in w.root]

    # ---- H3a: is the sense in the root's entry in any of three dictionaries finished by 400 AH? ----
    L = pd.read_parquet(PRIVATE / "lex_sense.parquet")
    L = L[L.dict.isin(EARLY_DICTS)]
    entry = L.groupby("root_key").sense_text.apply(lambda s: norm(" ".join(s)))
    entry = entry[entry.index.isin(set(w.key.dropna()))]          # Qur'anic roots only
    size = entry.str.split().str.len()
    tenth = pd.qcut(size.rank(method="first"), 10, labels=False)
    hit = np.array([[bool(rx.search(t)) for t in entry] for rx in claims.sense_rx])
    at = {k: i for i, k in enumerate(entry.index)}
    own = np.array([hit[i, at[k]] if k in at else False for i, k in enumerate(claims.key)])
    rng = np.random.default_rng(SEED)
    null = np.zeros(reps_a)
    for i, k in enumerate(claims.key):
        pool = np.flatnonzero((tenth == tenth.iloc[at[k]]).to_numpy() & (entry.index != k)) if k in at else np.arange(len(entry))
        null += hit[i, rng.choice(pool, reps_a)]
    null /= len(claims)
    share = own.mean()
    # control 1: sense words shuffled between claims
    others = [[hit[i, at[k]] for j, k in enumerate(claims.key) if k in at and k != claims.key[i]] for i in range(len(claims))]
    seen = claims.verse.isin(SEEN).to_numpy()
    res = {"claims": len(claims), "H3a": {"share_attested": round(float(share), 3), "null_share": round(float(null.mean()), 3),
           "p_one_sided": (1 + int((null >= share).sum())) / (reps_a + 1)},
           "H3a_control_shuffled_claims": round(float(np.mean([np.mean(x) for x in others])), 3),
           "H3a_seen_verses": [int(own[seen].sum()), int(seen.sum())], "H3a_unseen_verses": [int(own[~seen].sum()), int((~seen).sum())]}

    # ---- H3b: do tafsirs before 700 AH use the sense next to the word? -----------------------------
    works = pd.read_csv(ROOT / "data/processed/kg/tafsir_works.csv").set_index("work").death_ah
    t = pd.read_parquet(PRIVATE / "tafsir.parquet")
    t = t[t.work.map(works) < 700].reset_index(drop=True)
    res["tafsirs_before_700"] = int(t.work.nunique())
    on: dict[tuple, list[int]] = {}
    for i, (s, a, b) in enumerate(zip(t.surah, t.ayah_from, t.ayah_to)):
        for x in range(a, b + 1):
            on.setdefault((s, x), []).append(i)
    cache: dict[int, list[str]] = {}
    kw = w.dropna(subset=["key"])
    forms = {k: set(g.form) | set(g.modern) for k, g in kw.groupby("key")}      # old and modern spelling

    def strip(x):
        return re.sub("^[وفبلك]?(ال)?", "", x)
    bare = {k: v | {strip(x) for x in v if len(strip(x)) >= 3} for k, v in forms.items()}

    def authors(rx, key, verse) -> set[str]:
        """Authors who write a sense word within 15 words of a word of this root, on this verse."""
        good, fs = set(), bare[key]
        for i in on.get(verse, []):
            if t.work[i] in good:
                continue
            if i not in cache:
                cache[i] = norm(t.text[i]).split()
            ws = cache[i]
            for j, x in enumerate(ws):
                if x in fs or strip(x) in fs:
                    # the root word itself is taken out, so it cannot count as its own explanation
                    left, right = ws[max(0, j - WINDOW): j], ws[j + 1: j + 1 + WINDOW]
                    if rx.search(" ".join(left)) or rx.search(" ".join(right)):
                        good.add(t.work[i])
                        break
        return good

    v = w.groupby(["surah", "ayah"]).agg(n=("form", "size"), keys=("key", lambda s: list(dict.fromkeys(s.dropna())))).reset_index()
    v["fifth"] = pd.qcut(v.n.rank(method="first"), 5, labels=False)
    freq = w.key.value_counts()
    vkeys = {(s, a): k for s, a, k in zip(v.surah, v.ayah, v["keys"])}
    vfifth = {(s, a): f for s, a, f in zip(v.surah, v.ayah, v.fifth)}
    rows, null_b = [], np.zeros(reps_b)
    use = np.flatnonzero(own)
    for i in range(len(claims)):
        c = claims.iloc[i]
        verse = tuple(map(int, c.verse.split(":")))
        who = authors(c.sense_rx, c.key, verse)
        alt = [x for x, ks in vkeys.items() if c.key in ks and x != verse]
        kind = "same root elsewhere"
        if alt:
            alt = [alt[z] for z in rng.permutation(len(alt))[:200]]
            tests = [len(authors(c.sense_rx, c.key, x)) >= 2 for x in alt]
        else:
            kind = "random verse"
            cand = [x for x, f in vfifth.items() if f == vfifth[verse] and vkeys[x] and x != verse]
            alt = [cand[z] for z in rng.permutation(len(cand))[:200]]
            tests = [len(authors(c.sense_rx, min(vkeys[x], key=freq.get), x)) >= 2 for x in alt]
        if own[i]:
            null_b += rng.choice(np.array(tests, float), reps_b)
        rows.append({"id": c.id, "verse": c.verse, "root": c.root, "modern_claim": c.modern_claim, "in_early_dictionary": bool(own[i]),
                     "authors_before_700": len(who), "earliest_author_death": min((int(works[x]) for x in who), default=None),
                     "works": " ".join(sorted(who, key=works.get)), "control_kind": kind, "control_share": round(float(np.mean(tests)), 3),
                     "read_before_test": bool(seen[i])})
    tab = pd.DataFrame(rows)
    used = (tab.authors_before_700 >= 2).to_numpy()
    s = used[use].mean(); null_b /= len(use)
    res["H3b"] = {"attested_claims": len(use), "share_used_by_2_authors": round(float(s), 3), "null_share": round(float(null_b.mean()), 3),
                  "p_one_sided": (1 + int((null_b >= s).sum())) / (reps_b + 1)}
    for name, q in (("seen", seen), ("unseen", ~seen)):
        res[f"H3b_{name}_verses"] = [int((used & own & q).sum()), int((own & q).sum())]
    for kind, g in tab[tab.in_early_dictionary].groupby("control_kind"):
        res[f"H3b_by_control: {kind}"] = {"claims": len(g), "share": round(float((g.authors_before_700 >= 2).mean()), 3), "null_share": round(float(g.control_share.mean()), 3)}

    # ---- control 2: pre-Islamic poetry (reported, not tested) ----------------------------------------
    poems = [norm(p.read_text(encoding="utf-8")).split() for p in (RAW / "openiti").glob("*Diwan*")]
    pw, ps = [], []
    for c in claims.itertuples():
        n = k = 0
        for ws in poems:
            for j, x in enumerate(ws):
                if x in bare[c.key] or strip(x) in bare[c.key]:
                    n += 1
                    k += bool(c.sense_rx.search(" ".join(ws[max(0, j - WINDOW): j])) or c.sense_rx.search(" ".join(ws[j + 1: j + 1 + WINDOW])))
        pw.append(n); ps.append(k)
    tab["poetry_uses_of_root"], tab["poetry_uses_near_sense"] = pw, ps
    res["poetry_claims_with_sense_near_root"] = int(sum(x > 0 for x in ps))
    out = RESULTS / "S3"; out.mkdir(parents=True, exist_ok=True)
    tab.to_csv(out / "claims.csv", index=False)
    save_json(res, out / "results.json")
    # human check sheet: every claim with dictionary context and up to 2 tafsir contexts
    sheet = []
    for i, c in claims.iterrows():
        if c.key in at and own[i]:
            e = entry.iloc[at[c.key]]; m = c.sense_rx.search(e)
            sheet.append((c.id, c.verse, c.root, c.modern_claim, "dictionary", e[max(0, m.start() - 120): m.end() + 120]))
        verse = tuple(map(int, c.verse.split(":")))
        for name in sorted(authors(c.sense_rx, c.key, verse), key=works.get)[:2]:
            for z in on[verse]:
                if t.work[z] == name:
                    ws = cache[z]
                    for j, x in enumerate(ws):
                        if x in bare[c.key] or strip(x) in bare[c.key]:
                            part = " ".join(ws[max(0, j - WINDOW): j + WINDOW + 1])
                            if c.sense_rx.search(part):
                                sheet.append((c.id, c.verse, c.root, c.modern_claim, name, part)); break
                    break
    pd.DataFrame(sheet, columns=["id", "verse", "root", "modern_claim", "source", "context"]).assign(
        sense_really_there="", plain_or_special_sense="", notes="").to_csv(PRIVATE / "review/S3_senses.csv", index=False)
    return res


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=1))
