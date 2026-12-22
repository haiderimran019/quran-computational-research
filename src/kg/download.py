"""Download every Knowledge Graph source into data/raw/kg (never committed).

Run:  .venv-embed/bin/python -m src.kg.download            # fetch what is missing, then check
      .venv-embed/bin/python -m src.kg.download --lock     # (maintainer) write the checksum file

Each source is pinned to a version where the publisher allows it. After the download the SHA-256
of every file is compared with data/raw_kg.lock.json, so silent changes upstream are noticed.
Licences and credits: data/SOURCES.md.

Lane's Lexicon is a git repository, so fetch it once by hand:
      git clone https://github.com/eliyahu-freedman/arabic-lexicon data/raw/kg/lexicon/arabic-lexicon
      git -C data/raw/kg/lexicon/arabic-lexicon checkout cc7ee70
"""
from __future__ import annotations

import json
import sys
import urllib.request

from .common import RAW, ROOT, sha256

LOCK = ROOT / "data" / "raw_kg.lock.json"

HF = "https://huggingface.co/datasets"
HADITH = "https://raw.githubusercontent.com/fawazahmed0/hadith-api/df57907be35291c91ad6a6691180e22ca9920784"
OITI = "https://raw.githubusercontent.com/OpenITI"

TRANSLATIONS = {
    "en": "sahih pickthall yusufali arberry hilali shakir qarai maududi daryabadi",
    "ur": "maududi jalandhry junagarhi ahmedali kanzuliman jawadi najafi qadri",
    "fa": "makarem fooladvand", "tr": "diyanet yazir", "id": "indonesian", "fr": "hamidullah",
    "de": "bubenheim", "es": "cortes", "ru": "kuliev", "bn": "bengali", "hi": "hindi", "ms": "basmeih",
}
COLLECTIONS = ["bukhari", "muslim", "abudawud", "tirmidhi", "nasai", "ibnmajah", "malik"]
# OpenITI texts: folder (by death century), book id, version id
OPENITI = """0175AH 0170KhalilFarahidi.Cayn JK000930-ara1
0400AH 0395IbnFarisQazwini.MucjamMaqayis JK008008-ara1
0525AH 0502RaghibIsbahani.Mufradat JK001150-ara1
0725AH 0711IbnManzurIfriqi.LisanCarab Shamela0001687-ara1.mARkdown
0600AH 0597IbnJawzi.NuzhatAcyun JK007134-ara1
0400AH 0395AbuHilalCaskari.WujuhWaNazair Shamela0037586-ara1"""


def targets() -> list[tuple[str, str]]:
    """(url, path under data/raw/kg) for every file."""
    out = []
    for i in range(3):
        out.append((f"{HF}/MohamedRashad/Quran-Tafseer/resolve/a0c0045fd6085114f052bb671289609c190f1574/"
                    f"data/train-0000{i}-of-00003.parquet", f"tafsir/train-0000{i}-of-00003.parquet"))
    out.append((f"{HF}/islamlab/arabic-lexicons/resolve/d45078265d478d4e997b0866395d03d0da3624df/"
                "train-00000.parquet", "lexicon/islamlab.parquet"))
    out.append((f"{HADITH}/info.json", "hadith/info.json"))
    for c in COLLECTIONS:
        for lang in ("ara", "eng"):
            out.append((f"{HADITH}/editions/{lang}-{c}.min.json", f"hadith/{lang}-{c}.min.json"))
    for lang, names in TRANSLATIONS.items():
        for n in names.split():
            out.append((f"https://tanzil.net/trans/?transID={lang}.{n}&type=txt-2", f"translations/{lang}.{n}.txt"))
    for f in ("modules.json config.json config_sentence_transformers.json sentence_bert_config.json special_tokens_map.json "
              "tokenizer_config.json tokenizer.json 1_Pooling/config.json model.safetensors").split():
        out.append(("https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2/resolve/"
                    f"e8f8c211226b894fcb81acc59f3b34ba3efd5f42/{f}", f"models/minilm/{f}"))
    import csv
    meta = RAW / "poetry" / "openiti_meta.csv"
    if not meta.exists():
        meta.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(f"{OITI}/kitab-metadata-automation/master/output/"
                                   "OpenITI_Github_clone_metadata_light.csv", meta)
    books = {line.split()[1] for line in OPENITI.splitlines()}
    for r in csv.DictReader(open(meta, encoding="utf-8"), delimiter="\t"):
        jahili = "JAHILI" in r["tags"]                 # pre-Islamic poetry: our main control text
        if r["status"] == "pri" and (r["book"] in books or jahili):
            out.append((r["url"], "openiti/" + r["url"].split("/")[-1]))
    return out


def main() -> None:
    for url, rel in targets():
        path = RAW / rel
        if path.exists() and path.stat().st_size > 0:
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        print("fetch", rel)
        tmp = path.with_suffix(path.suffix + ".part")  # a half-finished file never looks finished
        urllib.request.urlretrieve(url, tmp)
        tmp.rename(path)
    sums = {rel: sha256(RAW / rel) for _, rel in targets()}
    if "--lock" in sys.argv:
        LOCK.write_text(json.dumps(sums, indent=1, sort_keys=True) + "\n")
        print("lock written:", len(sums), "files")
        return
    known = json.loads(LOCK.read_text())
    changed = [k for k, v in sums.items() if known.get(k) != v]
    print("files:", len(sums), "| changed since lock:", changed or "none")


if __name__ == "__main__":
    main()
