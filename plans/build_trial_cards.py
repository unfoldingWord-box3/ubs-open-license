#!/usr/bin/env python3
"""TRIAL: research cards with Greek translation advice and fuller parallel passages.

  python3 plans/build_trial_cards.py TIT OBA --out <new folder> --cards <en_resources> --image-cache <folder>

Same output as build_research_cards.py, plus
  words/*.md     one file per Greek meaning that has advice on a card: the full comment and its verses
Links to books that are not in the trial go to en_resources on Door43, if --cards has that file.
The Bible words come from UHB and UGNT in translationCore's resources folder.
"""
import argparse, collections, glob, json, os, re, unicodedata
import xml.etree.ElementTree as ET

from build_research_cards import (FOOTER, LICENSED, NAMES, NUM, Refs, Writer, build, esc, fetch_images, markdown,
                                  number_safe, verse_label)
from build_research_data import BOOKS, compact, path

DOOR43 = 'https://git.door43.org/unfoldingWord/en_resources/src/branch/master/'
TEXTS = os.path.expanduser('~/translationCore/resources/')
MAX_VERSES = 100    # a meaning used in more verses than this is too common to repeat on every card
EXCERPT = 350       # characters of advice on a card
SHOW = 5            # sets with more passages than this are listed without their text
ADVICE = re.compile(r'\blanguages?\b|\btranslat|\brender|\bequivalent|\bexpressed\b|\bidiom', re.I)
TRANSLIT = dict(zip('αβγδεζηθικλμνξοπρσςτυφχψω', 'a b g d e z e th i k l m n x o p r s s t y ph ch ps o'.split()))


def bare(text):
    return re.sub(r'[^\u05d0-\u05ea\u03b1-\u03c9]', '', unicodedata.normalize('NFD', text.lower()).replace('ς', 'σ'))


def clean(comment, refs):
    """Comment markup as Markdown: {S:code} is a reference, {L:word<..>} a word, [b] a meaning letter."""
    text = re.sub(r'\{L:([^<}]+)(?:<[^}]*>)?\}', r'\1', comment)
    text = re.sub(r'(?<=[\u0370-\u03ff\u1f00-\u1fff])\[[a-z]{1,2}\]', '', text)
    text = re.sub(r'([\u0370-\u03ff\u1f00-\u1fff]+) \(\1\)', r'\1', text)      # a word followed by itself

    def reference(m):
        v = refs.code(m[1])
        return f'⟦{v[0][0]} {v[0][1]} {v[0][2] or "front"}|{verse_label(v[0])}⟧' if v else 'another passage'
    out = []
    for paragraph in text.split('|'):
        # a paragraph that only points to another dictionary entry is no help here
        if paragraph.strip() and not re.fullmatch(r'\s*(For|See)\b[^.]*(\bsee\b[^.]*)?\.?\s*', paragraph):
            out.append(' '.join(re.sub(r'\{S:(\d{14})\}', reference, esc(paragraph)).split()))
    return out


def load_advice(refs):
    """[meaning with a comment that gives translation advice]"""
    seen, out = collections.Counter(), []
    with open(path('dictionaries', 'greek', 'JSON', 'UBSGreekNTDic-v1.1-en.JSON'), encoding='utf-8-sig') as f:
        entries = json.load(f)
    for e in entries:
        for m in (m for b in e['BaseForms'] for m in b['LEXMeanings']):
            verses = list(dict.fromkeys(v for r in m.get('LEXReferences') or [] for v in refs.code(r)))
            for s in m['LEXSenses']:
                if s.get('Comments') and verses:
                    name = ''.join(TRANSLIT.get(c, '') for c in bare(e['Lemma']))
                    seen[name] += 1
                    named = {v for c in re.findall(r'\{S:(\d{14})\}', s['Comments']) for v in refs.code(c)}
                    out.append({'file': f'words/{name}-{seen[name]}.md', 'lemma': e['Lemma'], 'raw': s['Comments'],
                                'glosses': s.get('Glosses') or [], 'definition': ' '.join(clean(s.get('DefinitionShort') or '', refs)),
                                'comment': clean(s['Comments'], refs), 'verses': verses, 'named': named,
                                'advice': any(ADVICE.search(p) for p in clean(s['Comments'], refs))})
    return out


