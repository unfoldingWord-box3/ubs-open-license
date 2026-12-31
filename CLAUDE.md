# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Bible reference data published by the United Bible Societies (UBS) under CC BY-SA 4.0: Hebrew and Greek dictionaries, a Hebrew word index, textual notes (HOTTP), parallel passages, handbooks, image metadata and map routes. It holds no Bible text. There is no build, linter or CI. The only code is the parallel passages editor and the versification script, both Python 3 standard library only.

Read these before working with the data:
- `plans/CONTENT-MAP.md`: what each dataset contains, how they connect, and known faults
- `plans/VERSIFICATION.md`: converting UBS references to the unfoldingWord Hebrew (UHB) and Greek (UGNT) texts

`plans/` is unfoldingWord research added on top of the UBS data. Everything else comes from UBS.

## Commands

```sh
# Versification map (from the repo root, about 10 seconds)
python3 plans/build_versification_map.py          # rebuild plans/versification-map.tsv
python3 plans/build_versification_map.py --check  # verify the TSV is current, writes nothing

# Parallel passages editor
cd "parallel passages/editor"
python3 server.py                                 # http://localhost:8798 (PP_PORT overrides)
python3 test_editor.py                            # all tests, on a temporary copy
python3 test_editor.py Editing.test_refusals      # one test
```

- The versification script needs UHB and UGNT in `~/translationCore/resources`, or `--uhb` and `--ugnt`.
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
