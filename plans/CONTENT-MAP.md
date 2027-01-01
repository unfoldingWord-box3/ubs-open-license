# Content map: ubs-open-license

This repo holds Bible reference data that the United Bible Societies (UBS) shares under an open license. It contains dictionaries, a word index, textual notes, parallel passages, background handbooks, image metadata and map routes. It does **not** contain a Bible text or translation.

**Basis:** repo commit `2c4d479`, surveyed 2026-12-31.
**How to read the claims here:**
- Counts and coverage were **measured** from the files, using the English edition unless stated.
- **(README)** marks something a README says that was not checked independently.
- **(inference)** marks a conclusion drawn from the data that no document in the repo confirms.

## 1. Quick map

```text
ubs-open-license/
├── dictionaries/
│   ├── hebrew/{XML,JSON}/     Hebrew dictionary + two domain lists
│   └── greek/{XML,JSON}/      Greek New Testament dictionary + domain list
├── index/WLC/{XML,JSON}/      Hebrew word index, one file per OT book
├── HOTTP/                     Old Testament textual report + two guides
├── parallel passages/         Matching passages, scored word by word
│   └── editor/                Small local web app for editing that data
├── flora-fauna-realia/XML/    Handbooks: plants, animals, human-made things
├── images/                    Image metadata (not the images themselves)
└── ubs-bible-routes/          Journey lines for maps + Bible references
```

| Dataset | Records | Bible coverage | Languages | Formats | Size |
|---|---|---|---|---|---|
| Hebrew dictionary (v0.9.4) | 7,943 entries, 16,645 meanings | OT, 39 books | en, es, fr, pt, zh-Hans, zh-Hant | XML, JSON | 606 MB for both dictionaries |
| Greek NT dictionary (v1.1) | 5,507 entries, 9,161 meanings | NT, 27 books | same six | XML, JSON | (included above) |
| Hebrew word index | 238,957 records | OT, 39 books | codes and links | XML, JSON | 110 MB |
| HOTTP textual report | 4,515 entries | 3,848 OT verses, 39 books | en, fr | XML, HTML | 8.3 MB |
| Parallel passages | 2,192 sets | OT and NT | none (codes only) | XML | 2.3 MB |
| Fauna, Flora, Realia handbooks (v1.1) | 114, 141 and 507 sections | OT, NT, deuterocanon | en, zh-Hans, zh-Hant | XML | 14 MB |
| Image metadata | 1,563 records | 15,437 verses, including deuterocanon | mainly en, zh-Hans, zh-Hant, es, ru | XML | 5.6 MB |
| Bible routes | 179 routes | OT and NT | en | GeoJSON, SVG, CSV | 2.1 MB |

**License:** CC BY-SA 4.0. You may share and adapt the data if you give credit and share your version under the same license. Individual images can have other terms (see section 6).

## 2. What each dataset contains

### Hebrew dictionary: `dictionaries/hebrew/`
Explains what each Old Testament Hebrew word means, sense by sense. It is extracted from the Semantic Dictionary of Biblical Hebrew (SDBH).

- **Word information:** lemma (dictionary form), Strong's numbers, part of speech, related words.
- **For each meaning:** a definition, glosses (short translation equivalents), semantic domain (meaning group), and the word locations where that meaning occurs.
- **Sometimes:** common phrases, synonyms, antonyms, notes on textual differences, handbook links, and map coordinates (646 meanings).
- **Example:** רָעָב (H7458), domain *Hunger*, glossed "hunger" and "famine".

### Greek New Testament dictionary: `dictionaries/greek/`
Does the same for New Testament Greek. It is a revised edition of Louw and Nida's *Greek-English Lexicon* (README).

- It has the same basic structure, plus inflection details and Louw-Nida numbers such as `23.33`.
- **3,698 meanings have comments, and many give translation advice.** Only 29 Hebrew meanings have comments.
- **Example:** λιμός (G3042), glossed "famine" and "hunger". Its comment says that in many languages the only way to talk about a famine is to say "many people were very hungry for a long time".

### Semantic domain lists: files with `Domains` in the name
These are the meaning categories, so you can find words by idea rather than spelling.

- Greek: 738 domains, on two levels.
- Hebrew lexical: 415 domains, by what a word means.
- Hebrew contextual: 216 domains, by the setting a word belongs to. No dictionary entry in this release links to this list.

### Hebrew word index: `index/WLC/`
Connects words in the Hebrew text to everything else. Each record is one word location, with links to its dictionary meaning, handbook entries, HOTTP notes, images and map coordinates.

| Link type | Records that have it |
|---|---|
| Dictionary meaning | 238,957 (all) |
| Image | 21,506 |
| Handbook or outside article | 11,297 |
| HOTTP note | 7,525 |
| Map coordinates | 4,942 |
| Article, Section | 0 (fields are empty) |

