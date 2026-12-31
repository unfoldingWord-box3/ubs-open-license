# Plan: versification map from UBS data to UHB and UGNT

**Goal:** given any verse reference in this repo, find the same text in the unfoldingWord® Hebrew Bible (UHB) or Greek New Testament (UGNT).
**Targets:** UHB v3.0.0 and UGNT v0.34, the latest releases as of 2026-12-31. Both are already in `~/translationCore/resources`.
**Scope:** verses only. No UBS data files change, and nothing is committed or pushed.

## Outputs, all in `plans/`
1. `versification-map.tsv`: one row per matched pair, so a split or merged verse gets several rows.
   - UBS reference, uW reference, type, source of the match, and review status
   - Types: same, moved, split, merged, Psalm title, no match
2. `VERSIFICATION.md`: which numbering each dataset uses, how to use the map, and the open questions.
3. `build_versification_map.py`: rebuilds and checks the map when UHB or UGNT is updated.

## What we know so far
Measured with UHB v2.1.30 and UGNT v0.21, so step 1 repeats it on the target versions.
- The UBS Hebrew dictionary and index use Hebrew numbering. UHB uses English-style numbering.
- 202 UBS Hebrew verse numbers do not exist in UHB. About 1,850 more exist but point to different text.
- UHB marks the Hebrew number beside about 2,000 verses. In a rough test, all but 32 of 23,213 UBS verses were reproduced.
- Every verse cited in the UBS Greek dictionary exists in UGNT. 14 UGNT verses are not cited.
- UHB v3.0.0 still has the Hebrew number markers, and tags words with Strong's numbers.

## Steps
1. **Read the targets.** Extract every verse, Hebrew number marker and Psalm title from UHB v3.0.0, and every verse from UGNT v0.34.
2. **Build the Old Testament map** from UHB's own markers. Treat Psalm titles separately, since UHB places them before verse 1.
3. **Build the New Testament map** by matching numbers directly, then check Acts 19:40-41 and the other uncited verses.
4. **Check by content, not just by number.** For each pair, compare the Strong's numbers UBS lists for that verse with those in UHB or UGNT. Flag weak matches.
5. **Resolve the exceptions**, starting with the 32 leftovers (such as Job 40-41). Record the reason for each. Anything unproven stays marked "needs review".
6. **Identify each dataset's numbering:** HOTTP, images, the three handbooks, parallel passages and routes. Test each both ways, because one file may mix systems.
7. **Write the guide**, and add a link to it in `CONTENT-MAP.md`.

## Done when
- Every UBS verse in books 1-66 has a match or a stated reason for having none.
- Every UHB and UGNT verse is either matched or listed as unmatched.
- Known cases come out right: Joel 4:1 → 3:1, Malachi 3:19 → 4:1, Psalm 51:3 → 51:1, and an unchanged verse such as Genesis 1:1.
- Rebuilding from the same inputs gives an identical file.

## Limits
- **Word positions are not mapped.** UBS and UHB count words differently, so that is a separate project.
- **Septuagint word codes** in parallel passages have their own verse numbering. The map uses each passage's `Ref` instead.
- **Deuterocanon** has no match in UHB or UGNT. Those references are counted and listed, not mapped.
- **Likely errors in UHB's markers** are listed for the UHB team, not corrected here.

## Question for you
- Is TSV the right format, or does a particular tool need JSON or a Paratext `.vrs` file as well? I will use TSV unless you say otherwise.
