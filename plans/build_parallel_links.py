#!/usr/bin/env python3
"""Find the UHB or UGNT word for marked words in parallel passages, where counting words is not reliable.

  python3 plans/build_parallel_links.py --macula <folder with macula-hebrew and macula-greek>           # rebuild
  python3 plans/build_parallel_links.py --macula <folder> --check                                       # writes nothing

Writes plans/parallel-word-links.tsv, which build_research_cards.py uses for passages that Text.marked() cannot place by
counting. A passage is included only if every marked word is found, with the same spelling as in MACULA or an agreeing
dictionary form or Strong's number. Needs UHB and UGNT in translationCore's resources folder.
"""
import argparse, collections, csv, difflib, io, os, re, sys
import xml.etree.ElementTree as ET

from build_research_cards import LINKS, NUM, Refs, Text, bare, path

HEBREW, GREEK = 'macula-hebrew/WLC/tsv/macula-hebrew.tsv', 'macula-greek/SBLGNT/tsv/macula-greek-SBLGNT.tsv'
MAPPING = 'macula-greek/sources/Clear/mappings/mappings-GNT-stripped.tsv'
GAP = -.4


def table(file, **kw):
    csv.field_size_limit(10 ** 8)
    with open(file, encoding='utf-8-sig') as f:
        yield from csv.DictReader(f, delimiter='\t', **kw)


def likeness(a, b):
    if a == b:
        return 3
    x, y = (re.sub('[וי]', '', t) for t in (a, b))      # Hebrew words are often spelled with or without these letters
    if x and x == y:
        return 2.5
    r = difflib.SequenceMatcher(None, a, b).ratio()
    return 2 * r if r >= .6 else -9