The folder has no README. "WLC" most likely means the Westminster Leningrad Codex, a digital Hebrew text (inference).

### HOTTP textual report: `HOTTP/`
The Hebrew Old Testament Text Project covers places where the Hebrew wording is uncertain, or where translations follow different wordings.

- **Each entry:** the competing readings, literal translations, a suggested rendering, the factors behind the decision, and how major versions read (RSV, NEB, BJ, LUT, TOB).
- **Ratings** run from A (very high probability) to D (highly uncertain). They apply to the reading the committee preferred.
- **Guides:** `HOTTP-RATINGS-EN.HTML` and `HOTTP-FACTORS-EN.HTML` explain the ratings and the 15 factors. French versions sit beside them.
- **Example:** Ruth 1:14 prefers "her mother-in-law" (A) over a longer reading based on the Septuagint, the ancient Greek translation.

### Parallel passages: `parallel passages/`
Groups passages that share wording, and marks which words match fully or partly.

| Kind of set | Sets |
|---|---|
| Within the Old Testament | 1,184 |
| Within the New Testament | 759 |
| Across both, such as OT quotations in the NT | 249 |

- **Use `ParallelPassages-MACULA.xml`.** It is the current, corrected version (README). `ParallelPassages.xml` is the original, kept unchanged, with 2,193 sets.
- Across the testaments, the comparison uses the Greek NT and the Septuagint, not the Hebrew (README).
- The files hold references and word codes, not the words themselves.

### Handbooks: `flora-fauna-realia/XML/`
Readable articles on things in the biblical world that may be unfamiliar.

| Handbook | Covers | Entries with a "Translation" section |
|---|---|---|
| `FAUNA_1.1_*.xml` | Animals | 100 |
| `FLORA_1.1_*.xml` | Plants and trees | 104 |
| `REALIA_1.1_*.xml` | Human-made things: tools, buildings, clothing and more | 381 |

Entries usually list the original words and where they occur, describe the item, explain any symbolism, and advise on translating it. **Example:** Flora 1.5, *Cedar*, suggests borrowing the name or using "large, beautiful tree" where cedars are unknown.

### Image metadata: `images/ubs-release.xml`
Describes photos and illustrations: title, description, credit, handbook links and Bible references. The image files are downloaded separately, using links in `images/README.md`.

### Bible routes: `ubs-bible-routes/`
Lines for 179 journeys and campaigns, such as Abram's travels and Paul's voyages. Each has a GeoJSON file (map coordinates) and an SVG file (drawing).

- `route-references.csv` lists each route's Bible references and a written description.
- `metadata.csv` numbers the Bible events and the maps for each. It has no header row.

## 3. Content by scope

**Primary scope** is what one record is about. Many datasets also link to other levels.

| Dataset | Primary scope | Also links to |
|---|---|---|
| Hebrew and Greek dictionaries | **Word** (and each meaning of it) | Exact word locations, topics |
| Hebrew word index | **Word** (one location in the text) | Meanings, topics, images, textual notes |
| HOTTP report | **Verse**, usually a word or phrase in it | Exact word locations |
| Parallel passages | **Verse or passage** | Matching words within them |
| Bible routes | **Event** | Verses, passages, whole chapters |
| Handbooks | **Topic** | Exact word locations |
| Image metadata | **Topic** (one object, place or scene) | Mostly exact word locations |
| Domain lists | **Topic** (meaning category) | Dictionary meanings, by code |
| HOTTP guides | **Whole Old Testament** | Ratings and factors in every entry |

### Word specific
- Definitions, glosses, Strong's numbers, parts of speech and domains (dictionaries)
- Which meaning a Hebrew word has at one location (Hebrew index; dictionary references for both testaments)
- Full and partial word matches (parallel passages)

### Verse or passage specific
- Textual problems and suggested renderings (HOTTP). Of 4,515 entries, 4,459 concern a single verse.
- Sets of parallel verses and verse ranges (parallel passages)
- References for each journey (`route-references.csv`)

### Chapter specific
**No dataset is organized by chapter,** and there are no chapter summaries or introductions. The only chapter-level data is incidental:
- 94 whole-chapter references in the routes file, such as `GEN 26`
- 11 in the Greek dictionary and 6 in the image metadata

### Book specific
**There are no book introductions, outlines, authorship or date notes.** The Hebrew index is split into one file per book (for example `MARBLELinks-RUT.json`), but the records inside are about words.

### Not tied to one place in the Bible
- Handbook articles, including their introductions on translating plants, animals and objects
- Domain lists, and the HOTTP ratings and factors guides

