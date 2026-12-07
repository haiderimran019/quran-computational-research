# binomial_pair_relations_v1 (D7 blind pair coding). Prompts fixed before any coding

Input: `binomial_pair_relations_v1_input.csv`. It has 564 rows, one per D5 majority-order pair
type. The two members are shown as A and B, in a random order (seed 20261208), and the rows are
shuffled. The input carries no information about Quranic order.

Three independent agents get the same input file. None of them may open `results/`, `docs/`,
`src/` or `tests/`, or any other coder's output.

## Coder A and coder B (same prompt, run separately)

> For each pair of Arabic nouns (shown by English gloss as A and B), judge three relations
> between the two referents in the world or in ordinary religious and moral understanding. Do
> not judge which order sounds familiar in any text.
> 1. `earlier`: does one typically come first in time, in a natural sequence or in a process
>    (birth before death, sowing before harvest, morning before evening, cause of a sequence)?
>    Answer A, B or neither.
> 2. `cause`: does one typically cause, produce, give rise to or serve as the source of the
>    other (rain → plants, sin → punishment, father → son)? Answer A, B or neither.
> 3. `greater`: is one clearly greater in rank, power, size, scope or importance (Lord > servant,
>    heavens > earth in scope, prophet > people, the whole > its part)? Answer A, B or neither.
> Be conservative: answer neither unless the relation is clear without context.

Output: `binomial_pair_relations_v1_coderA.csv` and `..._coderB.csv`, with columns
`pair_id,earlier,cause,greater`, values in {A,B,neither}.

## Coder G (leakage probe)

> For each pair, guess which order the two words usually take when they are joined with "and" in
> the Quran: A first, B first, or unknown if you do not know. Answer unknown unless you
> specifically recall the phrase.

Output: `binomial_pair_relations_v1_guess.csv`, with columns `pair_id,guess` and values in
{A,B,unknown}.

## v2 clean recheck (added after the v1 run, post hoc)

The v1 run showed that the leakage guesser G got the Quranic order right in 97.5 % of the pairs
it answered, 98 % even for single-token types. The v1 glosses carry sample word forms such as
"(and the earth | ...)", and the conjunction "and" attaches to the second noun: in 225 pairs only
the second member's gloss shows "and", against 66 for the first. `binomial_pair_relations_v2_clean_input.csv`
keeps the same pair_id and the same A/B assignment, but gives only the head gloss (text before the
first " (") and drops the `type` and lemma columns. Fresh coders A2, B2 and G2 get the v1 prompts unchanged.
Outputs: `binomial_pair_relations_v2_coderA.csv`, `_v2_coderB.csv`, `_v2_guess.csv`. The v2 results
are a robustness check labelled exploratory_recoded; the v1 consensus stays the spec's primary result.
