# Phase 1: text and language layer

**Built.** The existing verified word table (layer a) is now joined to eight dictionaries (layer b).
For any of the 77,881 words you can ask for every attested meaning of its root, oldest source first:

```sql
SELECT word, root, meanings FROM word_meanings WHERE surah = 21 AND ayah = 30;
```

| Dictionary | Author's death (AH) | Share of rooted Qur'anic words covered |
|---|---|---|
| al-ʿAyn | 170 | 89.5 % |
| al-Ṣiḥāḥ | 393 | 91.8 % |
| Maqāyīs al-lugha | 395 | 97.5 % |
| al-Gharībayn | 401 | 77.7 % |
| al-Mufradāt | 502 | 90.2 % |
| Lisān al-ʿArab | 711 | 98.6 % |
| Tāj al-ʿArūs | 1205 | 48.7 % (source copy is incomplete) |
| Lane (English) | 1293 | 98.0 % |

346,412 meaning statements for 1,643 roots.

**Two measures of polysemy made by classical scholars themselves** (so not by us):

* **Ibn Fāris** states how many *base meanings* a root has ("two origins: one …, the other …").
  Read for 1,375 roots; 34 of 34 spot-checked entries matched his words.
* **Ibn al-Jawzī** and **al-ʿAskarī** count how many meanings a *word* has across the Qur'an
  (310 and 200 words).

**Limits.** Arabic dictionaries do not number their meanings, so for them one sentence counts as one
statement, which measures article length as much as polysemy. Only the scholars' own counts above are
used as polysemy in tests. Tāj al-ʿArūs is incomplete and is not used for tests. A dictionary written
centuries later can record meanings that are newer than the Qur'an; the date is kept with every row.

**Public / private.** Counts are in `data/processed/kg/`. Dictionary text stays local
(licence: non-commercial, share-alike).
