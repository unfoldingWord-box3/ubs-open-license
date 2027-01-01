# Research cards in other languages

`build_research_cards.py --lang <code>` reads a folder here. So far there are `es-419`, Latin American Spanish, `pt-br`, Brazilian Portuguese, and `fr`, French, each for all 66 books.

```sh
python3 plans/build_research_cards.py <all 66 book codes> --lang es-419 --out <es-419_resources> --image-cache <folder>
python3 plans/build_research_cards.py <all 66 book codes> --lang pt-br --out <pt-br_resources> --image-cache <folder>
python3 plans/build_research_cards.py <all 66 book codes> --lang fr --out <fr_resources> --image-cache <folder>
```

| File | Contents |
|---|---|
| `ui.json` | Wording written by the script. `_` holds the settings: which UBS dictionary edition, book names, and patterns for how that edition says "literally" and "hence". Two are only for French: `"textual": "FR"` takes the textual notes from the committee's own French in `HOTTP.XML`, and `"typography": "french"` puts a space inside « » and before `: ; ! ?` when a card is saved. |
| `text.json` | Our translation of text UBS has only in English, as `{English: translation}` |
| `dictionary.json` | Optional. Corrections to the first sense of an entry in UBS's own dictionary, by language and UBS meaning id. A field such as `Glosses` replaces UBS's; `replace` swaps one piece of text for another. `AIGenerated` marks wording that AI translated. |
| `notes.json` | Optional, with `textual`. Corrections to UBS's own textual notes, by note id and part (`remark`, `suggestion`, `literal 1`...): `[[old, new], ...]` mends typing errors, and a plain string fills a gap. |

**Rules**
- What goes on a card is decided from the English data, so file names and choices are the same in every language.
- Text that is missing from `text.json` is listed and stops the build. So does text whose English has changed, and a correction that no longer fits.
- In `text.json`, write a verse as `⟦RUT 1 1⟧` (its name is added) and an article as `⟦Realia:9.1|9.1 Vino⟧`. Keep Hebrew, Greek and `*italic*` words as they are.
- Image credits are in `text.json` too. Translate the connecting words, places and "Public domain". Keep names, museums, titles of works, file names, links, dates and license names exactly as they are.
- For French, write quotes as “ ”, apostrophes as ', and no space before `: ; ! ?`. The script does the rest.
- When two articles share an English title, such as "Broom", add a key with the article's number: `"Realia:5.21.2 Broom": "Escoba"`.

**Status of es-419**
- `text.json`, `ui.json` and the filled gaps in `dictionary.json` were written by AI. Programs checked them for lost references, numbers, Hebrew and Greek, and AI read samples. **No person has reviewed them.**
- Hebrew dictionary text that UBS marks as AI-generated is marked *(IA)* on the cards. The Greek files have no such field.

