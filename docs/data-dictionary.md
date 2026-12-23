# Data dictionary

The source data is from [ganjoor/ganjoor-data](https://github.com/ganjoor/ganjoor-data). Its licence is CC BY-NC-SA 4.0: credit the source, no commercial use, and share adapted data under the same terms. The licence file was added on 20/12/2026, after the dataset version used here.

The audit writes five tables to `data/interim/audit/`, as CSV files in `tables/` and as SQLite tables in `work/audit.sqlite3`. IDs are stored as text. Unless a row says otherwise, an empty value means the source had none.

## How the records relate

```mermaid
erDiagram
    POET ||--o{ POEM : wrote
    POEM ||--o{ VERSE : contains
    POEM ||--o{ SECTION : "is divided into"
    POEM ||--o{ LITERARY_TAG : "is annotated with"
    POEM ||--o{ POEM_TAG : mentions
```

- A **poem** is one source file. Some "poems" are chapters of prose books.
- A **verse** is one line of text, usually a hemistich (half of a couplet). Two verses with the same `couplet_index` form a couplet.
- A **section** is a view of the poem, not a separate piece of text. A poem normally has one `WholePoem` section, and sections of other types can cover the same verses again. Do not add up section text.
- `poem_id` links every table to `poems`.

## poems

| Column | Meaning | Source |
|---|---|---|
| `poem_id` | Unique poem ID | `Id` |
| `category_id` | Book or collection the poem belongs to | `CatId` |
| `poet_id`, `poet`, `poet_slug` | Poet ID, display name and folder name | manifest, file path |
| `title`, `full_title`, `full_url` | Title, title with its path, address on ganjoor.net | same names |
| `source_name` | Digitisation source | `SourceName` |
| `metre_id`, `metre` | Metre recorded on the poem | `Metre` |
| `rhyme_letters` | Rhyme letters recorded on the poem | `RhymeLetters` |
| `metre_level`, `rhyme_level` | Where the value is recorded: `poem`, `section` (only there) or `none` | derived |
| `language` | Language tag of the poem | `Language` |
| `language_tags` | All language tags on the poem and its sections, separated by commas. Tags are sparse: empty means untagged, which usually but not always means Persian | derived |
| `text_kind` | `verse`, `prose`, `mixed`, or `empty` when there is neither verse nor prose (see below) | derived |
| `verse_words`, `prose_words`, `comment_words` | Words of each kind. They add up to `word_count_whitespace` | derived |
| `verse_count` | Number of verse records, including prose paragraphs and comments | derived |
| `couplet_count_observed` | Distinct couplet numbers | derived |
| `section_count`, `literary_tag_count`, `other_tag_count` | Number of linked records | derived |
| `char_count` | Characters in `text_raw`, including spaces | derived |
| `word_count_whitespace` | Words separated by spaces | derived |
| `persian_char_count` | Letters of the Arabic script. Since version 1.1 this excludes punctuation, digits and diacritics | derived |
| `digit_count` | Digits of any script | derived |
| `has_text`, `has_title` | 1 or 0 | derived |
| `text_sha256` | Fingerprint of `text_normalized`, used to find exact duplicates | derived |
| `relative_path` | Source file | derived |
| `text_raw` | Original text, one verse per line | `Verses` |
| `text_normalized` | Unified Persian letters and spacing. **Line breaks are lost** | derived |
| `text_model` | As above, without diacritics. **Line breaks are lost** | derived |
| `summary` | Summary. Most are marked by the source as AI generated | `PoemSummary` |

### Text kind

| Verse position | Counted as |
|---|---|
| `Right`, `Left` | Verse: first and second half of a couplet |
| `CenteredVerse1`, `CenteredVerse2` | Verse: centred lines, such as refrains |
| `Single` | Verse: mostly lines of free verse. A few are quotations or fragments inside prose books |
| `Paragraph` | Prose |
| `Comment` | Neither: treated as editorial text and ignored when choosing the kind |

A poem is `mixed` if it has both verse and prose words. To rebuild a poem with its line breaks, read `verses` in numeric `verse_order`.

## verses

| Column | Meaning | Source |
|---|---|---|
| `poem_id`, `poet`, `poet_id` | Links to the poem and poet | derived |
| `verse_order` | Position in the poem, from 1. Stored as text, so convert it to a number before sorting | `VOrder` |
| `position` | See the table above | `Position` |
| `couplet_index` | Couplet number, from 0 | `CoupletIndex` |
| `section_index` | First section containing the verse | `SectionIndex1` |
| `text_raw`, `text_normalized`, `text_model` | As in `poems` | `Text` |
| `char_count`, `word_count` | Length of the verse | derived |
| `has_summary` | 1 if the couplet has a summary | `CoupletSummary` |
| `is_empty` | 1 if there is no text | derived |

## sections

| Column | Meaning | Source |
|---|---|---|
| `poem_id`, `poet` | Links to the poem | derived |
| `section_index` | Section number within the poem, from 0 | `Index` |
| `section_type` | `WholePoem`, `Couplet`, `Band` or `BandCouplets` | `SectionType` |
| `verse_type` | Level of the section: `First`, `Second`, `Third` or `Forth` (spelt this way in the source) | `VerseType` |
| `poem_format` | Poetic form, such as `Ghazal` or `Robaee`. Mostly set on `WholePoem` sections | `PoemFormat` |
| `rhyme_letters`, `language` | Values recorded on the section | same names |
| `couplets_count_declared` | Couplet count given by the source | `CoupletsCount` |
| `metre_id` | Metre ID. Names are in the dataset's `metres.json` | `MetreId` |
| `plain_text_chars` | Length of the section text | `PlainText` |

## literary_tags

Literary devices, such as simile. Only a small part of the corpus is annotated.

| Column | Meaning | Source |
|---|---|---|
| `poem_id`, `poet` | Links to the poem | derived |
| `device_id` | Device. Names are in `literary-devices.json` | `DeviceId` |
| `couplet_index` | Couplet number, from 0. -1 means the whole poem | `CoupletIndex` |
| `uncertain` | Whether the annotator was unsure | `Uncertain` |
| `origin` | Who made the tag, such as `Editor` or `AcademicCorpus` | `Origin` |
| `machine_generated` | Whether it was made automatically | `MachineGenerated` |
| `parts_count` | Number of marked parts | `Parts` |

## poem_tags

People, places and dates mentioned in poems.

| Column | Meaning | Source |
|---|---|---|
| `poem_id`, `poet` | Links to the poem | derived |
| `couplet_index` | As in `literary_tags` | `CoupletIndex` |
| `person_id`, `location_id` | IDs in `people.json` and `locations.json` | same names |
| `date` | Date mentioned | `Date` |
| `machine_generated` | Whether it was made automatically | `MachineGenerated` |

## Source fields that are not extracted

| Where | Fields |
|---|---|
| Poem | `SourceUrlSlug` |
| Section | `Number`, `HtmlText`, `MetreRefSectionIndex`, full `PlainText` (only its length is kept) |
| Verse | `SectionIndex2` to `SectionIndex4`, text of `CoupletSummary` (only its presence is kept) |
| Literary tag | `SourceKey`, content of `Parts` |
| Other files | Poet biographies and dates, category titles and hierarchy, relations between people |

Poet dates and the category hierarchy are planned for Phase 2.
