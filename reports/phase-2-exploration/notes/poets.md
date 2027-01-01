# Poets and centuries

These findings count all 140,017 records of the dataset by 247 poets, including prose. Centuries are
lunar Hijri and follow the year of death.

## Poets

The 10 largest poets hold 28.6% of all records (`share_top_10`), and the Gini coefficient of records
per poet is 0.62, so the corpus is far from evenly shared. Phase 1 shows the same from two sides:
[records per poet](../../phase-1-data-audit/figures/report_poets.png) and the
[size groups](../../phase-1-data-audit/tables/poet_size_groups.csv), where 26 poets have fewer than
20 records while 36 poets with 1,000 or more hold 77,743.

## Centuries

The [chart](../figures/poems_by_century.png) shows that the centuries are very uneven: the 11th has
the most records (25,718) and the 3rd only 25. The number of poets does not follow the amount of
text, since the 14th century has the most poets (39) and the 7th has 19,646 records from only 16.

**The 3rd, 4th and 15th centuries are too small to compare fairly with the others.** Each has fewer
than 1,000 records (25, 888 and 623), and the 3rd and 15th also have only 7 and 3 poets.

## Dates

About 46% of all records belong to poets whose date is not confirmed, and about 81% in the 7th
century, so comparisons over time are approximate. No poet has an unknown century.

The numbers by century are in [centuries.csv](../tables/centuries.csv), and the two measures in
[imbalance.csv](../tables/imbalance.csv).
