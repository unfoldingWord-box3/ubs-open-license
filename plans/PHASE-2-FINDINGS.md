# Phase 2 findings: UBS data in gateway-edit

**Recommendation:** go ahead with the research card, starting with its Verse view, once translators and checkers have tried the sample. Do not build new word matching. gateway-edit's lexicon popup already shows UBS meanings, and it needs only small additions.

**Tested:** Ruth and Titus, on 2026-12-31, with gateway-edit 2.5.0 (`develop`, `b3ad7fe`), UHB v3.0.0, UGNT v0.34, UHL v0.3.1 and UGL v0.6. gateway-edit was only read, not changed or run.

## What changed from the plan
The plan assumed the popup still needed UBS data. It does not:
- **The current lexicons already come from UBS.** The Hebrew lexicon (UHL, now titled UHAL) and the Greek one (UGL) carry UBS meanings, with the verses for each.
- **gateway-edit already shows the meaning listed for the verse,** in scripture cards, the quote selector and the aligner.
- **Verse numbers were already converted.** Every reference in both lexicons exists in UHB or UGNT, and the ten verses with faulty UHB markers are right.

## 1. Need: what is new?

| UBS data for Ruth | Amount | Compared with current unfoldingWord helps |
|---|---|---|
| Textual notes (HOTTP) | 15 | **Mostly new.** A keyword search of the 263 translationNotes found one that covers a textual question (3:15). It agrees with HOTTP. |
| Images | 37 with English text | **New.** The helps have none. |
| Bible route | 1 | **New** |
| Handbook articles | 16 | **Half overlap.** Eight share a topic with translationWords, such as barley, sandal and gate. Three more are touched on in translationNotes: outer garment, vinegar and ephah. |
| Parallel passages | 0 | None exist for Ruth |

- Where topics overlap, the handbooks usually say more about translating. The translationWords article on sandals has no translation advice, for example, and the handbook one does.
- I found no conflicts in the items I compared, but I did not compare every statement.

### Across the whole Bible

| Verses with | Old Testament | New Testament |
|---|---|---|
| Images | 49% | 35% |
| Handbook articles | 35% | 22% |
| Textual notes | 17% | none |
| Parallel passages | 13% | 34% |
| Bible routes | 4% | 5% |
| **Any of these** | **67%** | **58%** |

About one verse in three would show an empty card, so the card should say so plainly or point to the nearest verse with data. These figures include images without English text, which the sample leaves out.

## 2. Matching: is it reliable?
**Yes, using the method gateway-edit has now** (Strong's number plus verse).

| Words where the popup can show | Hebrew | Greek |
|---|---|---|
| Exactly one meaning for the verse | 86% | 86% |
| Several possible meanings | 2% | 5% |
| No meaning listed for the verse | 10% | 9% |
| No entry | 2% | under 1% |

- **Right word:** in Ruth and Titus, 1,593 words get exactly one meaning. The dictionary form differs for 64, and I read all of those. They are spelling or form differences, except two that swap one Hebrew word for "I" for another. That is well under the 1% limit in the plan.
- **Right meaning:** this rests on UBS's judgment. In a random sample of 100, one looked doubtful: Titus 1:9 "sound" teaching is listed under "to be healthy", not "to be correct". The UBS file itself says this.
- I am an AI, so a Hebrew and Greek reader should repeat a sample of this check.
- In Ruth and Titus, most words with no meaning listed are common ones such as "to", "all" and "and".

## 3. Terms: what must a tool do?
- **Dictionaries, handbooks, HOTTP, parallels and routes:** credit UBS, link to the license, say what was changed, and share adapted data under CC BY-SA 4.0.
- **Images:** show each credit line beside the image. Of 1,563, about 135 name no license I could recognize and 36 have an unknown source. Leave those out until a person reviews them.
- **AI-generated images:** 163 need a label. The sample data has an `aiGenerated` field for this.
- **AI-generated definitions** affect Spanish, French and Portuguese only. Keep the flag if those editions are used.

**For a person to decide:** whether showing CC BY-SA images beside other content raises share-alike questions, and whether unfoldingWord may host copies of the images. This is not legal advice.

## 4. Fit: how it could work in gateway-edit

### Lexicon popup: small additions only
1. **Link to the handbook article** for the word. The popup plan left out links such as `Flora:5.1.2` because they "point to other UBS works we don't have". This repo has them.
2. **Show the start of the translation comment** on Greek meanings. The lexicon already holds 3,617. It was put off in the popup plan and needs no new data.

### Research card: new, optional, read only
- **Verse view** first. **Chapter and Book views** can only list what the verses have, because UBS has no introductions. Only 30 chapters in the Bible have a whole-chapter reference.
- Cards are listed in `src/components/WorkspaceContainer.jsx`, and cards can already be minimized. `ResourceCard` is built around editing files on Door43, so a separate read-only component is likely simpler (my judgment from the code).

### JSON format
gateway-edit downloads a lexicon release from Door43 as a zip, keeps it in the browser, and reads one small JSON file per entry. The research data can follow the same pattern:

```text
books/rut.json              what each verse has, and the book's notes, images, parallels and routes
articles/flora-3.1.1.json   one handbook article, shared by all books
```

```json
{
  "format": 1, "book": "rut", "versification": "ufw", "language": "en",
  "verses": {
    "1:22": {
      "articles": [{ "id": "Flora:3.1.1", "words": ["שְׂעֹרָה"] }],
      "images": ["WEB-0055_barleyhead"]
    }
  },
  "chapters": { "2": { "images": ["WEB-0934_sheaf"] } },
  "images": { "WEB-0055_barleyhead": { "title": "Barley", "credit": "...", "url": "..." } }
}
```

- **Size:** about 12.5 MB for the whole Bible in English before compression, without image files. The largest book, Psalms, is 0.7 MB.
- **References are already in unfoldingWord numbering,** so the tool does no conversion.
- **Images are large,** averaging about 0.8 MB each. The tool would need smaller copies.
- **Image links in the UBS file do not work as written,** because the host is repeated. The build corrects them. All 42 links for Ruth and Titus then worked.

## The sample
Open `phase-2-sample/ruth-1-sample.html`. It shows the popup and research card for Ruth 1 with real data, and ends with four questions.

Ruth has no parallel passages, so the sample cannot test those. Titus has two sets, in `phase-2-sample/books/tit.json`.

## Ready to go ahead?

| Condition in the plan | Result |
|---|---|
| Wrong word links under 1% | **Met** for Ruth and Titus |
| Translators or checkers say it answers a question their helps do not | **Not known yet.** Nobody has tried the sample. |

## Suggested next steps
1. Give the sample to a few translators and checkers. The second condition depends on them.
2. If they find it useful, plan the Verse view and the popup link in the gateway-edit repo.
3. Decide who will host the data and the smaller images, and settle the license questions.
4. Tell UBS about the image links, the HOTTP numbers that are off by one, and Titus 1:9.

## Rebuilding
```sh
python3 plans/build_research_data.py RUT TIT                   # JSON for any books
python3 plans/build_research_sample.py --images <folder>       # the Ruth 1 page, macOS only
```
The second command needs the Ruth 1 images already downloaded, using the `url` values in `books/rut.json`, and named `<image id>.jpg`. The page layout is in `research_sample_template.html`.
