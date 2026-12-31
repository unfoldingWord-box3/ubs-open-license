# Plan: content map of ubs-open-license

**Repo:** `~/Development/Scripture/ubs-open-license`. The `Misc/` folder of the same name holds only leftover IDE settings.
**Output:** one Markdown document, `plans/CONTENT-MAP.md`. No data files change, and nothing is committed or pushed.

## What the document will contain
1. **Quick map:** folder tree, with one line on each dataset's purpose, formats, languages, size and license.
2. **Dataset explanations:** what each holds, its key fields, one short real example, and a plain definition of any jargon.
   - Hebrew dictionary (7,943 entries) and Greek NT dictionary (5,507 entries), plus their domain lists
   - Hebrew word index (`index/WLC`, 39 OT books), HOTTP textual report (4,515 entries), parallel passages (about 2,190 sets)
   - Fauna, Flora and Realia handbooks, image metadata (1,563 records), Bible routes (179)
3. **Content by scope:** each dataset gets a primary scope, plus any finer or coarser links.
   - **Word:** dictionaries, Hebrew index, and the word-level links in HOTTP, handbooks and images
   - **Verse or passage:** parallel passages (with word matches inside), HOTTP entries, route references
   - **Chapter:** no dedicated dataset found; only a few chapter-level references in the Greek dictionary, images and routes
   - **Book:** no book introductions found; the Hebrew index is only *split into files* by book
   - **Topic or whole Bible:** handbooks, semantic domains, routes by event, HOTTP ratings and factors guides
4. **Content by user:** for translator, reader, researcher and checker, list the most useful data, the question it answers, and where to find it. These are my judgments and will be labeled that way.
5. **How it connects:** reference codes (`BBBCCCVVVSSWWW`), MACULA ids, Strong's numbers, and links between datasets, with one verse traced through all of them.
6. **Gaps and cautions**
   - About 27–32% of Spanish, French and Portuguese Hebrew senses are marked AI-generated, with a human check recommended
   - No Greek word index; the index's article and section links are all empty; image files are downloaded separately
   - READMEs disagree with the data or each other (Hebrew coverage 90% vs 99%, image collections, languages)
   - Images carry their own copyright credits; verse numbering differs between datasets

## Steps
1. Count records, languages and reference levels with a read-only script kept outside the repo.
2. Read sample entries from every dataset, including the handbooks' translation advice and the HOTTP guides.
3. Write the document, marking what is measured, what a README claims, and what is my inference.
4. Check it: every path exists, every count matches a fresh run, and every example is copied from the data.

## Defaults to correct if wrong
- "Checker" means someone reviewing a translation for accuracy and consistency.
- The map covers only what is in this repo.

## Phase 2 (later, not part of this work)
- Explore how unfoldingWord tools might use this data, with the finished map as the starting point. It gets its own plan.
