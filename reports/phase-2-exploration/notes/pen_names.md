# Removing pen names

`remove_pen_names` removes the names in [pen_names.csv](../../../src/poetry_mining/resources/pen_names.csv) from all 53,372 candidate ghazals, whoever wrote them. Names that are also ordinary words are removed only in the last two couplets. The numbers are in [pen_names_summary.csv](../tables/pen_names_summary.csv), and [pen_names.csv](../tables/pen_names.csv) has every poet.

## Before and after

- Before, 89.2% of the ghazals have one of their poet's own names in the last two couplets. After, 0%.
- **The 0% only shows that the function does what it should.** Both shares use the same list, so a signature that is missing from the list is not counted.
- 57,211 names were removed from 48,432 ghazals. This is 0.9% of all words. No line was left empty.
- The share before is lowest for `habib` (10%), `anvari` (37%), `sanaee` (42%) and `moulavi` (47%). Eight endings of `habib` without a listed name were read, and none was signed.

## Reading 30 removals

30 removals were drawn at random (seed 42) and read with the last two couplets of their ghazal. They are in [pen_names_sample.csv](../tables/pen_names_sample.csv).

**9 of the 30 were ordinary words, not signatures.**

| Poem | Removed | Meaning there |
|---:|---|---|
| 47530 | رفیق | companion |
| 52725, 55747, 91090, 123825 | جهان | world |
| 53032 | کمال | perfection |
| 108285 | مسکین | poor |
| 131271 | اسیر | captive |
| 113269 | جهان | world, in a poem by Jahan |

The first eight are the names of other poets. This is the price of treating all poems alike: 8,075 of the 57,211 removed names (14%) belong to another poet. Most of them are probably ordinary words, but a few are poets who name each other.

A first sample, drawn before the list had all its forms, had 6 ordinary words in 30. With samples this small, the true share is uncertain.

## Forms of the names

Only whole words are removed, so a name with an ending ("عطارم"), a name joined to the word before it ("بقاسم", "راصایب") or a typing error ("حزبن") needs its own row. After a first removal, the endings were searched for words that contain a name of their poet or differ from it by one letter. 195 such forms were added to the list. Without them, 452 ghazals would still be signed. Words such as "جهانی" and "خموشی" were left out, because they are ordinary words.

## Limits

- Errors of more than one letter in a name are not found, and neither are signatures that do not use the name.
- Ambiguous names stay in the text before the last two couplets, also where they are a signature.
- "جهان" and "نور" are common words, so the endings of all poets lose a little of their meaning.
- One reader judged the 30 removals, from the text alone.
