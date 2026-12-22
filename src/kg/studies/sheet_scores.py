"""Score the first reading of the check sheets.  Run: PYTHONPATH=. .venv-embed/bin/python -m src.kg.studies.sheet_scores"""
import pandas as pd
from src.confirmatory.natural_world_period import ruling_frame
from src.kg.studies.tafsir_text import nature_verses
D="docs/review/kg/"; r=lambda f:pd.read_csv(D+f,encoding="utf-8-sig")
a=r("first_reading/S1_authority_names.csv"); print("S1",a.iloc[:,6].value_counts().to_dict()); print(a[a.name_found.eq("عطا")].iloc[:,6].value_counts().to_dict())
a=r("first_reading/S2_ruling_or_nature.csv"); q=ruling_frame(); q=set(q.index[q.astype(bool)]); n=nature_verses(); k=list(zip(a.surah,a.ayah))
a["prog_rul"]=[x in q for x in k]; a["prog_nat"]=[x in n for x in k]
print(pd.crosstab(a.prog_rul,a.gives_a_ruling_yes_no)); print(pd.crosstab(a.prog_nat,a.speaks_of_nature_yes_no))
a=r("first_reading/S3_flexible_matches.csv").merge(r("S3_key_do_not_open_first.csv"),on="id"); print(a.groupby("source")[["roots_right_yes_no","text_really_says_this_yes_no"]].agg(lambda s:(s=="yes").sum()),a.source.value_counts())
a=r("first_reading/S4_school_and_method_tags.csv"); print(a.iloc[:,6].value_counts(),a.iloc[:,7].value_counts())
a=r("first_reading/S5_urdu_kept_words.csv"); print(pd.crosstab(a.program_found.ne("nothing"),a.is_the_program_right_yes_no))
