"""Download the translations used by D12 and D13 into data/restricted/translations/.

The texts are NOT committed (licences vary; many are verbatim-only or non-commercial). This
script makes the analyses reproducible: it fetches the same files from the open
fawazahmed0/quran-api collection on GitHub and checks them against the SHA-256 sums recorded
when they were first used (2026-12-20). A mismatch means the upstream file changed.

Run: python scripts/fetch_translations.py
"""
from __future__ import annotations

import hashlib
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "data" / "restricted" / "translations"
BASE = "https://raw.githubusercontent.com/fawazahmed0/quran-api/1/editions/{}.min.json"

SHA256 = {
    "eng_abdelhaleem.json": "0c31a611f9e88bd87eed3eae3d488e9faa0bd4373d62bb6359a321664a0749a3",
    "eng_abdullahyusufal.json": "139ad8298114e56acc85fa194cc818c01db19edcba8608fdad561415389336bd",
    "eng_abdulmajiddarya.json": "94fed0ff7843f9d7613773b92a8772e5df0f9d5ce2c8809253dd816ff90e90d1",
    "eng_abulalamaududi.json": "47939f2b6d4be57ee42c3d9ff1eb2f7de3ef85587beea132c6dee3d7a3dddb4b",
    "eng_ahmedali.json": "d35b31f4e1547e569a45458bc69ff3f6566e1679b340c0a691f2005875e4daef",
    "eng_aishabewley.json": "26bf8f84d0ef45369ab0e3d49860a1820a01789350984140c9437827aa9f7aad",
    "eng_ajarberry.json": "4a7ff9a6d99c45b195c3a6a6b8390b580d4f84859687e39263bb68010cbb91bf",
    "eng_aliquliqarai.json": "a666021ca8eb79bb24a79e422c61e8cece36eda884c41071742e64b2944d1c90",
    "eng_aliunal.json": "5cec4aed39b299e2f6f76ff198152594372306dd211a79650cf1b4d751f60f5f",
    "eng_drlalehbakhtiar.json": "36789bf9cefc4a8daf00be59ee98bf7f4ba70f72e3650732f556577a3c33b053",
    "eng_edwardhenrypalm.json": "6513aa2b54fbef73d25e24d786e1d1c10584690c9ec581e7c6aa8caaa3a7534e",
    "eng_georgesale.json": "64d6914416bc3db5fc98be690852f70764a8775c09f75c1de1730068aa9f0e90",
    "eng_johnmedowsrodwe.json": "523cde1948b2bf1109c7e36944b36592cec4ed8eeb3d05736f66b46eb24350e6",
    "eng_literal.json": "72f70be31b855e7f730a110320afdcd3a42e35b5b28c72e9458362536162844c",
    "eng_mohammadhabibsh.json": "e72c3b86ad84d97826b3cdbd13037c292e4d6c8ebd5838e3c0a8728b18fcc189",
    "eng_mohammedmarmadu.json": "0dbb55fa4daeb93aa6bc030441aec750ebf6a5d5235d0f4695f1f30666a72107",
    "eng_muhammadasad.json": "4b210f1cb3e02bc057d82e22bd17703da8eec5ed79c383bbfc03ab85759d6a8c",
    "eng_muhammadmahmoud.json": "e236f31192bf13f1c384af699e5c5742f87ef5b80d9f0651e0c53431ae3053ec",
    "eng_muhammadsarwar.json": "19dfd1515af2adb555060732ee9fb8783e94cfe5944590daf78321bb1e655e84",
    "eng_muhammadtaqiudd.json": "76c446026c81a94f795a79b7ebd647d29c7f712de5608fbd90ac151203f3ed44",
    "eng_mustafakhattabg.json": "3212ccf98c71d5d72a8010dedea82c7ec2eae334dddb33a939fa793ad76cedec",
    "eng_njdawood.json": "33349f8308eaa45e151dc3da7d17d2e41ba8e419533765e7040379fbb73e1c1b",
    "eng_rowwadtranslati.json": "e677772d838d923ef87a5ac39b59fe91b8c11b3ceaf90ca58709fd072b74c891",
    "eng_safikaskas.json": "d07d31abb161c0075e130edf8dbc03f00a724e772178189b567ce923c05c2845",
    "eng_safiurrahmanalm.json": "b7dc187cd98d4948a8905e16cbf006b2ce2857398068bad3bfdf19a5b29b9054",
    "eng_talalitani.json": "e350741efd066aa04dace31402a46eadd4e38732159c099dd36afcc512111631",
    "eng_thestudyquran.json": "7a2ff7c82ec1a18d95ad21f66b783baa88acab3e2579e0666bc76043b084c7d8",
    "eng_ummmuhammad.json": "2b151ae6829e1edff538189a5ec8b102e00eaae820bbc343df53a605ec5f463f",
    "eng_wahiduddinkhan.json": "9352656d3be42ec686f28c5bfff50e59a4fb667d0d3168e9431121f75fff2d62",
    "eng_yusufaliorig.json": "f447534acb33d57c449aebf50ac72b054ce18d95222ef8de38c3ec80ca48c45b",
    "urd_abulaalamaududi.json": "2f5f30cdf91a9326b2887bfa3a4953652aef2dceed5e9223164bdba4896cec88",
    "urd_ahmedali.json": "749ec05b6d6e0ab08889950383597504cb0fc908cfce2ca8436945dce41204c3",
    "urd_fatehmuhammadja.json": "59527141f0a5463ae20a7f3ecb85e1e10b15d6661e914842f0abfd9db0e847ff",
    "urd_mahmoodulhassan.json": "7bcb05512b9fcf5a9f1dff0de2d9867b63156f74fa4090800b5eabe68e4c0ef7",
    "urd_muhammadhussain.json": "c51043a4b2d8cb78ee80344d123107cfacc577867225c138357cc506e711c043",
    "urd_muhammadjunagar.json": "0b52f8fc6c894a61de8efa788530bccbcf0847e7d5fa5ee9a4141fb66d74e070",
    "urd_muhammadkaramsh.json": "b5a7a64fd43a6e7a09e4d7522d639e1373d9ca2841845dd7d766693cc3bb31e2",
    "urd_muhammadtahirul.json": "c8b84d192f8ac1ab5db439f711a447553cb211e6af9b456bb6c776d26f2c3e51",
    "urd_muhammadtaqiusm.json": "b738fe70b82979cc5f41991277390aaa945b8a2869d1746debe1f9543e332158",
    "urd_syedzeeshanhaid.json": "6d7b27239d9b3dc2c65c0a01c91421b9bc8ae1165b4b8ef5fff79d17ac938f67",
}


def main() -> int:
    DEST.mkdir(parents=True, exist_ok=True)
    bad = 0
    for fname, want in SHA256.items():
        ed = fname[:-5]
        url = BASE.format(ed.replace("_", "-", 1))
        path = DEST / fname
        if not path.exists():
            with urllib.request.urlopen(url, timeout=120) as r:
                path.write_bytes(r.read())
        got = hashlib.sha256(path.read_bytes()).hexdigest()
        status = "ok" if got == want else "CHANGED"
        bad += got != want
        print(f"{status:8} {fname}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
