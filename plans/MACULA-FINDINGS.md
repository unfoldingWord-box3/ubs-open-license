# MACULA findings: what to use for translators and checkers

**Recommendation**
1. **Added:** MACULA's word tables now highlight 345 of the 423 parallel passages we used to list without text.
2. **Try next, on a small scale:** who "he", "she" or "they" means. It is accurate enough to test, and fills a real gap.
3. **Wait or leave out** the rest, as listed below.

**Tested on 2026-12-31:** macula-greek `8423afe`, macula-hebrew `47db250bd`, UHB v3.0.0, UGNT v0.34, and translationNotes, ULT and UST from Door43. No MACULA data or tools were changed. The parallel passages were added to the cards afterward (section 3).

## What to do with each item

| Data | Decision | Why |
|---|---|---|
| Word tables, for parallel passages | **Added** | Measured and reliable (section 3) |
| Who a pronoun or verb refers to | **Try on the card** | Few errors, but the labels need work (section 2) |
| Who does what to whom | **Wait** | Accurate, but mostly repeats the item above, and Hebrew and Greek label the doer differently |
| Time, place and reason labels | **Wait** | Greek only. Accuracy not tested. |
| Phrases and clauses (trees) | **Leave out** | Needs grammar training. My judgment; not tested with users. |
| Septuagint equivalents | **Leave out of the cards** | More useful to researchers. Could suit the popup later. |
| English glosses | **Leave out** | ULT and UST do this better, and the Hebrew `gloss` column has SIL's own license |
| Figures of speech, word meanings | **Leave out** | Already ours, or already from UBS |

## 1. Do MACULA's words match ours?
Yes. Words were matched by position and spelling, across the whole Bible.

| | Hebrew to UHB | SBLGNT to UGNT | Nestle 1904 to UGNT |
|---|---|---|---|
| Our words linked | 99.93% | **99.64%** | 99.52% |
| Linked words spelled the same | 99.61% | 99.36% | 99.33% |
| Dictionary form or Strong's number agrees | 97.29% | 99.13% | 99.49% |

- **Use the SBLGNT edition.** It is the closer fit.
- Most disagreements are different numbering habits, not wrong links. For example, הלך is H1980 in one and H3212 in the other.
- **Likely wrong links are rare:** words that differ in both spelling and dictionary form number 187 in Hebrew (0.06%) and 135 in SBLGNT (0.10%). Some of these are only text differences. This is well under the 1% limit.

## 2. Is "who is he?" accurate?

**I read 200 random links** in Ruth, Titus, Psalm 22 and Joel.

| | Pronoun and subject links | Who does what |
|---|---|---|
| Right | 92 | 96 |
| Incomplete or misleading | 5 | 2 |
| Wrong | 2 | 2 |
| Points to itself, so no help | 1 | 0 |

- **These rates rest on my judgment** until someone reviews [MACULA-REVIEW-LIST.md](MACULA-REVIEW-LIST.md). With 100 links each, a 2% error rate could really be anywhere from under 1% to about 7%. That could be over the 5% limit.
- **Second check, against translationNotes:** 1,052 of our pronoun notes name a person and could be compared by program. MACULA has the same name in 691. I read 32 of the other 361: most describe the same person differently, such as "man" for Moses, and 3 truly disagree. That suggests about 3% overall.

**What it adds**
- translationNotes has pronoun notes on 4,169 verses. MACULA has at least one link in 28,556 verses of 31,152.
- In Ruth, 5 of our 293 notes say who a pronoun means. In Titus, 14 of 206 do.
- gateway-edit's popup shows a word's meaning and grammar, not who it refers to.

**What must be handled first**
- **Labels:** in Hebrew, 63% of "he, she, they" links lead to a description, not a name. "She" in Ruth 1:6 leads to "the woman", not "Naomi".
- **"We" and "you all":** Titus 2:12 lists Paul, Titus, older men, older women and others. Our note says simply "Paul, Titus, and all believers". Leave these out.
- **Links to a verb:** 441 Hebrew and 671 Greek links lead to an action, such as "was stirred" in Ruth 1:19. Leave these out.
- **Dead links:** repair 3,743 by using the word's last part, and drop the other 33.
- **Causatives:** the Hebrew doer is `AA` when there is one, otherwise `A0`.

## 3. Better highlighting in parallel passages

Today we leave out the text when word numbers do not fit. MACULA's tables link each word directly.

- **It gives the same answer where we already trust ours:** 59,712 of 59,713 words.
- **It places every word in 209 of 219 Hebrew passages and 154 of 204 Greek ones** that we now list without text.
- Dictionary forms also fit for 86% of the Hebrew words and 96% of the Greek words in those passages. The rest need a look before use.
- **Counting words is still tried first.** 48 Greek passages that it handles have a word that the tables do not place.

**Result, 2026-12-31:** 345 passages were recovered. That is 18 fewer than the 363 above, because the final rule also requires each word to have the same spelling, or an agreeing dictionary form or Strong's number. The words whose dictionary forms did not fit were checked: nearly all are only listed under a different spelling. 729 cards gained text, and 2,996 cards now carry the MACULA credit. The table is `parallel-word-links.tsv`, made by `build_parallel_links.py`.

## 4. Examples in plain wording

My wording, based on MACULA's links.

**Ruth 2:10**
- "**she** fell on her face": Ruth
- "Why have I found favor in **your** eyes?": Boaz

**Ruth 2:20**
- "blessed be **he**": Boaz
- "**who** has not forsaken his kindness": MACULA says Yahweh. *Our note says it could also be Boaz, so the card should not sound certain.*

**Titus 1:9 and 1:13**
- "so that **he** may be able to encourage": the overseer (1:7)
- "rebuke **them** sharply": the Cretans. *Our note gives more than one possibility.*

## 5. Credit and terms

**Credit is needed as soon as MACULA data is used,** and some already is: the Hebrew parallel passages on our cards were marked with MACULA word ids. The cards that use it and the `en_resources` README now credit it. The license asks for this wording:

> MACULA Hebrew Linguistic Datasets, available at https://github.com/Clear-Bible/macula-hebrew/

> MACULA Greek Linguistic Datasets, available at https://github.com/Clear-Bible/macula-greek/

Also give © Biblica, Inc, a link to [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), and say what we changed. Any card section built from MACULA data should carry this in its footer.

- **Pronoun links, frames and word tables** are listed as Clear's own data under CC BY 4.0.
- **UBS domains and senses** are "used with permission". Take them from ubs-open-license instead.
- **SIL glosses (the Hebrew `gloss` column): do not publish.** SIL's license limits commercial use, which does not fit our CC BY-SA cards [my reading].
- **For a person to decide:** whether this reading of the SIL and UBS terms is right.

## Suggested next steps
1. Have a Hebrew and a Greek reader go through the review list.
2. Try a "Who is meant" section for Ruth and Titus in a separate folder: "he, she, they" only, with names where possible. Show it to translators before going further.
3. Tell the MACULA team about the 3,776 dead links and the missing SIL license note.

## Not tested
- Accuracy outside the four sampled passages, apart from the comparison with translationNotes
- Time, place and reason labels, word senses, and the trees
- Whether translators find any of this helpful