class Text:
    """Words of UHB and UGNT, found by UBS or MACULA word number."""
    def __init__(self):
        newest = lambda p: max(glob.glob(TEXTS + p), key=lambda d: [int(n) for n in re.findall(r'\d+', os.path.basename(d))])
        self.dirs = {False: newest('hbo/bibles/uhb/v*'), True: newest('el-x-koine/bibles/ugnt/v*')}
        self.cache, self.lemma, self.index = {}, collections.defaultdict(set), {}
        with open(path('dictionaries', 'greek', 'JSON', 'UBSGreekNTDic-v1.1-en.JSON'), encoding='utf-8-sig') as f:
            for e in json.load(f):
                for m in (m for b in e['BaseForms'] for m in b['LEXMeanings']):
                    for r in m.get('LEXReferences') or []:
                        self.lemma[r[:14]].add(bare(e['Lemma']))

    def verse(self, v):
        """[(text, lemma)]; the lemma is None for punctuation, and empty for words such as לָךְ"""
        file = os.path.join(self.dirs[NUM[v[0]] > 39], v[0].lower(), f'{v[1]}.json')
        if file not in self.cache:
            with open(file, encoding='utf-8') as f:
                self.cache[file] = json.load(f)
        out = []

        def walk(o):
            if isinstance(o, list):
                for x in o:
                    walk(x)
            elif isinstance(o, dict):
                if o.get('type') == 'word':
                    out.append((o['text'], o.get('lemma') or ''))
                elif o.get('type') == 'text' and 'tag' not in o:
                    out.append((o['text'], None))
                for x in o.values():
                    if isinstance(x, (list, dict)):
                        walk(x)
        walk(self.cache[file].get(str(v[2] or 'front'), {}))
        return out

    def known(self, code):
        """(word number, dictionary forms) of a marked word."""
        if code[0] != 'o':
            return int(code[-3:]) // 2, self.lemma.get(code, set())
        b = BOOKS[int(code[1:3]) - 1]
        if b not in self.index:
            self.index[b] = collections.defaultdict(set)
            with open(path('index', 'WLC', 'JSON', f'MARBLELinks-{b}.json'), encoding='utf-8-sig') as f:
                for x in json.load(f):
                    self.index[b][x['ID'][:12]] |= {bare(l.split(':')[1]) for l in x['LexicalLinks']}
        return int(code[9:12]), self.index[b].get(code[:12], set())

    def marked(self, verses, full, refs):
        """The verses with matching words in bold, or None if the word numbers do not fit our text."""
        codes, good, tested, out = collections.defaultdict(list), 0, 0, []
        for code in full:
            found = refs.code('0' + code[1:9] + '00000' if code[0] == 'o' else code)
            if len(found) != 1 or found[0] not in verses:
                return None
            codes[found[0]].append(code)
        for v in verses:
            verse, spots = self.verse(v), set()
            where = [i for i, (_, lemma) in enumerate(verse) if lemma is not None]
            for code in codes[v]:
                n, forms = self.known(code)
                if not 1 <= n <= len(where):
                    return None
                spots.add(where[n - 1])
                if forms:
                    tested += 1
                    fits = lambda i: 0 <= i < len(where) and bare(verse[where[i]][1]) in forms
                    good += fits(n - 1)
                    if not fits(n - 1) and any(fits(n - 1 + d) for d in (-2, -1, 1, 2)):
                        return None                         # the numbering looks shifted here
            text = ''.join(f'<b>{esc(t)}</b>' if i in spots else esc(t) for i, (t, _) in enumerate(verse))
            out.append(re.sub(r'</b>( |־)<b>', r'\1', ' '.join(text.split())))
        if not tested or good / tested < .7:
            return None
        nt = NUM[verses[0][0]] > 39
        return f'<span lang="{"el-x-koine" if nt else "he"}" dir="{"ltr" if nt else "rtl"}">{" ".join(out)}</span>'


