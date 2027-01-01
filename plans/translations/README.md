# Research cards in other languages

`build_research_cards.py --lang <code>` reads a folder here. So far there is `es-419`, Latin American Spanish, for all 66 books.

```sh
python3 plans/build_research_cards.py <all 66 book codes> --lang es-419 --out <es-419_resources> --image-cache <folder>
```

| File | Contents |
|---|---|
| `ui.json` | Wording written by the script. `_` holds the settings: which UBS dictionary edition, book names, and patterns for how that edition says "literally" and "hence". |
| `text.json` | Our translation of text UBS has only in English, as `{English: translation}` |
| `dictionary.json` | Optional. Corrections to the first sense of an entry in UBS's own dictionary, by language and UBS meaning id. A field such as `Glosses` replaces UBS's; `replace` swaps one piece of text for another. `AIGenerated` marks wording that AI translated. |

**Rules**
- What goes on a card is decided from the English data, so file names and choices are the same in every language.
- Text that is missing from `text.json` is listed and stops the build. So does text whose English has changed, and a correction that no longer fits.
- In `text.json`, write a verse as `⟦RUT 1 1⟧` (its name is added) and an article as `⟦Realia:9.1|9.1 Vino⟧`. Keep Hebrew, Greek and `*italic*` words as they are.
- Image credits are in `text.json` too. Translate the connecting words, places and "Public domain". Keep names, museums, titles of works, file names, links, dates and license names exactly as they are.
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
