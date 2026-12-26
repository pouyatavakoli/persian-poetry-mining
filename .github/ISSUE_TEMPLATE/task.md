---
name: Task
about: One piece of work for one person, up to two hours
title: "[P0-00] Verb and object"
labels: ""
---

<!--
Write it so that someone can do the task from this text alone, without opening a link.
Give exact names, columns and settings. If two readings are possible, add an example.
Delete sections that do not apply. Then set the milestone, the labels (phase, kind, size, priority)
and the "blocked by" relationships.
-->

> **Size:** Small, about 1 hour
> **Phase:** 2, Exploration and study corpus
> **Depends on:** #1, #2

## Goal

One or two sentences: what will exist afterwards, and why the project needs it.

## Good to know

- Facts, definitions and traps that are not obvious.

## What already exists

These are ready when the tasks above are closed. Use them, do not write them again.

- `from poetry_mining.module import function`
  - `function(argument: type) -> type`
  - What it returns.
- `path/to/input.csv`
  - Its columns.

## Steps

1. One action per step, with exact settings.

## Result

### Interface

Other tasks rely on these exact names.

```python
# src/poetry_mining/module.py
new_function(argument: type) -> type
```

### Example

```python
>>> new_function("input")
'expected output'
```

### Files to create or change

- `path/to/output.csv`: its columns

## Out of scope

- What not to do here, and which issue does it.

## Done when

- [ ] A result that someone else can check, with expected numbers if they are known.
- [ ] `ruff check .` and `pytest` pass.

## Hand in

1. Branch from `develop`: `p0-00-short-name`
2. Pull request **into `develop`**, titled `feat(phase-0): short description`, with `Closes #0` in the description
3. After a teammate approves, squash merge it and close this issue

## About the project

This project studies classical Persian poetry from the open Ganjoor dataset. Its question is: **can themes and word patterns explain the errors of a classifier that predicts which poet wrote a poem?** It uses 27,502 ghazals by 61 poets.

- Shared, tested functions go in `src/poetry_mining/`. Numbered scripts in `pipelines/` only read data, call those functions and save results.
- Take every path from `poetry_mining.paths`. Use seed 42 wherever there is randomness.
- Tests use small made-up data and never need the real dataset.
- `poem_id` is an integer, and `poet_slug` identifies a poet.
- Never commit poem collections or databases.
