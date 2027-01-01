# Removing pen names

`remove_pen_names` removes the names in [pen_names.csv](../../../src/poetry_mining/resources/pen_names.csv) from all 53,372 candidate ghazals, whoever wrote them. Names that are also ordinary words are removed only in the last two couplets. The numbers are in [pen_names_summary.csv](../tables/pen_names_summary.csv), and [pen_names.csv](../tables/pen_names.csv) has every poet.

## Before and after

- Before, 88.3% of the ghazals have one of their poet's own names in the last two couplets. After, 0%.
- **The 0% only shows that the function does what it should.** Both shares use the same list, so a signature that is missing from the list is not counted.
- 56,105 names were removed from 47,954 ghazals. This is 0.9% of all words. No line was left empty.
- The share before is lowest for `habib` (10%), `moulavi` (31%), `anvari` (37%) and `sanaee` (42%). Eight endings of `habib` without a listed name were read, and none was signed.

## Reading 30 removals

30 removals were drawn at random (seed 42). A Persian speaker of the team read each with its verse and said whether the word is a signature. The answers are in [pen_names_sample.csv](../tables/pen_names_sample.csv).

**17 were signatures, 10 were ordinary words, and 3 were unclear.**

| Poem | Ordinary word | Meaning there |
|---:|---|---|
| 5136 | خمش | silent |
| 47530 | رفیق | companion |
| 52725, 55747, 91090, 123825 | جهان | world |
| 53032 | کمال | perfection |
| 108285 | مسکین | poor |
| 131271 | اسیر | captive |
| 113269 | جهان | world, in a poem by Jahan |

Most of these are the names of other poets. This is the price of treating all poems alike: 7,596 of the 56,105 removed names (14%) belong to another poet. With a sample of 30, the true share of ordinary words is uncertain.

The sample was drawn before the last changes to the list. "خمش" is no longer removed.

## Decisions about common words

- **"خمش", "خامش", "خاموش" and "خموش" (silent) are not in the list.** Rumi often ends a ghazal by telling himself to be silent, but the reader did not see it as a signature. It stays in the text as a habit of style, and can help a classifier to recognise Rumi.
- **The names of Shams of Tabriz are in the list,** because Rumi signs with them.
- **"اسیر" (captive) and "نور" (light) stay in the list.** Other poets lose an ordinary word, but without this `shahrestani` and `noorali` could be recognised by name.

## Forms of the names

Only whole words are removed, so a name with an ending ("عطارم"), a name joined to the word before it ("بقاسم", "راصایب") or a typing error ("حزبن") needs its own row. After a first removal, the endings were searched for words that contain a name of their poet or differ from it by one letter. 190 such forms were added to the list. Without them, 436 ghazals would still be signed. The reader checked the 10 most doubtful ones. 5 were not names and were left out, and 5 were unclear and are removed only in the last two couplets. Words such as "جهانی" and "خموشی" were left out, because they are ordinary words.

## Limits

- Errors of more than one letter in a name are not found, and neither are signatures that do not use the name.
- Ambiguous names stay in the text before the last two couplets, also where they are a signature.
- "جهان" and "نور" are common words, so the endings of all poets lose a little of their meaning.
- One reader judged the removals, mostly from one verse each. The clear forms were not read a second time.
