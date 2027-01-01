# Distinctive words of poets and centuries

Each poet is compared with the 60 other poets together, using the content words of `text_clean` in the 53,372 candidate ghazals. The score is the weighted log-odds ratio with the whole corpus as prior (Monroe, Colaresi and Quinn, 2008). A high score means that the poet uses the word more than the others do, and that there is enough text to be sure. The tables have the 20 highest words of [each poet](../tables/distinctive_words_poets.csv) and [each century](../tables/distinctive_words_centuries.csv), and the [chart](../figures/distinctive_words.png) shows six poets.

Signatures have not been removed, so that their effect is visible.

## Pen names

**The most distinctive word of 60 of the 61 poets is their signature, or a part of it.** The gap to the next word is often large: "حافظ" scores 22.4 for Hafez and the best other word, apart from "حافظا", scores 3.6. Rumi's highest words, "شمس" and "تبریز", are the name of Shams of Tabriz, which he uses instead of a name of his own. The exception is Habib, whose pen name "حبیب" is not in his list.

Most of the top words of the centuries are pen names too. Without #17, a classifier could reach a good score by reading signatures.

## Themes

Once the pen names are ignored, some poets have a clear set of subjects:

| Poet | Words | Subject |
|---|---|---|
| `bidel` | رنگ، نفس، وهم، آیینه، هستی، حیرت | Illusion and existence |
| `saeb` | صدف، گوهر، شبنم، دریا، سنگ | Images from nature |
| `shahnematollah` | سرمست، رندان، خرابات، جام، میخانه | Mystical wine |
| `ashofte` | علی، حیدر، مرتضی، نجف، مدح | Praise of Ali |
| `jahan` | هجران، فراق، وصل، جفا، نگار | Separation from the beloved |

`forooghi` ("ناصرالدین") and `sahab` ("فتحعلی") name the kings they praise. Between centuries, "رنگ", "آیینه", "موج" and "حیرت" mark the 12th, and "رقیب", "سگ", "بتان" and "غم" the 10th.

For many poets with few ghazals, the scores after the pen name are below 3. Those words are weak evidence.

## Typing differences

Several words are distinctive because of how they are written, not what they mean:

- **Words joined to the next one:** "بعشق" and "بجهان" for `asiri`, "بچشم" and "بصد" for `taleb`, "میکند" for `feyz` and `vaez`, "ودل" and "وزلف" for `bolandeghbal`.
- **Older spellings:** "آنک", "چونک" and "زانک" for `moulavi`, where others have "آنکه".
- **Errors:** "نرا", "گونی", "تونی" and "نیغ" for `khojandi` look like "ترا", "گویی", "تویی" and "تیغ" with wrong dots, as from a scan.
- **Split words:** "یی" for `taleb`, `khajoo` and `ahli`, which is an ending left alone.

Cleaning does not remove these. They come from an edition or a typist, so a classifier can use them to recognise the source instead of the poet, as [typing_habits.md](typing_habits.md) also warns.

## Interpretation

Sorting the words into these three groups was done by reading the tables, not by a rule. "خوهد" for `seyf` could be the poet's own dialect or the spelling of the edition.
