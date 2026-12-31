#!/usr/bin/env python3
"""Build versification-map.tsv: UBS verse references -> UHB / UGNT verse references.

Python 3 only, no packages. Reads the UBS data in this repo and the translationCore
JSON editions of UHB and UGNT. Writes only the TSV (nothing with --check).

  python3 build_versification_map.py            build, and print a report
  python3 build_versification_map.py --check    rebuild in memory and compare with the TSV

How a match is made
  OT  UHB marks the Hebrew verse number (USFM \\va) wherever it differs from its own.
      Each word is assigned to a Hebrew verse from those markers, so a verse can be
      split or merged. OVERRIDES corrects markers that are incomplete.
  NT  Same number, plus OVERRIDES.
Each match is then tested by content: the Strong's numbers that the UBS dictionaries
list for the verse are compared with those tagged in UHB or UGNT.
"""
import argparse, collections, csv, glob, io, json, os, re, sys, unicodedata
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
OUT = os.path.join(HERE, 'versification-map.tsv')
TC = os.path.expanduser('~/translationCore/resources/')
BOOKS = ('GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA PRO ECC SNG ISA JER LAM '
         'EZK DAN HOS JOL AMO OBA JON MIC NAM HAB ZEP HAG ZEC MAL MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH PHP COL '
         '1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD REV').split()
NUM = {b: i + 1 for i, b in enumerate(BOOKS)}
HEADER = ['ubs_ref', 'uw_ref', 'type', 'source', 'content_match', 'status', 'note']


def ref(text):
    book, rest = text.split(' ')
    c, v = rest.split(':')
    return NUM[book], int(c), int(v)


def fmt(r):
    return f'{BOOKS[r[0] - 1]} {r[1]}:{r[2]}' if r else ''


NO_CHAPTER = 'UHB marker gives the verse but omits the new chapter'
# uW verse -> (UBS verse, reason). Every entry was checked against the wording.
OVERRIDES = {
    '2KI 11:21': ('2KI 12:1', NO_CHAPTER),
    'DAN 5:31': ('DAN 6:1', NO_CHAPTER),
    'JON 1:17': ('JON 2:1', NO_CHAPTER),
    **{f'JOB 41:{v}': (f'JOB 40:{v + 24}', NO_CHAPTER) for v in range(2, 9)},
    'NEH 7:68': (None, 'UHB brackets this verse and takes it from Ezra 2:66; it is not in the UBS Hebrew numbering'),
    'ACT 19:41': ('ACT 19:40', 'UBS Acts 19:40 includes the words UGNT numbers as 19:41'),
}
OVERRIDES = {ref(k): (ref(u) if u else None, why) for k, (u, why) in OVERRIDES.items()}
# UBS verses with too few comparable words to score, checked by reading both sides.
HAND_CHECKED = {ref(k): why for k, why in {
    'LUK 24:48': 'Only three words; all three agree',
    'JHN 5:4': 'UBS cites one word here, and UGNT has it',
    'ACT 15:34': 'UBS cites one name here (Silas), and UGNT has it',
    'ACT 28:29': 'UBS cites one word here, and UGNT has it',
}.items()}


def words_and_markers(objects):
    for x in objects:
        yield x
        yield from words_and_markers(x.get('children') or [])