class TrialWriter(Writer):
    def __init__(self, out, data, articles, images, refs, cards):
        super().__init__(out, data, articles, images)
        self.cards, self.text, self.advice, self.sets = cards, Text(), collections.defaultdict(list), {}
        self.words, self.stats, self.refs = {}, collections.Counter(), refs
        for a in load_advice(refs):
            for v in a['verses']:
                if v[0] in data and a['advice'] and (len(a['verses']) <= MAX_VERSES or v in a['named']):
                    self.advice[v].append(a)
        for p in ET.parse(path('parallel passages', 'ParallelPassages-MACULA.xml')).getroot():
            self.sets[p.get('Id')] = [(refs.hebrew(x.get('Ref')), x.get('Text'), (x.findtext('Full') or '').split()) for x in p]

    def current(self, d, cv):
        c, v = cv.split(':')
        return next(b for b in self.data if self.data[b] is d), int(c), 0 if v == 'front' else int(v)

    def has_card(self, d, cv):
        return super().has_card(d, cv) or bool(self.advice.get(self.current(d, cv)))

    def go(self, v, label, up):
        file = f'{v[0].lower()}/{v[1]}/{v[2] or "front"}.md'
        if v[0] in self.data:
            return f'[{label}]({up}{file})' if self.has_card(self.data[v[0]], f'{v[1]}:{v[2] or "front"}') else label
        return f'[{label}]({DOOR43}{file})' if os.path.exists(os.path.join(self.cards, file)) else label

    def links(self, text, up):
        def swap(m):
            b, *cv = m[1].split(' ')
            if len(cv) != 2:
                return m[0]
            return self.go((b, int(cv[0]), 0 if cv[1] == 'front' else int(cv[1])), m[2], up)
        return super().links(re.sub(r'⟦([^|⟧]+)\|([^⟧]*)⟧', swap, text), up)

    def passages(self, verses, up):
        label = re.sub(r'^\w{3}', lambda m: NAMES[m[0]], compact(verses)).replace(':front', ' title')
        return self.go(verses[0], label, up)

    def parallels(self, d, x, v):
        return self.translation(v) + self.parallel_sets(x, v)

    def translation(self, v):
        # most specific first: advice that names this verse, then the rarest meaning
        rows, seen = [], {}
        for a in sorted(self.advice.get(v, []), key=lambda a: (v not in a['named'], len(a['verses']))):
            if a['raw'] in seen:
                seen[a['raw']]['also'].append(a['lemma'])
                continue
            seen[a['raw']] = row = {'a': a, 'also': []}
            rows.append(row)
        if not rows:
            return []
        out = []
        for row in rows:
            a = row['a']
            text = ' '.join(a['comment'])
            shown = lambda t: len(re.sub(r'⟦[^|]*\||⟧', '', t))
            short = shown(text) <= EXCERPT
            if not short:
                cut = ''
                for sentence in re.split(r'(?<=[.!?’”)]) (?=[A-Z‘“(⟦])', text):
                    if cut and shown(cut + sentence) > EXCERPT:
                        break
                    cut = f'{cut} {sentence}'.strip()
                text = cut
            words = ', '.join(dict.fromkeys([a['lemma'], *row['also']]))
            gloss = ', '.join(a['glosses'][:3])
            out.append(f'- [{esc(words)}](../../{a["file"]})' + (f' “{esc(gloss)}”' if gloss else '') + f': {self.links(text, "../../")}'
                       + ('' if short else f' [Read more](../../{a["file"]})'))
            self.words[a['file']] = a
            self.stats['advice rows'] += 1
        return ['## Translation advice', '\n'.join(out)]

    def parallel_sets(self, x, v):
        out = []
        for i in x.get('parallels', []):
            rows = [r for r in self.sets[i] if r[0]]
            others = [r for r in rows if v not in r[0]]
            kinds = {t for _, t, _ in rows}
            nt, plain = NUM[v[0]] > 39, len(rows) <= SHOW
            lines = []
            for verses, kind, full in sorted(rows, key=lambda r: v not in r[0]) if plain else []:
                text = self.text.marked(verses, full, self.refs) if kind != 'LXX' and full else None
                self.stats['passages shown' if text else 'Septuagint' if kind == 'LXX' else 'passages not shown'] += 1
                if text:
                    lines.append(f'- {"This passage" if v in verses else self.passages(verses, "../../")}: {text}')
                elif v not in verses:
                    lines.append(f'- {self.passages(verses, "../../")}')
            names = lambda l: ', '.join(NAMES[r[0][0][0]] + ' ' + compact(r[0]).split(' ', 1)[1].replace(':front', ' title') for r in l)
            if 'LXX' in kinds:
                quoted = [r for r in others if (NUM[r[0][0][0]] > 39) != nt] or others
                out.append(f'### {"Old Testament wording used here" if nt else "Used in the New Testament"}: {names(quoted)}')
            else:
                out.append('### Shares wording with ' + (names(others) if plain else f'{len(others)} other passages'))
            out.append('\n'.join(lines) if plain else ', '.join(self.passages(r[0], '../../') for r in others) + '.')
            if 'LXX' in kinds:
                out.append('The match was made with the Septuagint, the ancient Greek translation of the Old Testament, '
                           'so it may be less close in Hebrew.')
        if not out:
            return []
        note = ['Matching words are in bold.'] if any('<b>' in b for b in out) else []
        return ['## Parallel passages'] + note + out

    def word_files(self):
        for file, a in self.words.items():
            by = collections.defaultdict(list)
            for v in sorted(a['verses'], key=lambda v: (NUM[v[0]], *v[1:])):
                by[v[0]].append(v)
            out = [f'# {a["lemma"]}', f'**{esc(", ".join(a["glosses"]))}**' if a['glosses'] else '',
                   self.links(a['definition'], '../'), '## Translation advice'] + [number_safe(self.links(p, '../')) for p in a['comment']]
            out += [f'## Verses with this meaning ({len(a["verses"])})', '\n'.join(
                f'- {NAMES[b]}: ' + ', '.join(self.go(v, f'{v[1]}:{v[2]}', '../') for v in l) for b, l in by.items())]
            self.save(file, out + ['---', 'From the *UBS Greek New Testament Dictionary*. ' + FOOTER], 'word files')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('books', nargs='+', type=str.upper)
    ap.add_argument('--out', required=True)
    ap.add_argument('--cards', required=True)
    ap.add_argument('--image-cache', required=True)
    args = ap.parse_args()
    data, articles = build(args.books, markdown)
    images = {i: x for d in data.values() for i, x in d['images'].items() if LICENSED.search(x['credit'])}
    failed = fetch_images(images, args.image_cache, args.out)
    images = {i: x for i, x in images.items() if i not in failed}
    refs = Refs()
    w = TrialWriter(args.out, data, articles, images, refs, args.cards)
    for b, d in data.items():
        for (book, c), verses in sorted(refs.verses.items()):
            if book == b:
                for v in sorted(verses):
                    w.card(d, v)
                w.chapter(d, b, c, sorted(verses))
        for r in d['routes'].values():
            w.route(r)
    for a in articles.values():
        w.article(a)
    w.word_files()
    print(', '.join(f'{n} {k}' for k, n in (w.count + w.stats).items()), f'; {len(failed)} images failed')


if __name__ == '__main__':
    main()
