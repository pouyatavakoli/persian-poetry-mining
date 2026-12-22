---
marp: true
theme: default
paginate: true
size: 16:9
footer: "GANJOOR · DATA MINING · PHASE 1"
style: |
  :root {
    --navy: #10263d;
    --blue: #245779;
    --gold: #d6a84f;
    --ink: #1c2d3d;
    --muted: #617386;
    --paper: #f7f8fa;
    --line: #dce3e9;
  }
  section {
    box-sizing: border-box;
    width: 1280px;
    height: 720px;
    padding: 54px 64px 48px;
    background: var(--paper);
    color: var(--ink);
    font-family: "Aptos", "Inter", "Segoe UI", sans-serif;
    font-size: 23px;
    line-height: 1.32;
  }
  h1 {
    color: var(--navy);
    font-size: 1.78em;
    line-height: 1.12;
    letter-spacing: -0.035em;
    margin: 0 0 24px;
    padding-bottom: 13px;
    border-bottom: 3px solid var(--gold);
  }
  h2 { color: var(--blue); font-size: 1.18em; margin: 0 0 12px; }
  h3 {
    color: var(--blue);
    font-size: .82em;
    letter-spacing: .09em;
    text-transform: uppercase;
    margin: 0 0 12px;
  }
  p { margin: 0 0 13px; }
  ul, ol { margin: 8px 0 0; padding-left: 1.15em; }
  li { margin: 0 0 10px; }
  strong { color: var(--navy); }
  code { color: #805d1c; background: #f0eadf; padding: 1px 5px; border-radius: 4px; }
  blockquote {
    margin: 18px 0 0;
    padding: 12px 18px;
    border-left: 5px solid var(--gold);
    background: #fff9ed;
    color: #34495b;
    font-size: .9em;
  }
  table { width: 100%; font-size: .72em; border-collapse: collapse; }
  th { background: #e8eef3; color: var(--navy); text-align: left; }
  td, th { padding: 9px 10px; border-bottom: 1px solid var(--line); }
  footer { color: #8795a3; font-size: 12px; }
  section.title {
    background: var(--navy);
    color: #f7f8fa;
    padding: 72px 86px;
    justify-content: center;
  }
  section.title h1 {
    color: white;
    font-size: 3.05em;
    border: 0;
    max-width: 850px;
    margin-bottom: 12px;
  }
  section.title h2 { color: #e7c77e; font-size: 1.1em; letter-spacing: .13em; }
  section.title p { color: #d9e3ec; }
  section.title strong { color: white; }
  section.title footer { color: #aab9c7; }
  section.end {
    background: var(--navy);
    color: white;
    justify-content: center;
  }
  section.end h1 { color: white; border: 0; font-size: 2.7em; }
  section.end p { color: #d9e3ec; }
  section.end strong { color: #e7c77e; }
  .eyebrow {
    color: #a87827;
    font-size: .62em;
    font-weight: 700;
    letter-spacing: .16em;
    text-transform: uppercase;
    margin-bottom: 9px;
  }
  .split {
    display: grid;
    grid-template-columns: 1.12fr .88fr;
    gap: 34px;
    align-items: stretch;
    height: 500px;
  }
  .visual {
    min-width: 0;
    height: 485px;
    padding: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: white;
    border: 1px solid var(--line);
    border-radius: 14px;
    box-shadow: 0 5px 18px rgba(16,38,61,.06);
    overflow: hidden;
  }
  .visual img {
    display: block;
    width: 100%;
    height: 100%;
    max-width: 100%;
    max-height: 100%;
    object-fit: contain;
  }
  .copy {
    min-width: 0;
    align-self: center;
    padding: 8px 4px;
    font-size: .88em;
  }
  .copy ul { padding-left: 1.05em; }
  .copy li { margin-bottom: 13px; }
  .callout {
    margin-top: 17px;
    padding: 13px 15px;
    background: #edf2f6;
    border-left: 4px solid var(--blue);
    border-radius: 0 8px 8px 0;
    font-size: .84em;
  }
  .small { color: var(--muted); font-size: .68em; }
  .kpis {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 15px;
    margin: 24px 0 18px;
  }
  .kpi {
    background: white;
    border: 1px solid var(--line);
    border-top: 4px solid var(--gold);
    border-radius: 11px;
    padding: 18px 16px;
  }
  .kpi b { display: block; color: var(--navy); font-size: 1.65em; line-height: 1.1; }
  .kpi span { display: block; color: var(--muted); font-size: .65em; margin-top: 7px; }
  .two {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 24px;
  }
  .panel {
    background: white;
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 20px 22px;
  }
  .panel h2 { margin-bottom: 13px; }
  .big-number { font-size: 2.4em; font-weight: 750; color: var(--navy); letter-spacing: -.04em; }
  .tag { color: #9a6a1d; font-weight: 700; font-size: .65em; letter-spacing: .12em; }
  .footnote { color: var(--muted); font-size: .62em; }
---

<!-- _class: title -->

<div class="eyebrow">DATA MINING · PHASE 1</div>

# Ganjoor under the microscope

## Dataset characterization & quality assessment

A reproducible audit of corpus coverage, structure and data quality

**Pouya Tavakoli · Fatemeh Saeedi · Mohammadreza Behlaqa**

Bu-Ali Sina University  
Professor: Muharram Mansoorizadeh · 4 December 2026 · Revised 22 December 2026

---

# Why audit before mining?

<div class="eyebrow">01 · THE RESEARCH QUESTION</div>

> Before mining a corpus, establish what is in it — and what can be trusted.

<div class="two">
  <div class="panel">
    <h2>Coverage</h2>
    How much data was processed, and how broadly are poets represented?
  </div>
  <div class="panel">
    <h2>Structure</h2>
    Are poems, verses, sections and annotations connected consistently?
  </div>
  <div class="panel">
    <h2>Quality</h2>
    Which records are usable, incomplete, duplicated or unusual?
  </div>
  <div class="panel">
    <h2>Purpose</h2>
    Establish an evidence base for later analysis — not claim literary or predictive discoveries yet.
  </div>
</div>

---

# One corpus, multiple analytical units

<div class="eyebrow">02 · THE SCALE OF THE DATA</div>

<div class="kpis">
  <div class="kpi"><b>140,017</b><span>POEM RECORDS</span></div>
  <div class="kpi"><b>3,176,172</b><span>VERSE RECORDS</span></div>
  <div class="kpi"><b>247</b><span>OBSERVED POETS</span></div>
  <div class="kpi"><b>0</b><span>REPORTED PARSE ERRORS</span></div>
</div>

<div class="callout"><strong>≈ 22.7 verse records per poem</strong> on average.</div>

The full discovered candidate set was selected for processing. Volume is a baseline, not a quality guarantee.

---

# The audit pipeline

<div class="eyebrow">03 · HOW THE AUDIT WAS ORGANIZED</div>

<div class="split">
  <div class="visual"><img src="../results/assets/00_audit_pipeline.png" alt="Audit pipeline diagram"></div>
  <div class="copy">
    <h2>From source to evidence</h2>
    <ul>
      <li>Start with the discovered candidate set.</li>
      <li>Parse and normalize the source records.</li>
      <li>Separate poem, verse, section and annotation units.</li>
      <li>Run structural and metadata checks.</li>
      <li>Export tables, summaries and visual reports.</li>
    </ul>
    <div class="callout"><strong>Why this order?</strong> Structural and metadata errors can propagate into every downstream feature and comparison.</div>
  </div>
</div>

---

# What the audit produces

<div class="eyebrow">04 · REPRODUCIBLE OUTPUTS</div>

<div class="two">
  <div class="panel">
    <h2>Analysis tables</h2>
    <ul>
      <li><code>poems.csv</code> — one record per poem</li>
      <li><code>verses.csv</code> — ordered verses linked to poems</li>
      <li><code>sections.csv</code> — section-level organization</li>
      <li><code>literary_tags.csv</code> and <code>poem_tags.csv</code> — tag definitions and relationships</li>
    </ul>
  </div>
  <div class="panel">
    <h2>Audit evidence</h2>
    <ul>
      <li><code>quality_checks.csv</code></li>
      <li><code>audit_summary.json</code></li>
      <li>SQLite working database</li>
      <li>Visual report and chart assets</li>
    </ul>
  </div>
</div>

<div class="callout">Raw, normalized and model-oriented text are retained separately, so later stages can choose the representation appropriate to the task.</div>

---

# Read every chart with its scope

<div class="eyebrow">05 · AN IMPORTANT INTERPRETATION RULE</div>

<div class="two">
  <div class="panel">
    <h3>FULL-CORPUS TOTAL</h3>
    <div class="big-number">140,017</div>
    poems in the full-run report.
  </div>
  <div class="panel">
    <h3>FIGURE-LEVEL SCOPE</h3>
    <div class="big-number">Manifest</div>
    Check <code>results/assets/asset_manifest.json</code> for each chart's population, filters and generation details.
  </div>
</div>

> A chart should not be described as full-corpus evidence until its population and filters have been checked.

---

# Poet representation is not uniform

<div class="eyebrow">06 · COVERAGE AND IMBALANCE</div>

<div class="split">
  <div class="visual"><img src="../results/assets/01_poems_by_poet.png" alt="Poem counts by poet"></div>
  <div class="copy">
    <h2>What to look for</h2>
    <ul>
      <li>The distribution of poem records across poets.</li>
      <li>Large differences in group size can dominate raw comparisons.</li>
      <li>A poet with many records may contribute disproportionately to corpus-level patterns.</li>
    </ul>
    <div class="callout"><strong>Next move:</strong> report group sizes and consider minimum-support thresholds or stratified comparisons.</div>
  </div>
</div>

---

# Poem length has two dimensions

<div class="eyebrow">07 · TEXT VOLUME</div>

<div class="split">
  <div class="visual"><img src="../results/assets/02_poem_word_count.png" alt="Poem word-count distribution"></div>
  <div class="copy">
    <h2>What to look for</h2>
    <ul>
      <li>The distribution of word counts across poems.</li>
      <li>Longer poems naturally provide more opportunities for words and features to occur.</li>
      <li>The chart mixes verse and prose: <strong>21.8%</strong> of all words are prose.</li>
    </ul>
    <div class="callout"><strong>Next move:</strong> separate prose from verse, then normalize or stratify length-sensitive features.</div>
  </div>
</div>

---

# Preserve verse position and form

<div class="eyebrow">08 · SEQUENCE STRUCTURE</div>

<div class="split">
  <div class="visual"><img src="../results/assets/06_verse_positions.png" alt="Verse position categories"></div>
  <div class="copy">
    <h2>Why position matters</h2>
    <ul>
      <li>The figure summarizes verse-position categories in the plotted records.</li>
      <li>A poem is a structured sequence, not simply a bag of words.</li>
      <li>Flattening text can erase ordering and section boundaries.</li>
    </ul>
    <div class="callout"><strong>Next move:</strong> preserve verse order and section context in downstream representations.</div>
  </div>
</div>

---

# Metre is mostly present, but in two places

<div class="eyebrow">09 · METADATA LEVELS</div>

<div class="split">
  <div class="visual"><img src="../results/assets/04_metre_distribution.png" alt="Metre distribution"></div>
  <div class="copy">
    <h2>Full-run finding</h2>
    <div class="big-number">5.85%</div>
    <p>of poems (8,195) have no metre at any level.</p>
    <ul>
      <li>52,232 poems (37.30%) have none on the poem record.</li>
      <li>44,037 of them have it on a section instead.</li>
      <li>Over half of the 8,195 are pure prose.</li>
    </ul>
    <div class="callout"><strong>Correction:</strong> the first version reported 37.30% as missing.</div>
  </div>
</div>

---

# Verse-count distribution

<div class="eyebrow">10 · POEM STRUCTURE</div>

<div class="split">
  <div class="visual"><img src="../results/assets/03_verse_count.png" alt="Verse count distribution"></div>
  <div class="copy">
    <h2>Interpret length in context</h2>
    <ul>
      <li>Verse count provides a structural view that complements word count.</li>
      <li>Very short and very long records deserve inspection.</li>
      <li>But unusual length is not automatically a data error.</li>
    </ul>
    <div class="callout"><strong>Next move:</strong> compare records within relevant poetic forms before flagging them as anomalies.</div>
  </div>
</div>

---

# Metadata completeness

<div class="eyebrow">11 · FIELD-LEVEL AVAILABILITY</div>

<div class="split">
  <div class="visual"><img src="../results/assets/05_metadata_completeness.png" alt="Metadata completeness chart"></div>
  <div class="copy">
    <h2>Why completeness matters</h2>
    <ul>
      <li>Different fields support different research questions.</li>
      <li>Missing values can change which records remain after filtering.</li>
      <li>A single overall completeness score can hide field-specific problems.</li>
    </ul>
    <div class="callout"><strong>Next move:</strong> profile missingness field by field before selecting the analytical sample.</div>
  </div>
</div>

---

# The quality picture

<div class="eyebrow">12 · AUDIT CHECKS</div>

<div class="split">
  <div class="visual"><img src="../results/assets/07_quality_checks.png" alt="Quality checks overview"></div>
  <div class="copy">
    <h2>Read the checks as evidence</h2>
    <ul>
      <li>Quality checks summarize distinct conditions, not one universal quality score.</li>
      <li>Some findings indicate records to isolate or fix.</li>
      <li>Others require manual review or context-aware interpretation.</li>
    </ul>
    <div class="callout">Check <code>results/assets/asset_manifest.json</code> for figure scope. Full-run headline totals are reported separately.</div>
  </div>
</div>

---

<style scoped>
.big-number { font-size: 1.6em; line-height: 1.15; }
.panel { padding: 14px 18px; }
hr { height: 1px; margin: 9px 0; }
blockquote { margin-top: 14px; }
</style>

# Three findings, three responses

<div class="eyebrow">13 · TRIAGE, NOT BLIND CLEANING</div>

<div class="three" style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px;">
  <div class="panel">
    <h3>ISOLATE / FIX</h3>
    <div class="big-number">4</div>
    poems with empty text
    <hr>
    <div class="big-number">889</div>
    empty verse records
    <p class="small">Exclude from text feature extraction until investigated; preserve IDs and provenance.</p>
  </div>
  <div class="panel">
    <h3>REVIEW</h3>
    <div class="big-number">372</div>
    duplicate normalized texts
    <hr>
    <div class="big-number">1,520</div>
    single-verse poems
    <hr>
    <div class="big-number">6,524</div>
    odd verse counts
    <p class="small">Inspect records and poetic form. Do not auto-delete.</p>
  </div>
  <div class="panel">
    <h3>INTERPRET</h3>
    <div class="big-number">5.85%</div>
    no metre at any level
    <hr>
    <div class="big-number">3.12%</div>
    no rhyme letters at any level
    <p class="small">Mostly prose, where neither applies. Check sections before calling a value missing.</p>
  </div>
</div>

> Data quality is not a binary clean/dirty label. Severity depends on the field and the analytical task.

---

# Annotation coverage

<div class="eyebrow">14 · LABEL AVAILABILITY</div>

<div class="split">
  <div class="visual"><img src="../results/assets/08_annotation_coverage.png" alt="Annotation coverage chart"></div>
  <div class="copy">
    <h2>Coverage is label-specific</h2>
    <ul>
      <li>The figure describes how much of the plotted corpus carries available annotations.</li>
      <li>Different annotation types can have different coverage.</li>
      <li>Low coverage may limit supervised or label-based analysis.</li>
    </ul>
    <div class="callout"><strong>Next move:</strong> report coverage separately for each annotation type, rather than collapsing them into one score.</div>
  </div>
</div>

---

# Section types carry structural context

<div class="eyebrow">15 · INTERNAL POEM ORGANIZATION</div>

<div class="split">
  <div class="visual"><img src="../results/assets/09_section_types.png" alt="Section types chart"></div>
  <div class="copy">
    <h2>Do not flatten the structure</h2>
    <ul>
      <li>Section types provide context for how a poem is organized.</li>
      <li>Section boundaries can affect interpretation and feature extraction.</li>
      <li>Two poems with similar text may have different structural organization.</li>
    </ul>
    <div class="callout"><strong>Next move:</strong> preserve section boundaries and types in downstream representations.</div>
  </div>
</div>

---

# Structural checks: what passed?

<div class="eyebrow">16 · BASIC INTEGRITY</div>

<div class="kpis">
  <div class="kpi"><b>0</b><span>DUPLICATE POEM IDs</span></div>
  <div class="kpi"><b>0</b><span>MISSING VERSE-ORDER VALUES</span></div>
  <div class="kpi"><b>0</b><span>DUPLICATE POEM / ORDER PAIRS</span></div>
  <div class="kpi"><b>0</b><span>REPORTED PARSE ERRORS</span></div>
</div>

> These are positive results for the checks performed — not proof that every annotation is semantically correct.

Preserve ordering and validate semantic assumptions separately for each poetic form.

---

# What Phase 1 delivered — and what follows

<div class="eyebrow">17 · FROM AUDIT TO ANALYSIS</div>

<div class="two">
  <div class="panel">
    <h2>Delivered</h2>
    <ul>
      <li>Full-corpus profile: 140,017 poems, 3.18M verses, 247 poets</li>
      <li>Relational CSV exports and SQLite working database</li>
      <li>Quality-check table and machine-readable summaries</li>
      <li>Visual exploration and explicit anomaly policy</li>
    </ul>
  </div>
  <div class="panel">
    <h2>Next phase</h2>
    <ol>
      <li>Resolve or isolate empty records</li>
      <li>Review duplicate-text candidates</li>
      <li>Choose the mining unit and research question</li>
      <li>Engineer task-specific features</li>
      <li>Control missingness and sample imbalance</li>
      <li>Validate before mining</li>
    </ol>
  </div>
</div>

<div class="callout">The corpus is a substantial starting point — trustworthy mining depends on task-aware preprocessing.</div>

---

<!-- _class: end -->

# Thank you

## Questions & discussion

**Pouya Tavakoli · Fatemeh Saeedi · Mohammadreza Behlaqa**

Bu-Ali Sina University · Data Mining · Phase 1

---

# Scope and reproducibility notes

- Full-corpus figures and quality checks come from the full run of 22 December 2026 on dataset commit `e052a47`: 140,017 poems, 3,176,172 verses and 247 poets.
- Chart filenames are preserved from the supplied presentation.
- Check `results/assets/asset_manifest.json` for each figure's source population, filters and generation details before describing chart values as full-corpus results.
- The report states that index-shard reconciliation was not performed.
