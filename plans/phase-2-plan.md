# Plan: Phase 2, using the UBS data in unfoldingWord tools

**Status, 2026-12-31:** steps 1-7 are done, and the work has gone further than this plan. Verse cards for all 66 books are published in [unfoldingWord/en_resources](https://git.door43.org/unfoldingWord/en_resources). No translator or checker has tried them yet. See [PHASE-2-FINDINGS.md](PHASE-2-FINDINGS.md).

**What changed along the way**
- The cards are Markdown files, not JSON. gateway-edit already shows Markdown, and the files can also be read on Door43.
- The lexicon popup already showed UBS meanings, so the work moved to the research card.
- The whole Bible was converted, which this plan had left out.

**Goal:** find out whether UBS data can help translators and checkers inside unfoldingWord tools, using Ruth as a small test.
**Output:** `plans/PHASE-2-FINDINGS.md`, with a recommendation to go ahead, change course or stop. No tool is changed.

## Questions to answer
1. **Need:** what does the UBS data add to translationWords, translationNotes and translationAcademy, and what does it only repeat?
2. **Matching:** can each UHB word be linked to its UBS meaning reliably, or is verse level the practical limit?
3. **Terms:** what do CC BY-SA, separate image credits and AI-generated text require of a tool?
4. **Fit:** gateway-edit comes first, and it currently takes JSON only. Today it shows only lexicon data for one original-language word. What JSON structure does it need for the two places below?

## Where the data could appear in gateway-edit
**Lexicon popup (one word, kept short)**
- First: the UBS meaning used in this verse, with its definition, glosses and semantic domain
- Next: Greek translation comments, and links to a handbook article or image when the word has one
- On request: the word's other meanings, and other verses with the same meaning
- If the word cannot be matched, list all UBS meanings for its Strong's number and say the one used here is not known.

**Research card (optional, off by default)**
- **Verse:** HOTTP textual notes, parallel passages, handbook articles, images and Bible routes
- **Chapter:** the same items gathered from its verses, plus routes that cite the whole chapter
- **Book:** the same items gathered as an index, such as all its textual notes or parallels
- The repo has no chapter or book introductions, so those two views can only collect verse data.
- The verse view needs only the versification map, so it could be built before word matching is solved.

## What we know so far
- The versification map is done, so verses can already be matched.
- First look at Ruth, matching by Strong's number within each verse: of 1,294 UHB words, 841 (65%) have one clear match, 267 repeat in the verse, and 186 have none.
- UBS lists more than one meaning for only 8 of its 1,173 word locations in Ruth.

## Steps
1. **Compare content in Ruth:** put UBS meanings, handbook "Translation" sections, HOTTP notes and images beside the current uW helps, and mark each as new, overlapping or conflicting.
2. **Test word matching in Ruth:** use word order for repeated words, then find out why the rest have no match. Check a sample by hand and report the error rate.
3. **Test Greek on one short book,** Titus, since Ruth covers only Hebrew.
4. **Review gateway-edit:** read how it loads and shows helps, and write down the JSON structure it needs. Convert the Ruth data to that JSON, including sources that UBS supplies only as XML (handbooks, HOTTP, images).
5. **Review the terms:** list the credit, share-alike and labeling rules. Mark legal questions for a person to decide.
6. **Make a sample:** a mock-up of the popup and the research card for Ruth 1, for translators and checkers to react to.
7. **Write the findings,** separating what was measured from what is judgment.

## Ready to go ahead if
- Wrong word links are rare: I suggest under 1% in the hand-checked sample. Unmatched words are labeled as unmatched, never guessed.
- Translators or checkers say the sample answers a question their current helps do not.

## Not included
- Changing any tool, matching the whole Bible, or translating UBS content

## Next steps
1. **Try the cards** with a few translators and checkers, especially the New Testament translation advice.
2. **Build the research card in gateway-edit,** following `plans/add-research-card.md` in that repo.
3. **Review the 93 images left out** because of their credits.
4. **Check the guide to textual reasons** (`guides/textual-reasons.md` in `en_resources`), with someone who knows textual criticism. Idioms, places and these reasons have been added to all 66 books.

## Please decide
- **Who should try the cards?** Real translators and checkers need to judge them.
- **Who can settle the image terms?**