## 4. Content by user

These recommendations are judgments based on what the data contains (inference), not UBS guidance. Items are listed most useful first.

### Translator: "How do I express this in my language?"
| Data | What it helps answer |
|---|---|
| Dictionary definitions and glosses | What does this word mean *in this verse*? |
| Greek dictionary comments | How have other languages handled this idea? |
| Handbook "Translation" sections | What if we have no word for this animal, plant or object? |
| Images | What did it look like? |
| HOTTP suggestions and literal translations | Which wording should I translate where the Hebrew is uncertain? |
| Parallel passages | Where should my wording match another passage? |

### Reader: "What is happening here, and what was it like?"
| Data | What it helps answer |
|---|---|
| Handbook descriptions and symbolism | What is this thing, and why does it matter in the story? |
| Images | What did this place or object look like? |
| Bible routes and their descriptions | Where did they travel? |
| Parallel passages | Where else is this told or quoted? |
| Dictionary glosses | What is the basic sense of the original word? |

The raw files are not reader-friendly. Most readers would need an app or website that presents them.

### Researcher: "What patterns and evidence are there?"
| Data | What it helps answer |
|---|---|
| Dictionaries with their location lists | Where does each meaning occur? |
| Semantic domains | Which words share an area of meaning? |
| Hebrew word index | How do words, objects, places and textual problems connect? |
| HOTTP readings, ratings and factors | What are the variants, and why was one preferred? |
| Parallel passages with word scores | How closely do these passages agree? |
| Route and place coordinates | How does this look on a map? |

### Checker: "Is this translation accurate and consistent?"
Here a checker is someone reviewing a translation for accuracy and consistency.

| Data | What it helps answer |
|---|---|
| Dictionary meanings by location | Does the rendering fit the meaning listed for this verse? |
| Location lists for one meaning | Is the same meaning handled consistently elsewhere? |
| Parallel passages | Are matching words translated alike, and differences kept? |
| HOTTP ratings and version readings | Is an unusual rendering a mistake, or a different textual choice? |
| Handbook "Translation" sections | Is the chosen term or substitute reasonable? |

The data offers evidence for a conversation, not a pass or fail. A different rendering may be right in its context.

## 5. How the datasets connect

### Reference codes
| Code | Example | Meaning |
|---|---|---|
| UBS word code, `BBBCCCVVVSSWWW` | `01201902300044` | Book 012 (2 Kings), chapter 019, verse 023, segment 00, word 044. Words are counted in even numbers, so 044 is the 22nd. |
| MACULA code | `o120190230171` | `o` (Old Testament), book 12, chapter 019, verse 023, word 017, part 1 |
| Strong's number | `H0730` | A widely used number for a Hebrew (H) or Greek (G) word |
| Handbook key | `Flora:1.5` | Handbook name and section number |
| Written reference | `2KI 19:23` | Three-letter book code, chapter and verse |

- **UBS word codes:** dictionaries, HOTTP, images, handbooks, and the Greek texts in parallel passages.
- **MACULA codes:** the Hebrew index, and Hebrew text in parallel passages.
- **The two count words differently.** The same cedar is word 22 in one and word 17 in the other. Matching by verse is simple; matching by word needs a conversion this repo does not supply.
- In a UBS code, zeros at the end mean a whole verse or chapter.
- Realia puts a letter before its codes (`H`, `G`, `L`, `A` or `V`), probably for the source text or language (inference). Remove it before matching.

### One verse traced through everything: 2 Kings 19:23
Sennacherib boasts, through his messengers, of cutting down Lebanon's tallest cedars.

| Dataset | What it gives |
|---|---|
| Hebrew dictionary | אֶרֶז (H0730), "cedar", domain *Trees*, linked to `Flora:1.5` |
| Hebrew index | Word `o120190230171` links to that entry, `Flora:1.5` and four images |
| HOTTP | Entry `01444`: "when I mount my chariot" preferred (B) over "with the multitude of my chariots". Entry `01445`: "I" preferred (A). |
| Parallel passages | Set 948 pairs it with Isaiah 37:24 and marks the matching words |
| Handbooks | Flora 1.5 *Cedar*, Flora 1.9 *Fir*, Realia 2.15 *Chariot* |
| Images | Ten, including `WEB-0122_cedars_of_lebanon` and `WEB-0390_chariot` |
| Routes | `145. Sennacheribs defeat`, through the range 2 Kings 19:20-34 |

The Greek dictionary does not apply to an Old Testament verse.

## 6. Gaps and cautions