**For a Spanish reviewer to check first**
- **Plants and animals:** búbalo (hartebeest), damán (hyrax), esperanza (katydid), búho (any owl), mejorana for the Hebrew *’ezov* but hisopo for "hyssop", plátano oriental (plane tree, though *plátano* also means banana), estoraque (styrax and storax), jara (rock rose)
- **Objects:** tela áspera (sackcloth; many readers know *cilicio*), féretro and ataúd (bier and coffin), candelabro and candelero (lampstand), mampara (the tabernacle's entrance screen), the jewelry list of Isaiah 3
- **Names** follow Reina-Valera spelling from memory and were not checked against a text
- **Textual notes** on hard verses: Job 36:33, Psalms 68:30-31, 110:3 and 139:16, Proverbs 26:7-10 and 30:1, Ecclesiastes 3:16-18. In many notes the source is terse or damaged.
- **Model translations in verse,** in the articles on birds, snakes and insects

**Status of pt-br**
- `text.json` and `ui.json` were written by AI, with the same program checks as es-419. **No person has reviewed them.**
- `dictionary.json` has UBS corrections and filled gaps from [pt-br_uhal](https://git.door43.org/unfoldingWord/pt-br_uhal) and [pt-br_ugl](https://git.door43.org/unfoldingWord/pt-br_ugl) (`sources/ubs/pt_*.tsv`), plus the literal meanings of about 45 Greek idioms, which the UBS Portuguese edition leaves out. When those tables change, update this file too.
- Dictionary text that UBS or we wrote with AI is marked *(IA)* on the cards.
- God's name is *o SENHOR* for "the LORD" and *Javé* for "Yahweh". Hebrew "you" is *tu* or *vós* in the textual notes, to show whether it is singular or plural.

**For a Portuguese reviewer to check first**
- **Plant names**: several were coined or adapted from English, such as *capim-gengibre*, *capim-camelo*, *cardo-rolador*, *clava-de-cão*, *acácia-guarda-chuva* and *pimpinela-espinhosa*.
- **Animal names**: many owls, vultures, vipers, lizards and antelopes have European Portuguese or adapted names, such as *búbalo*, *cabrito-do-mato*, *peneireiro* and *abutre-real*. English "cobra" is *naja*. Locust and grasshopper are both *gafanhoto*, told apart as *gafanhoto de enxame* and *gafanhoto comum*.
- **Rare names of people and places**, written without checking a Bible: Joshua 13–21, 1 Samuel 30, Ezra and Nehemiah, Jeremiah 39:3, Ezekiel 27:19 and 47:16, Micah 1, and the routes.
- **Worship and household terms**: *candelabro* (tabernacle) and *candeeiro* (household), *lamparina*, *braseiro*, *interdito* (ban), *postes de Aserá*, and the temple terms in Ezekiel 40–43.
- **Clothing, jewelry and measures**: the list in Isaiah 3, *alqueire* for "bushel", *quarto de galão* for "quart".
- **Textual note terms**: *a Comissão*, *classificação* (rating), *Fator* (factor), *leitura*, *conjetura*.
- **Passages where the English is hard to follow**: Deuteronomy 33, Judges 5, 1 Samuel 2:29–32, Job 28–41, Psalms 16–17, 110:3 and 139:14–20.

**Status of fr**
- The textual notes are the UBS committee's own French from `HOTTP.XML`. `notes.json` mends about 230 passages, mostly typing and scanning errors, and translates two that UBS left in English.
- `text.json` (articles, captions, credits, routes) and `ui.json` were written by AI, with the same program checks as es-419. **No person has reviewed them.**
- `dictionary.json` has corrections to the UBS French dictionaries, and missing entries that AI translated. The Greek part comes from [fr_ugl](https://git.door43.org/unfoldingWord/fr_ugl) 0.3 (`sources/ubs/fr_*.tsv`), with three texts kept shorter or mended for the cards. The Hebrew part comes from [fr_uhal](https://git.door43.org/unfoldingWord/fr_uhal) 0.3 in the same way, but 28 senses, such as the names of the feasts, keep the cards' own wording. When those tables change, update this file too. AI found these corrections, mainly with a spell check, and **has not read all of the UBS French**. Dictionary text that UBS or we wrote with AI is marked *(IA)* on the cards.
- God's name is *le SEIGNEUR* for "the LORD" and *Yahvé* for "Yahweh". The textual notes keep the committee's own name forms, such as *Hébrôn* and *Çadoq*, so they can differ from the articles.

**For a French reviewer to check first**
- **Birds, reptiles and antelopes**, named from memory: hibou and chouette, épervier (hawk), hirondelle de fenêtre (martin), échide, fouette-queue, bubale, oréotrague, hippotrague. Locust is *criquet* and grasshopper *sauterelle*.
- **Plants and woods**: férule (the galbanum plant, "fennel" in English), herbe-gingembre, pimprenelle épineuse, the thistles, sabine d'Orient, cynomorium, bois d'algummim; *pol* as *fève* or *haricot*
- **Worship terms**: propitiatoire, petite pelle and brasero for *machtah*, encens (oliban), pectoral and pochette, rebord and corniche, Fête des Huttes
- **Clothing, jewelry and instruments**: the list in Isaiah 3:18-23, hochet and crécelle, cithare, cor; *dot* for bride price
- **Names in the routes**, which mix Segond and Nouvelle Bible Segond forms: Hatsor, Tsorea, Beer-Shéba, Joïaqim
- **Arguments about English words**, which work differently in French: "ark" and "box", "corn" and "grain", floor numbering, rod and staff in Psalm 23:4