def load_uw(path, books):
    """{uW verse: [[UBS verse, [Strong's], source, note], ...]}. Verse 0 is a Psalm title."""
    text = {}
    for b in books:
        files = [f for f in glob.glob(f'{path}/{b.lower()}/*.json') if os.path.basename(f)[:-5].isdigit()]
        if not files:
            sys.exit(f'No chapters found for {b} in {path}')
        for f in sorted(files):
            c = int(os.path.basename(f)[:-5])
            with open(f, encoding='utf-8') as h:
                chapter = json.load(h)
            for v, body in chapter.items():
                here = (NUM[b], c, 0 if v == 'front' else int(v))
                parts = [[(NUM[b], c, here[2] or 1), [], 'same number', '']]
                for x in words_and_markers(body['verseObjects']):
                    if x.get('tag') == 'va':
                        m = re.fullmatch(r'(?:(\d+):)?(\d+)[a-z]?', x['content'].strip())
                        if not m:
                            sys.exit(f'Unreadable marker {x["content"]!r} at {fmt(here)}')
                        parts.append([(NUM[b], int(m[1] or c), int(m[2])), [], 'UHB marker', ''])
                    elif x.get('type') == 'word':
                        s = x.get('strong', '')
                        # UHB: "c:H1234a". UGNT: "G12340" (the last digit is an extension).
                        m = re.search(r'H(\d+)', s) or re.match(r'G(\d{4})\d$', s)
                        parts[-1][1].append(int(m[1]) if m else 0)
                parts = [p for p in parts if p[1]]
                if here in OVERRIDES:
                    if len(parts) != 1:
                        sys.exit(f'Override at {fmt(here)} no longer fits the text; review it')
                    u, why = OVERRIDES[here]
                    parts[0][0], parts[0][2:] = u, ['reviewed by hand', why]
                if here[2] or parts:
                    text[here] = parts
    return text


def load_lexicon(file, skip_prefixes):
    """All verses cited, and {verse: [set of Strong's per word]} where Strong's numbers exist."""
    cited, words = set(), collections.defaultdict(set)
    for entry in ET.parse(os.path.join(REPO, file)).getroot():
        strongs = frozenset(int(re.search(r'\d+', s.text)[0]) for s in entry.iter('Strong')
                            if re.search(r'\d', s.text or ''))
        letters = [ch for ch in unicodedata.normalize('NFD', entry.get('Lemma')) if unicodedata.category(ch)[0] == 'L']
        for r in entry.iter('LEXReference'):
            m = re.match(r'(\d{3})(\d{3})(\d{3})\d\d(\d{3})', r.text or '')
            if m and int(m[3]):
                verse = tuple(int(x) for x in m.groups()[:3])
                cited.add(verse)
                # UHB tags prefixed particles differently, so one-letter Hebrew words are not compared.
                if strongs and not (skip_prefixes and len(letters) < 2):
                    words[verse].add((int(m[4]), strongs))
    return cited, {v: [s for _, s in w] for v, w in words.items()}


def match(ubs_words, uw_words):
    """0-1: how well two verses share vocabulary, in both directions (F score)."""
    uw = [x for x in uw_words if x]
    if not ubs_words or not uw:
        return 0.0
    have, known = set(uw), set().union(*ubs_words)
    a = sum(bool(s & have) for s in ubs_words) / len(ubs_words)
    b = sum(x in known for x in uw) / len(uw)
    return 2 * a * b / (a + b) if a + b else 0.0


