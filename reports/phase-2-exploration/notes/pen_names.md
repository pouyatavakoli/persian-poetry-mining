# Removing pen names

`remove_pen_names` removes the names in [pen_names.csv](../../../src/poetry_mining/resources/pen_names.csv) from all 53,372 candidate ghazals, whoever wrote them. Names that are also ordinary words are removed only in the last two couplets. The numbers are in [pen_names_summary.csv](../tables/pen_names_summary.csv), and [pen_names.csv](../tables/pen_names.csv) has every poet.

## Before and after

- Before, 88.5% of the ghazals have one of their poet's own names in the last two couplets. After, 0%.
- **The 0% only shows that the function does what it should.** Both shares use the same list, so a signature that is missing from the list is not counted.
- 56,723 names were removed from 48,095 ghazals. This is 0.9% of all words. No line was left empty.
- The share before is lowest for `habib` (10%), `anvari` (35%), `sanaee` (42%) and `moulavi` (47%). Eight endings without a listed name were read for `habib` and for `anvari`. None was signed in the eight by `habib`, and one was in the eight by `anvari`: "انوریت", a form that the list does not have.

## Reading 30 removals

30 removals were drawn at random (seed 42) and read with the last two couplets of their ghazal. They are in [pen_names_sample.csv](../tables/pen_names_sample.csv).

**6 of the 30 were ordinary words, not signatures.**

| Poem | Removed | Meaning there |
|---:|---|---|
| 38264 | نور | light |
| 61814 | جهان | world |
| 99320 | کمال | perfection |
| 109674 | فیض | abundance |
| 122959 | وحشی | wild |
| 113793 | جهان | world. The poet is Jahan, so it may also be a play on the name |

The first five are the names of other poets. This is the price of treating all poems alike: 8,041 of the 56,723 removed names (14%) belong to another poet. Most of them are probably ordinary words, but a few are poets who name each other.

## Limits

- Forms that are not in the list stay in the text, such as "عطارم" for `attar` and "بقاسم" for `ghasem`.
- Ambiguous names stay in the text before the last two couplets, also where they are a signature.
- "جهان" and "نور" are common words, so the endings of all poets lose a little of their meaning.
- One reader judged the 30 removals, from the text alone.
