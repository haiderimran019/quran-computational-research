# binomial_lemma_semantics_v1

Blind lemma-level coding for D6 (docs/nature_discovery.md). An independent agent coded each of
the 615 lemmas that occur in the D5 noun binomials. It saw only `binomial_lemma_semantics_v1_input.csv`:
lemma, root and up to three common English glosses, shuffled with seed 20261207. It never saw
pairs, word order or results.

* `valence`: +1 clearly good or desirable, -1 clearly bad or undesirable, 0 neutral or mixed.
  The coder was told to be conservative.
* `vertical`: high (typically above: sky, stars, birds, throne), low (typically below: earth,
  dust, the Fire), none otherwise.

Committed before any D6 test was run. This is one coder's judgment, with no second coder and no
agreement statistic.