def align(a, b):
    """[(index in a, index in b)] for the best match that keeps the order."""
    if a == b:
        return [(i, i) for i in range(len(a))]
    s = [[GAP * (i + j) for j in range(len(b) + 1)] for i in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            s[i][j] = max(s[i - 1][j - 1] + likeness(a[i - 1], b[j - 1]), s[i - 1][j] + GAP, s[i][j - 1] + GAP)
    out, i, j = [], len(a), len(b)
    while i and j:
        if abs(s[i][j] - s[i - 1][j - 1] - likeness(a[i - 1], b[j - 1])) < 1e-9:
            i, j = i - 1, j - 1
            out.append((i, j))
        elif abs(s[i][j] - s[i - 1][j] - GAP) < 1e-9:
            i -= 1
        else:
            j -= 1
    return out[::-1]


class Macula:
    def __init__(self, folder, refs, text):
        self.refs, self.text, self.done = refs, text, {}
        self.verses = {False: collections.defaultdict(dict), True: collections.defaultdict(dict)}
        for nt, file in ((False, HEBREW), (True, GREEK)):
            for r in table(os.path.join(folder, file), quoting=csv.QUOTE_NONE):
                verse, n = r['ref'].split('!')
                self.verses[nt][verse].setdefault(int(n), []).append(r)
        self.greek = {}                                 # UBS word -> SBLGNT word
        for r in table(os.path.join(folder, MAPPING)):
            for code in re.findall(r'\d{14}', r['MARBLE_ID'] or ''):
                self.greek.setdefault(code, (r['SBLGNT_ID'] or '').strip())

    def place(self, code):
        """(verse, word number in our text) of a marked word, or None"""
        hebrew = code[0] == 'o'
        i = code[1:] if hebrew else self.greek.get(code, '').lstrip('n')
        if not re.fullmatch(r'\d{11,12}', i):
            return None
        name = self.text.books[int(i[:2]) - 1]
        verse = f'{name} {int(i[2:5])}:{int(i[5:8])}'
        if verse not in self.done:
            self.done[verse] = self.link(name, verse, hebrew)
        return self.done[verse].get(i)

    def link(self, name, verse, hebrew):
        c, v = map(int, verse.split(' ')[1].split(':'))
        ours = [(w, n, t, lemma, strong) for w in (self.refs.code(f'{NUM[name]:03}{c:03}{v:03}00000') if hebrew else [(name, c, v)])
                for n, (t, lemma, strong) in enumerate(self.text.words(w), 1)]
        words = self.verses[not hebrew].get(verse, {})
        theirs = [words[n] for n in sorted(words) if bare(''.join(r['text'] for r in words[n]))]
        spelled = [bare(''.join(r['text'] for r in w)) for w in theirs]
        out = {}
        for i, j in align(spelled, [bare(o[2]) for o in ours]):
            w, n, t, lemma, strong = ours[j]
            if hebrew:
                numbers = {re.sub(r'\D', '', r['strongnumberx']).lstrip('0') for r in theirs[i]}
                mine = {str(int(x)) for x in re.findall(r'H(\d+)', strong)}
            else:
                numbers, mine = {r['strong'] for r in theirs[i]}, {str(int(x)) for x in re.findall(r'G(\d{4})', strong)}
            if spelled[i] == bare(t) or numbers & mine or any(bare(lemma) and bare(r['lemma']) == bare(lemma) for r in theirs[i]):
                out.update({r['xml:id'].lstrip('on'): (w, n) for r in theirs[i]})
        return out


class Words(Text):
    def __init__(self):
        super().__init__()
        self.books = list(NUM)

    def words(self, v):
        """[(text, lemma, Strong's number)], counted as Text.verse() counts words"""
        self.verse(v)
        out = []

        def words(o):
            if isinstance(o, list):
                for x in o:
                    words(x)
            elif isinstance(o, dict):
                if o.get('type') == 'word':
                    out.append((o['text'], o.get('lemma') or '', o.get('strong') or ''))
                for x in o.values():
                    words(x)
        chapter = next(c for f, c in self.cache.items() if f.endswith(os.path.join(v[0].lower(), f'{v[1]}.json')))
        words(chapter.get(str(v[2] or 'front'), {}))
        return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--macula', required=True)
    ap.add_argument('--check', action='store_true')
    args = ap.parse_args()
    refs, text = Refs(), Words()
    text.links = {}                                     # judge every passage by counting alone
    macula, found, count = Macula(args.macula, refs, text), {}, collections.Counter()
    for p in ET.parse(path('parallel passages', 'ParallelPassages-MACULA.xml')).getroot():
        for x in p:
            full, verses = (x.findtext('Full') or '').split(), refs.hebrew(x.get('Ref'))
            if x.get('Text') == 'LXX' or not full or not verses:
                continue
            if text.marked(verses, full, refs) is not None:
                count['placed by counting'] += 1
                continue
            spots = {c: macula.place(c) for c in full}
            if all(s and s[0] in verses for s in spots.values()):
                count['placed with MACULA'] += 1
                found.update(spots)
            else:
                count['still not placed'] += 1
    out = io.StringIO()
    out.write('# Generated by build_parallel_links.py. Uses the MACULA Hebrew and Greek Linguistic Datasets, available at\n'
              '# https://github.com/Clear-Bible/macula-hebrew/ and https://github.com/Clear-Bible/macula-greek/,\n'
              '# (c) 2022-2024 Biblica, Inc, CC BY 4.0. Verse and word number are those of UHB or UGNT.\n')
    out.write('code\tverse\tword\n')
    for code, (v, n) in sorted(found.items()):
        out.write(f'{code}\t{v[0]} {v[1]}:{v[2] or "front"}\t{n}\n')
    print(', '.join(f'{n} {k}' for k, n in count.items()) + f', {len(found)} words')
    if args.check:
        with open(LINKS, encoding='utf-8') as f:
            sys.exit(None if f.read() == out.getvalue() else 'parallel-word-links.tsv is out of date')
    with open(LINKS, 'w', encoding='utf-8') as f:
        f.write(out.getvalue())


if __name__ == '__main__':
    main()
