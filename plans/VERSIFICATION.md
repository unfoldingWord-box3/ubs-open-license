# Versification map: UBS data to UHB and UGNT

The UBS data numbers Old Testament verses the way Hebrew Bibles do. The unfoldingWord® Hebrew Bible (UHB) numbers them the way most English Bibles do. The same number can therefore point to different text: UBS Joel 3:1 is UHB Joel 2:28.

`versification-map.tsv` converts between the two. It also covers the New Testament, for the unfoldingWord® Greek New Testament (UGNT).

**Built from:** UHB v3.0.0, UGNT v0.34, UBS Hebrew dictionary v0.9.4 and Greek dictionary v1.1, on 2026-12-31.

## What you need to know
- **Convert every Old Testament reference from the UBS data, except in Bible routes.** Routes already use English numbering.
- **Do not wait for an error.** Of the 2,039 UBS references that change, 202 do not exist in UHB. For 1,833, the number exists but points to the wrong text, and nothing will warn you.
- **28 books are affected.** More than half of the changes are in Psalms, usually because the Hebrew numbering counts the title as a verse.
- **New Testament numbers match,** except that UBS Acts 19:40 covers UGNT 19:40 and 19:41.

## Which numbering each dataset uses

| Dataset | Old Testament numbering | How we know |
|---|---|---|
| Hebrew dictionary | Hebrew | Tested: its words match UHB after conversion |
| Hebrew word index | Hebrew | Same set of 23,213 verses as the dictionary |
| HOTTP | Hebrew | Tested: the Hebrew wording fits |
| Images | Hebrew | Tested: the words at each location fit |
| Fauna, Flora, Realia | Hebrew | Tested: the words at each location fit |
| Parallel passages, Hebrew text | Hebrew | Every word code agrees with its reference |
| Parallel passages, Septuagint text | Hebrew in `Ref` | README; two references exist only in Hebrew numbering |
| Bible routes | English | README; every verse tested exists in UHB |

No dataset showed evidence of mixing the two systems. A small share of references could not be decided either way, mostly because there was too little wording to compare.

### How many references change

| Dataset | References that change | References that stay the same |
|---|---|---|
| Hebrew dictionary | 20,831 | 270,608 |
| Images | 3,406 | 62,466 |
| HOTTP | 1,161 | 11,720 |
| Realia | 788 | 14,137 |
| Fauna | 196 | 3,016 |
| Flora | 128 | 1,665 |

Counts are for books 1-66 and include New Testament references.

## How to use the map

| Column | Meaning |
|---|---|
| `ubs_ref` | Reference in the UBS data. Empty if UBS has no such verse. |
| `uw_ref` | Reference in UHB or UGNT |
| `type` | How the two relate (see below) |
| `source` | Same number, UHB's own marker, or reviewed by hand |
| `content_match` | 0 to 1: how well the words on both sides agree |
| `status` | `confirmed` or `needs review`. Every row is currently confirmed. |
| `note` | Reason for anything unusual |

| Type | Rows | Meaning |
|---|---|---|
| `same` | 29,114 | Same number, same text |
| `moved` | 1,964 | Different number, same text |
| `Psalm title` | 68 | The UBS verse is a title in UHB |
| `merged` | 8 | One uW verse holds text from two UBS verses |
| `split` | 7 | One UBS verse is spread over two uW verses |
| `no match` | 14 | The uW verse has no counterpart cited in the UBS data |

1. Look up `ubs_ref` and collect **all** matching rows. A split verse has two.
2. **Psalm titles use verse 0,** so `PSA 51:0` is the title of Psalm 51. UHB stores it before verse 1.
3. To go from uW to UBS, look up `uw_ref` instead.
4. For a range, convert every verse in it. A range can cross a chapter after conversion.

Psalm 90:1 is a special split: its first words are the title in UHB (`PSA 90:0`), and the rest is `PSA 90:1`.

## Verses that need special handling

**Merged:** one UHB verse holds two UBS verses.

| UHB | UBS |
|---|---|
| Numbers 26:1 | 25:19 and 26:1 |
| 1 Samuel 20:42 | 20:42 and 21:1 |
| 1 Kings 22:43 | 22:43 and 22:44 |
| 1 Chronicles 12:4 | 12:4 and 12:5 |

The titles of Psalms 51, 52, 54 and 60 also hold two UBS verses each.

**Split:** Psalm 13:6 is UHB 13:5 and 13:6. Isaiah 63:19 is UHB 63:19 and 64:1. Acts 19:40 is UGNT 19:40 and 19:41.

**No match:**
- **Nehemiah 7:68** in UHB is bracketed and taken from Ezra 2:66. UBS 7:68 is UHB 7:69.
- **13 New Testament verses** that the UBS Greek dictionary does not cite: Matthew 17:21, 18:11, 23:14; Mark 7:16, 9:44, 9:46, 11:26, 15:28; Luke 17:36, 23:17; Acts 8:37, 24:7; Romans 16:24.

## For the UHB team
In ten verses, UHB's Hebrew marker gives a verse number but not the new chapter, so software reading it lands in the wrong chapter. The map corrects these:

| UHB verse | Marker now | Should be |
|---|---|---|
| 2 Kings 11:21 | 1 | 12:1 |
| Job 41:2 to 41:8 | 26 to 32 | 40:26 to 40:32 |
| Daniel 5:31 | 1 | 6:1 |
| Jonah 1:17 | 1 | 2:1 |

## How it was checked
- **All verses are accounted for:** 23,213 UBS Hebrew verses, 7,944 UBS Greek verses, and every UHB and UGNT verse.
- **The words agree.** Strong's numbers were compared on both sides. For moved verses, the typical match is 0.95 with the map, and 0.00 if the number is used unconverted.
- **An independent table agrees.** A standard English-to-Hebrew versification table gives the same answer for 31,142 of 31,153 uW verses. The other 11 are splits, merges and title verses that it handles more simply.
- **Repeated wording:** 21 verses resemble a neighbor closely, so they were confirmed by the verses on both sides.

## Limits
- **Verses only.** UBS and UHB count words differently, so word positions still need their own mapping.
- **Deuterocanon is not covered.** Those references number 5,275 in images, 1,812 in Realia, 371 in Fauna and 131 in Flora.
- **Septuagint word codes** in parallel passages follow a third numbering. Convert the `Ref`, not the codes.

## Rebuilding
Run this again when UHB, UGNT or the UBS dictionaries change. It takes about six seconds and needs only Python 3.

```sh
python3 plans/build_versification_map.py          # rebuild
python3 plans/build_versification_map.py --check  # confirm the file is current
```

It reads UHB and UGNT from `~/translationCore/resources`. Use `--uhb` and `--ugnt` for other folders. It stops if a verse is unaccounted for or a hand correction no longer fits.
