# Research cards in other languages

`build_research_cards.py --lang <code>` reads a folder here. So far there is `es-419`, tried with Ruth and Titus.

```sh
python3 plans/build_research_cards.py RUT TIT --lang es-419 --out <es-419_resources> --image-cache <folder>
```

| File | Contents |
|---|---|
| `ui.json` | Wording written by the script. `_` holds the settings: which UBS dictionary edition, book names, and patterns for how that edition says "literally" and "hence". |
| `text.json` | Our translation of text UBS has only in English, as `{English: translation}` |

**Rules**
- What goes on a card is decided from the English data, so file names and choices are the same in every language.
- Text that is missing from `text.json` is listed and stops the build. So does text whose English has changed.
- In `text.json`, write a verse as `⟦RUT 1 1⟧` (its name is added) and an article as `⟦Realia:9.1|9.1 Vino⟧`. Keep Hebrew, Greek and `*italic*` words as they are.

**Status of es-419**
- `text.json` and `ui.json` were written by AI and no person has reviewed them.
- Hebrew dictionary text that UBS marks as AI-generated is marked *(IA)* on the cards. The Greek files have no such field.
- The other 64 books still need about 400,000 words translated: handbooks, textual notes, routes and captions.
- Before building them, check the few definitions outside Ruth and Titus whose Spanish wording is irregular. 13 of 1,764 lose their "literally" part.
