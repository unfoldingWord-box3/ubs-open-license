# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Bible reference data published by the United Bible Societies (UBS) under CC BY-SA 4.0: Hebrew and Greek dictionaries, a Hebrew word index, textual notes (HOTTP), parallel passages, handbooks, image metadata and map routes. It holds no Bible text. There is no build, linter or CI. The only code is the parallel passages editor and the scripts in `plans/`, all Python 3 standard library only.

Read these before working with the data:
- `plans/CONTENT-MAP.md`: what each dataset contains, how they connect, and known faults
- `plans/VERSIFICATION.md`: converting UBS references to the unfoldingWord Hebrew (UHB) and Greek (UGNT) texts
- `plans/PHASE-2-FINDINGS.md`: how the data is used in unfoldingWord tools, what was decided, and what is still open
- `plans/translations/README.md`: research cards in other languages, and what needs review

`plans/` is unfoldingWord research added on top of the UBS data. Everything else comes from UBS.

## Commands

```sh
# Versification map (from the repo root, about 10 seconds)
python3 plans/build_versification_map.py          # rebuild plans/versification-map.tsv
python3 plans/build_versification_map.py --check  # verify the TSV is current, writes nothing

# Research cards: one Markdown card per verse, written into a clone of en_resources, es-419_resources, pt-br_resources or fr_resources
python3 plans/build_research_cards.py RUT TIT --out <folder> --image-cache <folder>   # any books
python3 plans/build_research_cards.py RUT TIT --lang es-419 --out <folder> --image-cache <folder>   # in Spanish; pt-br for Portuguese, fr for French
python3 plans/build_research_data.py RUT TIT      # the same data as JSON, in plans/phase-2-sample/

# Word links for parallel passages, needed only when the passages, UHB or UGNT change (about 10 seconds)
python3 plans/build_parallel_links.py --macula ..           # folder holding macula-hebrew and macula-greek
python3 plans/build_parallel_links.py --macula .. --check   # writes nothing

# Parallel passages editor
cd "parallel passages/editor"
python3 server.py                                 # http://localhost:8798 (PP_PORT overrides)
python3 test_editor.py                            # all tests, on a temporary copy
python3 test_editor.py Editing.test_refusals      # one test
```

- The versification script needs UHB and UGNT in `~/translationCore/resources`, or `--uhb` and `--ugnt`.
- The research card script needs macOS (`sips`), UHB and UGNT in `~/translationCore/resources`, and network access for images not yet in `--image-cache`. All 66 books take about 10 seconds once the roughly 1,100 images are cached.
- The editor **and its tests** need `config.local.json`, copied from `config.example.json` (git-ignored). It points to texts that are not in this repo: MACULA Hebrew, the MARBLE Hebrew and Greek texts, the Septuagint, and a versification table. Without it, both exit at once.

## Reference codes

Datasets join on these codes, not on file structure.

| Code | Example | Layout |
|---|---|---|
| UBS (MARBLE) word id | `01201902300044` | `BBBCCCVVVSSWWW`; words normally use even numbers, so 044 is word 22 |
| MACULA id | `o120190230171` | `o` + `BBCCCVVVWWWP`; P is the morpheme |

- UBS ids are used in the dictionaries, HOTTP, images, handbooks and Greek parallel passages. MACULA ids are used in `index/WLC` and Hebrew parallel passages.
- **The two count words differently.** Join them by verse. Joining by word needs an outside mapping; the editor loads one through `macula_marble_map`.
- Dictionary text contains inline markup such as `{S:...}` (Scripture), `{L:...}` (entry link), `{N:...}` (footnote) and `{A:...}` (version). `dictionaries/hebrew/README.md` explains it.

## Traps in the data

- **Verse numbers:** Old Testament references use Hebrew numbering, except `ubs-bible-routes`, which uses English. A reference used unconverted in UHB often points to a real but wrong verse, with no error.
- **HOTTP links in the Hebrew index are one too low:** `HOTTP1443` means entry `01444`.
- **Realia references** start with a letter (`H`, `G`, `L`, `A`, `V`). Remove it before matching.
- **Greek and Hebrew lookups:** normalize to NFC first. Hebrew vowel marks can still be in a different order.
- **Image links** in `images/ubs-release.xml` repeat the host and do not work as written. Some files are named `.JPG` where the XML says `.jpg`, and some originals are too large for the server. `download()` in the card script handles all of these.
- **Image credits:** each image has its own terms, and some name no license.
- **AI-generated text:** some Spanish, French and Portuguese Hebrew definitions have `AIGenerated` and `HumanCheckRecommended` set. Keep those flags visible in anything derived from them.
- **Size:** dictionary files are very large. Query them with a script rather than reading them whole.

## Parallel passages editor