### Check before relying on the data
- **HOTTP links in the Hebrew index are off by one.** `HOTTP1443` in the index means entry `01444` in the report. Adding 1 gave the right verse for all 7,532 links; using the number as written did so for only 1,055.
- **Some Hebrew dictionary text is AI-generated.** The files mark these meanings and recommend a human check: Spanish 5,386 (32%), French 4,954 (30%), Portuguese 4,556 (27%). English and Chinese have none marked. The Greek files have no such field, so their status is unknown.
- **Chinese Hebrew editions are less complete:** 15,491 (Simplified) and 15,493 (Traditional) meanings, against 16,645 in English.
- **The Spanish dictionaries have gaps:** meanings or comments that were never translated, placeholder glosses such as `[Glosses - sp]`, and a few stray English words. `translations/es-419/dictionary.json` mends the 60 that affect research cards.
- **HOTTP is not all Hebrew and English.** Some "Hebrew" readings are editors' remarks in English and French, such as "Transposed to the beginning of Ps 107 / transposé au début du Ps 107". Scanning also left errors such as `0` for `O` and `l` for `1`.
- **Handbook links run into their labels.** In `<l target="FAUNA:2.14">2.14 Elephant</l>`, joining the two gives 2.142.14. Keep a space between them. This once cost the cards 127 links in 86 articles.
- **Some references and facts in the English text look wrong.** These were noticed while translating, so there may be more:

| Where | It says | Probably meant |
|---|---|---|
| Fauna 2.14 | Emperor Hadrian crossed the Alps with elephants | Hannibal |
| Fauna 2.18 | 1 Chronicles 9:25 (twice) | 2 Chronicles 9:25 |
| Fauna 2.20 | Proverbs 3:26 | Proverbs 30:26 |
| Fauna 3.17.2 | Deuteronomy 13:15 | Deuteronomy 14:16 |
| Fauna 6.13 | Psalm 22:5 | Psalm 22:6 |
| Flora 1.22 | 4.2.4 for liquidambar | 4.2.3 |
| Flora 2.6 and 2.7 | 2.12 for the sycomore | 2.11 |
| Flora 3.5.5 | Job 6:6 | 2 Kings 6:25 |
| Realia 5.8 | Matthew 3:35 | Matthew 5:35 |
| HOTTP 2 Samuel 1:18 | "ark" | "bow" (Hebrew קשת) |
| Route 148 | Joahaz, son of Hezekiah | Son of Josiah |

- **Domain lists are partly untranslated,** especially the Chinese Hebrew lists.

### Matching problems
- **Accents and vowels can be encoded differently.** A plain search for λιμός can miss the entry. Normalize text to Unicode NFC first.
- **Hebrew needs more care.** About 18,000 of 239,734 index links do not match a dictionary lemma exactly. Nearly all match once the order of vowel marks is ignored.
- **Verse numbers differ.** Routes use English numbering. The other datasets use Hebrew numbering in the Old Testament: the Hebrew dictionary has Joel 4 but no Malachi 4. To convert references to UHB and UGNT, see [VERSIFICATION.md](VERSIFICATION.md).

### Not in the repo
- Any Bible text, chapter or book introductions, or a word index for the Greek New Testament
- The image files themselves
- Handbooks in any language except English and Chinese

### Images and credit
- **Check the credit on every image before use.** Each record has its own copyright line; 29 say "Source unknown".
- **The image links in the file do not work as written.** The host is repeated, and some files are named `.JPG` where the record says `.jpg`.
- 163 records are in the `OPEN-AI` collection of AI-generated illustrations. Tell people so if you use them.
- Copyright PDFs exist for the Fauna and Flora images. There is none for Realia.

### Where the READMEs and data disagree
- Hebrew dictionary coverage is "around 90%" in the main README, but "99%" in the update notes in `dictionaries/README.md`.
- READMEs leave Portuguese out of the dictionary languages, but the files are there.
- `images/README.md` says three collections and lists four, totaling 1,412 images. The metadata has six and 1,563 records.

## 7. Where to start

| I want to... | Open |
|---|---|
| Look up a Hebrew or Greek word | `dictionaries/hebrew/JSON/UBSHebrewDic-v0.9.4-en.JSON`, `dictionaries/greek/JSON/UBSGreekNTDic-v1.1-en.JSON` |
| See everything linked to a Hebrew verse | `index/WLC/JSON/`, in the file for that book |
| Learn about an animal, plant or object | `flora-fauna-realia/XML/` |
| Understand a textual difference | `HOTTP/HOTTP.XML`, after reading `HOTTP/HOTTP-RATINGS-EN.HTML` |
| Compare parallel passages | `parallel passages/ParallelPassages-MACULA.xml` |
| Find pictures for a passage | `images/ubs-release.xml` |
| Draw a journey on a map | `ubs-bible-routes/route-references.csv`, then `ubs-bible-routes/GeoJsonRoutes/` |