def build(job):
    path, books, lexicon, hebrew = job
    text = load_uw(path, books)
    ubs, words = load_lexicon(lexicon, hebrew)
    if hebrew:
        for f in glob.glob(os.path.join(REPO, 'index/WLC/JSON/*.json')):
            with open(f, encoding='utf-8-sig') as h:
                for i in re.findall(r'o(\d\d)(\d{3})(\d{3})\d+', h.read()):
                    ubs.add(tuple(map(int, i)))
    by_ubs, near = collections.defaultdict(list), collections.defaultdict(list)
    for w, parts in text.items():
        all_words = [x for p in parts for x in p[1]]
        near[w[:2]].append((w, all_words))
        for p in parts:
            by_ubs[p[0]].append((w, p))
    rows = []
    for u in sorted(k for k in set(by_ubs) | ubs if k):
        links = by_ubs.get(u, [])
        if not links or u not in ubs:
            why = 'No verse with this number in uW' if not links else 'Not cited in the UBS data'
            for w in [w for w, _ in links] or [None]:
                rows.append((None if links else u, w, 'no match', 'none', '', 'needs review' if u in ubs else 'confirmed', why))
            continue
        pooled = match(words.get(u, []), [x for _, p in links for x in p[1]])
        # The mapped text must fit at least as well as any single verse in this or a neighboring chapter.
        mine = {w for w, _ in links}
        rival = 0.0
        if pooled < 0.95:
            chapters = {(u[0], u[1] + d) for d in (-1, 0, 1)} | {w[:2] for w in mine}
            rival = max((match(words.get(u, []), t) for c in chapters for w, t in near.get(c, []) if w not in mine),
                        default=0.0)
        good = pooled >= 0.4 and pooled >= rival
        for w, p in links:
            several = len({q[0] for q in text[w]}) > 1
            kind = ('Psalm title' if w[2] == 0 else 'split' if len(mine) > 1 else 'merged' if several
                    else 'same' if u == w else 'moved')
            if kind == 'split' and several:
                sys.exit(f'{fmt(u)} is both split and merged; the types need extending')
            rows.append((u, w, kind, p[2], f'{pooled:.2f}', 'confirmed' if good else 'needs review',
                         p[3] or ('' if good else f'Another nearby verse scores {rival:.2f}')))
    for w, p in by_ubs.get(None, []):
        rows.append((None, w, 'no match', p[2], '', 'confirmed', p[3]))
    # Repeated wording ("The word of the LORD came...") can fit several verses equally well.
    # Accept a good match when the verses on both sides are confirmed and run in order.
    simple = {r[0]: r for r in rows if r[2] in ('same', 'moved', 'Psalm title')}
    order, seat = sorted(ubs), {w: i for i, w in enumerate(sorted(text))}
    place = {u: i for i, u in enumerate(order)}
    for n, r in enumerate(rows):
        if r[5] != 'needs review' or r[0] not in simple:
            continue
        i = place[r[0]]
        sides = [simple.get(order[j]) for j in (i - 1, i + 1) if 0 <= j < len(order)]
        if r[0] in HAND_CHECKED:
            rows[n] = (*r[:5], 'confirmed', HAND_CHECKED[r[0]])
        elif float(r[4]) >= 0.65 and len(sides) == 2 and all(
                q and q[5] == 'confirmed' and abs(seat[q[1]] - seat[r[1]]) == 1 for q in sides):
            rows[n] = (*r[:5], 'confirmed', 'Similar wording nearby; confirmed by the verses on both sides')
    rows.sort(key=lambda r: (r[0] or r[1], r[1] or r[0]))
    return rows, ubs, set(text)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--uhb', default=TC + 'hbo/bibles/uhb/v3.0.0_unfoldingWord')
    ap.add_argument('--ugnt', default=TC + 'el-x-koine/bibles/ugnt/v0.34_unfoldingWord')
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    jobs = [(a.uhb, BOOKS[:39], 'dictionaries/hebrew/XML/UBSHebrewDic-v0.9.4-en.XML', True),
            (a.ugnt, BOOKS[39:], 'dictionaries/greek/XML/UBSGreekNTDic-v1.1-en.XML', False)]
    with ProcessPoolExecutor(2) as pool:
        done = list(pool.map(build, jobs))
    rows = [r for d in done for r in d[0]]
    for name, (part, ubs, uw) in zip(('OT', 'NT'), done):
        if ubs != {r[0] for r in part if r[0]} or uw != {r[1] for r in part if r[1]}:
            sys.exit(f'{name}: some verses are not accounted for')
        print(f'{name}: {len(ubs)} UBS verses, {sum(v[2] > 0 for v in uw)} uW verses, '
              f'{sum(v[2] == 0 for v in uw)} separate Psalm titles')
        for col, label in ((2, 'type'), (3, 'source'), (5, 'status')):
            print(f'  {label}:', dict(collections.Counter(r[col] for r in part)))
    buffer = io.StringIO()
    out = csv.writer(buffer, delimiter='\t', lineterminator='\n')
    out.writerow(HEADER)
    out.writerows([fmt(r[0]), fmt(r[1]), *r[2:]] for r in rows)
    if a.check:
        with open(OUT, encoding='utf-8', newline='') as h:
            same = h.read() == buffer.getvalue()
        print('TSV is up to date' if same else 'TSV DIFFERS from a fresh build')
        sys.exit(0 if same else 1)
    with open(OUT, 'w', encoding='utf-8', newline='') as h:
        h.write(buffer.getvalue())
    print('Wrote', OUT)


if __name__ == '__main__':
    main()
