# Poems that share couplets

If one copy of a poem is used for training and another for testing, the score is too good. This task gives such poems the same `group_id`, so that the split (#19) can keep them together. It covers the 53,372 candidate ghazals. The numbers are in [shared_couplets_summary.csv](../tables/shared_couplets_summary.csv).

## Exact matches

- 1,003 couplets occur in more than one ghazal, and connect 406 pairs of ghazals. Spaces are ignored, and so are couplets of fewer than 20 letters.
- 322 of the 406 pairs are by one poet. Between two poets, Khaju and Amir Khosrow share the most couplets, 31. [shared_couplets.csv](../tables/shared_couplets.csv) has every pair of poets.
- One shared couplet is enough to join two ghazals. The rule of two couplets was not needed, because no group has more than 50 ghazals.

## Near copies

Exact matching misses a couplet if one letter differs. To see how much it misses, each ghazal was compared with all ghazals of other groups by its words (TF-IDF and cosine similarity), and its most similar one was kept.

- 50 pairs have a similarity of at least 0.6.
- 19 of them have at least 0.7. Their groups were joined.

The list is in [near_copies.csv](../tables/near_copies.csv). The highest is 0.955, two ghazals by Ghasem.

## Result

**399 groups have more than one ghazal, and the largest has 5.** They hold 818 ghazals, 1.5% of the candidates. The other 52,554 ghazals are each their own group.

## Reading 20 pairs

20 of the 406 pairs were drawn at random (seed 42) and read. The pairs are in [shared_couplets_sample.csv](../tables/shared_couplets_sample.csv).

| Likely cause | Pairs | Poems |
|---|---:|---|
| Two versions of one ghazal | 8 | 3641 and 3796, 45848 and 45929, 46108 and 46128, 46400 and 46401, 47073 and 47103, 100313 and 100340, 135405 and 135446, 135442 and 135483 |
| The poet uses one couplet in two ghazals | 7 | 3490 and 3491, 5365 and 5396, 5366 and 5396, 41235 and 41236, 53301 and 53302, 55383 and 55384, 57236 and 57237 |
| Disputed authorship | 4 | 4853 and 11642, 19519 and 38794, 61121 and 70792, 62148 and 127711 |
| Quotation | 1 | 2590 and 78264 |

- In the disputed pairs, most of the shorter ghazal is also in the other one. In two of them the signature is swapped, such as "معرفت خسرو ز پیر عشق جوی" and "معرفت خواجو ز پیر عشق جوی". At most one of the two labels can be right, so these ghazals are also label errors for the classifier.
- The quotation is Feyz, who rewrites a ghazal by Hafez and signs it himself.

## Limits

- The causes are judgements from the text alone. No edition was consulted, and a second reader has not checked them.
- Only the most similar ghazal of each one was looked at, so a ghazal with several near copies may have more pairs than counted.
- Pairs between 0.6 and 0.7 stay in separate groups.
