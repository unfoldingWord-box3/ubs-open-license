# Phase 2 findings: UBS data in gateway-edit

**Recommendation:** have translators and checkers try the published cards, then build the research card in gateway-edit, starting with its Verse view. Do not build new word matching. gateway-edit's lexicon popup already shows UBS meanings, and it needs only small additions.

**Tested:** Ruth and Titus, on 2026-12-31, with gateway-edit 2.5.0 (`develop`, `b3ad7fe`), UHB v3.0.0, UGNT v0.34, UHL v0.3.1 and UGL v0.6. gateway-edit was only read, not changed or run.

## Where things stand
**The English cards are published.** [unfoldingWord/en_resources](https://git.door43.org/unfoldingWord/en_resources) on Door43 holds a Markdown card for each verse that has data, in all 66 books. gateway-edit does not show them yet.

**Latin American Spanish (es-419) is built for all 66 books,** with the same files, for [unfoldingWord/es-419_resources](https://git.door43.org/unfoldingWord/es-419_resources). As of 2026-12-31 only the Ruth and Titus trial had been committed there. No person has reviewed the Spanish.

| Content | Files |
|---|---|
| Verse cards | 24,082 (77% of verses) |
| Chapter summaries | 1,189 |
| Handbook articles | 617 |
| Greek words with translation advice | 2,429 |
| Bible routes | 177 |
| Guide to the reasons in textual notes | 1 |
| Images, at most 640 pixels | 1,079 |

**Decisions so far**
- **Markdown, not JSON.** The JSON in section 4 was a prototype.
- **One file per verse,** and none when a verse has no data.
- **Shared content is linked, not repeated:** articles, words, routes and images.
- **Every card shows textual notes and background articles,** and says so when a verse has none.
- **Two additions after a trial:** Greek translation advice, and parallel passages with links and matching words in bold.
- **Three more after a second trial:** idioms and set phrases (3,434 cards), Old Testament places with map links (1,837), and the reasons behind textual notes (3,784). These are published.
- **Spanish after a trial** with Ruth and Titus. Dictionary text comes from UBS's Spanish editions. UBS has the rest only in English, so AI translated it: about 400,000 words of articles, textual notes, captions and routes. The cards say so.
- **Names and key terms in Spanish** follow unfoldingWord's Texto Puente Literal where possible, such as *Jehová*. Quotes from English Bible versions are translated too.

**Checked by program**
- All links between files work.
- Notes, reasons, articles, images, routes, parallels, idioms and places on each card match the UBS files.
- Each Spanish file has the same headings, Hebrew and Greek as the English one. Links match too, apart from those inside UBS's own dictionary text and four extra ones in routes.
- Cards display without losing text in gateway-edit's Markdown converter. They have not been tried in the app itself.

**Not checked by translators or checkers.** The Ruth card layout was looked over and approved, but no translator or checker has reviewed the cards, or the choice of which advice to show. For Spanish, AI read samples of the translation; no Spanish speaker has.

**Limits**
- Matching words could not be placed reliably in about one parallel passage in 25, so those are listed without their text. It was one in ten before MACULA's word tables were used.
- Advice is about a meaning, so its example may come from another verse.
- 331 idiom and 227 place matches were left out because the words could not be confirmed in UHB. Some were probably valid.
- Seven UBS map points contradict UBS's own description, such as Calneh, so they have no map link. Smaller errors could remain.
- The guide to textual reasons is our shortened wording and needs review by someone who knows textual criticism.
- Nine English files still show faults from the UBS data: "NO DATA YET" as a meaning (1 Samuel 4:15, 1 Kings 14:4, Jeremiah 32:40 and their chapter summaries), and `\+u` codes in articles Realia 1.2.4, 4.6 and 7.3.2. The Spanish files do not have them.
- 93 images are left out because their credits name no license, or name terms that need review.

Sections 1 to 4 below record the first test, with Ruth and Titus. The coverage figures there do not include translation advice, idioms or places.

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

### JSON format (prototype, not used)
The published cards are Markdown instead. This shows what was tested first.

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
| Translators or checkers say it answers a question their helps do not | **Not known yet.** The cards were published before anyone tried them. |

## Suggested next steps
1. Give the cards to a few translators and checkers. The second condition depends on them. Good ones to start with are Ruth 2:7, Titus 1:7 and Habakkuk 2:4.
2. Build the research card in gateway-edit, following `plans/add-research-card.md` in that repo, and add the popup's link to handbook articles.
3. Have a person review the 93 images left out, and the terms for hosting the rest.
4. Have someone who knows textual criticism check `guides/textual-reasons.md` in `en_resources`.
5. Have Spanish-speaking translators review the Spanish cards, starting with the list in `translations/README.md`.
6. Tell UBS about the faults listed in section 6 of `CONTENT-MAP.md`, the image links, the seven map points in `DOUBTFUL` in the card script, the HOTTP numbers that are off by one, and Titus 1:9.

## Rebuilding
```sh
python3 plans/build_research_cards.py <all 66 book codes> --out <en_resources> --image-cache <folder>   # the published cards
python3 plans/build_research_cards.py <all 66 book codes> --lang es-419 --out <es-419_resources> --image-cache <folder>   # in Spanish
python3 plans/build_research_data.py RUT TIT                   # JSON for any books
python3 plans/build_research_sample.py --images <folder>       # the Ruth 1 page, macOS only
```
Build all 66 books together when writing to either repo, because links are only written to files in the same run. The last command needs the Ruth 1 images already downloaded, using the `url` values in `books/rut.json`, and named `<image id>.jpg`. The page layout is in `research_sample_template.html`.
