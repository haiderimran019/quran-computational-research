# S3: Does "scientific matching" work on pre-Islamic poetry too?

**Written 2026-12-22, before any S3 code.** Seen beforehand: that the poetry files hold about 37,000 raw words, and
the format of two of them. Not seen: any match in either text.

* **Question.** Some writers match verses to modern science by choosing, from all dictionary meanings, the one that
  fits. A method like that needs a control text. We test **the method**, not the Qur'an.
* **Texts.** Qur'an (Tanzil), and the 15 pre-Islamic diwans in OpenITI. Same letters-only spelling. Units: 10 words in a row.
* **Root finder.** One program for both texts, using only Ibn Faris' root list, never the Qur'an's own annotation. It must agree
  with the Qur'anic annotation on at least 60 % of rooted words, or the study stops.
* **Two ways to match a concept.** *Strict:* the word's root is in the concept's root list. *Flexible:* or Ibn Faris'
  article on that root contains one of the concept's gloss words.
* **Facts.** 24 pairs of concepts true in general science, written from school science topics and not from miracle
  literature. The list is in the Appendix, frozen here. A unit "contains" a fact if two different words match its two concepts.
* **Scrambled facts.** The same concepts paired wrongly (1,000 re-pairings, no true pair allowed). They
  show how often pure chance pairs match.
* **Main measure.** For each text, S = log(rate of true facts / rate of scrambled facts), flexible matching.
  D = S(Qur'an) - S(poetry).
* **Main test.** Predicted: no real difference. Interval by bootstrap over blocks of 20 units.
  * 90 % interval inside +-log(1.25): **equivalent**. The method is no more "successful" on the Qur'an.
  * 95 % interval excludes 0: **different**; report the direction.
  * Otherwise: **inconclusive**, and we say so.
  * For the Holm list, p is the equivalence p (larger of the two one-sided bootstrap p-values).
* **Secondary.** Growth from strict to flexible in each text; share of units matching at least one true fact and at
  least one scrambled fact; al-Khalil's dictionary instead of Ibn Faris; units of 7 and 15 words.
* **Could mislead if** read as "poetry equals the Qur'an" or as proof or disproof of revelation. It says nothing on either.

## Appendix: concepts (roots | gloss words) and facts

```
sun     شمس | الشمس
moon    قمر هلل | القمر الهلال
star    نجم كوكب | النجم النجوم الكوكب
sky     سمو | السماء
earth   ارض | الارض
mountain جبل طود | الجبل الجبال
sea     بحر يمم | البحر
river   نهر | النهر
water   موه | الماء
rain    مطر غيث ودق | المطر الغيث
cloud   سحب غيم مزن | السحاب الغيم
wind    ريح روح | الريح الرياح
thunder رعد | الرعد
lightning برق | البرق
fire    نور نار | النار
heat    حرر | الحر
cold    برد | البرد
light   ضوا نور | الضوء النور
shadow  ظلل | الظل
night   ليل | الليل
day     نهر يوم | النهار
plant   نبت | النبات النبت
tree    شجر | الشجر الشجره
fruit   ثمر | الثمر
seed    حبب بذر | الحب البذر
animal  دبب نعم | الدابه الدواب
bird    طير | الطير الطاير
bone    عظم | العظم العظام
blood   دمو | الدم
flesh   لحم | اللحم
skin    جلد | الجلد
eye     عين بصر | العين البصر
womb    رحم | الرحم
milk    لبن | اللبن
iron    حدد | الحديد
dust    ترب غبر | التراب الغبار
motion  جري سير | الجري السير
turning دور | الدوران يدور
split   شقق | الشق
spread  وسع بسط | السعه البسط
```

Facts: sun-light, sun-heat, moon-light, moon-turning, star-light, earth-turning, sky-spread, mountain-split,
cloud-rain, wind-cloud, lightning-thunder, sea-cloud, rain-river, water-plant, light-plant, seed-tree,
wind-seed, tree-fruit, bone-blood, womb-blood, blood-milk, blood-iron, skin-heat, fire-heat.

## Amendments

**2026-12-22, before any matching was run.** Only root-finder accuracy had been seen (69 % on rooted words; the gate was 60 %).

1. The Qur'an text is Tanzil's *simple clean* edition, because the poetry files use modern spelling too.
2. Letters-only spelling turns ماء (water) into ما (what). So water words are recognised by their hamza, in both
   texts, and all other words of one or two letters are skipped.
3. Qur'an quotations and poetry lines inside Ibn Faris' articles are removed before looking for gloss words.
4. Units do not cross a surah or a poem.