- `texts.py` loads the outside texts, `store.py` reads, writes and converts the two XML formats, `server.py` holds editing rules and the HTTP API, and `static/` is the plain JavaScript interface.
- **`ParallelPassages-MACULA.xml` is the live data.** The editor rewrites the whole file on every change, after a first backup to `editor/backups/`. If the file changes on disk while the editor is open, it refuses to save until reloaded.
- **`ParallelPassages.xml` is the original and must never be written.** Passage `Id`s up to its length are positions in it, and export uses it to keep unedited digits. That is why the ids of deleted passages are not reused.
- `convert.py` was a one-time conversion and refuses to overwrite its output.
- The text compared depends on the whole passage: all Old Testament uses `MACULA`; once a New Testament verse is included, its Old Testament verses use `LXX`. For those, `Ref` stays in Hebrew numbering while the word ids follow Septuagint numbering.
- To test by hand without touching the live data, set `PP_DATA_DIR` to a folder with copies of both XML files.

## Versification script

- It places each UHB word in a Hebrew verse using UHB's `\va` markers, then checks each match by comparing Strong's numbers with the UBS dictionaries.
- `OVERRIDES` and `HAND_CHECKED` hold corrections reviewed by a person. If the script stops because one no longer fits, re-check the wording rather than deleting the entry.
- `versification-map.tsv` is generated. Change the script, not the file.

## Research cards

The output is four public Door43 repos, [en_resources](https://git.door43.org/unfoldingWord/en_resources), [es-419_resources](https://git.door43.org/unfoldingWord/es-419_resources) (Latin American Spanish), [pt-br_resources](https://git.door43.org/unfoldingWord/pt-br_resources) (Brazilian Portuguese) and [fr_resources](https://git.door43.org/unfoldingWord/fr_resources) (French), planned for a research card in gateway-edit. Their files are generated: fix the script here, rebuild, and never edit cards by hand.

- `build_research_data.py` reads the UBS files, converts references with `versification-map.tsv`, and gathers what each verse has. `build_research_cards.py` imports it and writes the Markdown.
- **Build all 66 books together for a release.** Links are written only to files in the same run, so building a few books into any of them would remove links to the rest. Build partial sets in another folder.
- The script overwrites files but never deletes them. If a change means a card, article or word file is no longer written, remove the old one yourself.
- **No data, no file.** A missing verse or chapter file tells tools there is no research data. Every card that exists has the `Textual notes` and `Background articles` sections, with a line saying so when there are none.
- **Left-out images:** `LICENSED` decides by reading the credit line. Do not widen it without a person reviewing the terms.
- **Translation advice** comes from Greek dictionary comments. It is skipped for meanings found in more than `MAX_VERSES` verses, unless the comment names the verse.
- **Idioms and places** come from the dictionaries' collocations and coordinates. Hebrew ones are shown only if `Text.has()` or `Text.names()` finds the words in UHB, because some UBS references are wrong or use other forms. Idioms also need a literal meaning that differs from the gloss. `DOUBTFUL` lists map points that contradict UBS's own description.
- **`guides/textual-reasons.md`** is our shortened wording of `HOTTP/HOTTP-FACTORS-EN.HTML`, kept in `REASONS`.
- **Matching words in parallel passages** are placed in UHB and UGNT by word number, then checked against the dictionary form. If they do not fit, `Text.marked()` looks the words up in `plans/parallel-word-links.tsv`, which was made with MACULA's word tables. If any word is missing there, it returns `None` and the passage is listed without its text. Do not loosen either check to show more.
- **After editing `ParallelPassages-MACULA.xml`, or moving to a new UHB or UGNT,** run `build_parallel_links.py` before building cards. Its `--check` option says whether the table is current.
- **MACULA credit:** the script adds it to each card whose parallel passages use MACULA data, and the README of each output repo has it too. Any new content from the MACULA repos needs the credit wording in `plans/MACULA-FINDINGS.md` on the card itself. Do not publish macula-hebrew's `gloss` column, which has SIL's own license.
- **The README of each output repo is written by hand,** not by the script. Update it when the content changes.
- **gateway-edit's Markdown converter** loses text when more than about ten tags are nested in one, does not support Markdown tables, and does not sanitize HTML.

### Other languages

`--lang <code>` reads `plans/translations/<code>/` through `card_language.py`. `plans/translations/README.md` describes the files.

- **The English data decides what goes on a card,** so file names and choices are the same in every language. After changing the script, build every language.
- **Missing text stops the build,** and so does UBS text whose English has changed, because `text.json` is keyed by the exact English. Translate the texts it lists; do not bypass the check.
- **The output repo's `README.md` and `LICENSE.md` are written by hand,** so the build does not notice if they are still in English. Translate both for each new language.
- **Pictures change when rebuilt on another macOS version,** because `sips` compresses them differently. If only text changed, leave the output repo's `images/` as it is.
- **Dictionary text comes from UBS's own edition in that language.** `dictionary.json` fills its gaps and mends faults. If the build stops because a correction no longer fits, compare it with the new UBS text before changing it.
- **Say what AI wrote.** Everything in `text.json` is our AI translation, and the cards say so. Dictionary entries marked `AIGenerated`, by UBS or in `dictionary.json`, show *(IA)* in idioms and places. Keep these labels until a person has reviewed the text.
