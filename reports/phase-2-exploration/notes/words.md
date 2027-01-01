# Word frequencies and vocabulary

These findings count the words of `text_clean` in all 53,372 candidate ghazals. The numbers are in [word_summary.csv](../tables/word_summary.csv) and [minimum_counts.csv](../tables/minimum_counts.csv).

## Size

- The corpus has 6,910,743 words, and 98,613 of them are different.
- 48,626 words, or 49.3% of the vocabulary, occur only once. Together they make up 0.7% of the text.
- Function words make up 41.1% of the text.

## Zipf's law

The [chart](../figures/zipf.png) puts words in order, from the most frequent to the rarest, and shows how often each occurs. If Zipf's law held exactly, the line would be straight with a slope of -1: the word at rank 100 would be ten times as frequent as the word at rank 1,000.

The corpus follows this only roughly. The fitted slope over ranks 10 to 10,000 is -1.32, but the line bends. It falls slowly among frequent words (slope -0.93 for ranks 10 to 1,000) and fast among rarer ones (-1.56 for ranks 1,000 to 10,000). The fitted line follows the rarer words, because there are many more of them, and lies above the most frequent ones.

## Vocabulary growth

The [second chart](../figures/vocabulary_growth.png) reads the poems in random order and counts how many different words have appeared so far. At first almost every word is new, later few are. Half of the text already contains 69,637 words, 71% of the final vocabulary. The curve is close to Heaps' law with an exponent of 0.52: reading twice as much text gives about 1.4 times as many words.

It has not levelled off. In the last tenth of the text there are still about 7 new words in every 1,000, so new poems will always contain words that a model has not seen.

## Frequent content words

The [50 most frequent content words](../tables/top_content_words.csv) are mostly the shared vocabulary of the ghazal, such as "دل" (heart, in 35,558 ghazals), "جان" (soul), "عشق" (love) and "چشم" (eye). Two kinds of words are different:

- "صایب" is the pen name of Saeb, the poet with the most ghazals. It is in the list only because signatures have not been removed yet (#17).
- "دارد", "آید", "دارم" and "آمد" are verbs, and "دو" and "صد" are numbers. They are not in the list of function words, so they count as content words.

## Suggestion for later models

**Keep words that occur at least 5 times.** This leaves 27,516 of 98,613 words, but still covers 98.4% of the text. A minimum of 10 leaves 18,651 words and covers 97.6%, which is a good choice if memory is short. The count has to be made on the training data only.

## Guesses

- Part of the words that occur once are probably typing and scanning errors, or words joined by mistake, rather than rare vocabulary. This was not measured.
