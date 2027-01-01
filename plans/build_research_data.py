#!/usr/bin/env python3
"""Build sample research card data for gateway-edit from the UBS files, as JSON.

Python 3 only, no packages. A Phase 2 prototype, not a release: see PHASE-2-FINDINGS.md.

  python3 plans/build_research_data.py RUT TIT              write plans/phase-2-sample/
  python3 plans/build_research_data.py RUT --out /some/dir  write elsewhere

Output
  books/<book>.json     what each verse and chapter has, plus that book's textual notes, images,
                        parallel passages and routes
  articles/<id>.json    one handbook article per file, shared by all books

References are in unfoldingWord numbering, converted with versification-map.tsv. Verse 'front' is a
Psalm title. English only.
"""
import argparse, collections, csv, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from build_versification_map import BOOKS, NUM  # noqa: E402

CODE = re.compile(r'(?<![\dA-Z])[HGLAV]?(\d{14})(?!\d)')
IMAGE_HOST = 'https://d18g7qbkwqqlmo.cloudfront.net/0x0/'
HANDBOOKS = {'FAUNA': 'Fauna', 'FLORA': 'Flora', 'REALIA': 'Realia'}
LICENSE = {'license': 'CC BY-SA 4.0', 'source': 'United Bible Societies, https://github.com/ubsicap/ubs-open-license'}


def path(*parts):
    return os.path.join(REPO, *parts)


class Refs:
    """Converts UBS references to unfoldingWord ones."""
    def __init__(self):
        self.to_uw, self.verses = collections.defaultdict(list), collections.defaultdict(list)
        with open(os.path.join(HERE, 'versification-map.tsv'), encoding='utf-8') as f:
            for r in csv.DictReader(f, delimiter='\t'):
                if r['uw_ref']:
                    book, cv = r['uw_ref'].split(' ')
                    c, v = cv.split(':')
                    uw = (book, int(c), int(v))
                    if uw not in self.verses[uw[:2]]:
                        self.verses[uw[:2]].append(uw)
                    if r['ubs_ref']:
                        self.to_uw[r['ubs_ref']].append(uw)

    def code(self, text):
        """A 14-digit UBS code, with or without a letter in front -> uW verses."""
        d = re.sub(r'^[A-Z]', '', (text or '').strip())
        if not re.fullmatch(r'\d{14}', d) or not 1 <= int(d[:3]) <= 66:
            return []
        return self.to_uw.get(f'{BOOKS[int(d[:3]) - 1]} {int(d[3:6])}:{int(d[6:9])}', [])

    def chapters(self, codes):
        """The codes that stand for a whole chapter (verse 000) -> [(book, chapter)]."""
        out = []
        for t in codes:
            d = re.sub(r'^[A-Z]', '', (t or '').strip())
            if re.fullmatch(r'\d{14}', d) and 1 <= int(d[:3]) <= 66 and int(d[3:6]) and not int(d[6:9]):
                out.append((BOOKS[int(d[:3]) - 1], int(d[3:6])))
        return list(dict.fromkeys(out))

    def hebrew(self, text):
        """'GEN 1:1-3' or 'MRK 1:32,34' in UBS numbering -> uW verses."""
        book, rest = text.split(' ')
        c, vs = rest.split(':')
        out = []
        for part in vs.split(','):
            a, _, z = part.partition('-')
            for n in range(int(a), int(z or a) + 1):
                out += self.to_uw.get(f'{book} {c}:{n}', [])
        return out

    def english(self, text):
        """'GEN 26', '2SA 8:2', '2KI 18:13-19:8' -> (uW verses, whole chapter or None)."""
        m = re.fullmatch(r'(\w{3}) (\d+)(?::(\d+)(?:-(?:(\d+):)?(\d+))?)?', text.strip())
        if not m:
            raise SystemExit(f'Unreadable route reference {text!r}')
        book, c = m[1], int(m[2])
        if not m[3]:
            return [], (book, c)
        last_c, last_v = int(m[4] or c), int(m[5] or m[3])
        return [v for ch in range(c, last_c + 1) for v in sorted(self.verses[(book, ch)])
                if (c, int(m[3])) <= v[1:] <= (last_c, last_v) and v[2]], None


def cv(v):
    return f'{v[1]}:{v[2] or "front"}'


def compact(verses):
    """[(RUT,1,1),(RUT,1,2)] -> 'RUT 1:1-2'"""
    out = []
    for v in verses:
        if out and out[-1][0][:2] == v[:2] and out[-1][1][2] + 1 == v[2]:
            out[-1][1] = v
        else:
            out.append([v, v])
    return '; '.join(f'{a[0]} {cv(a)}' + (f'-{z[2]}' if z != a else '') for a, z in out)


def plain(node, refs):
    """Text of an element, with UBS codes written as references."""
    def swap(m):
        d, found = m[1], refs.code(m[1])
        if found:
            return compact(found)
        n = int(d[:3])
        return m[0] if 1 <= n <= 66 else '[deuterocanon reference]'
    text = re.sub(r'<(?:FAUNA|FLORA|REALIA):[\d.]+>', '', ''.join(node.itertext()))
    return ' '.join(CODE.sub(swap, text).split())


def load_articles(refs, render=plain):
    """render turns a heading or paragraph element into text; plain drops italics and article links."""
    for file, name in HANDBOOKS.items():
        for e in ET.parse(path('flora-fauna-realia', 'XML', f'{file}_1.1_en.xml')).getroot():
            words, where = [], collections.defaultdict(list)
            for ls in e.iter('LanguageSet'):
                lemma = ls.findtext('Lemma') or ''
                if lemma:
                    words.append({'lemma': lemma, 'language': ls.get('Language'),
                                  'transliteration': ls.findtext('Transliteration') or ''})
                for r in ls.iter('Reference'):
                    for v in refs.code(r.text):
                        if lemma not in where[v]:
                            where[v].append(lemma)
            sections = []
            for s in e.iter('Section'):
                paragraphs = [t for t in (render(p, refs) for p in s.iter('Paragraph')) if t]
                if paragraphs:
                    sections.append({'type': s.get('Content') or '', 'heading': render(s.find('Heading'), refs).strip(' :') if s.find('Heading') is not None else '',
                                     'paragraphs': paragraphs})
            yield ({'id': f'{name}:{e.get("Key")}', 'title': ' '.join(''.join(e.find('Title').itertext()).split()),
                    'words': words, 'sections': sections, **LICENSE}, where)


def load_textual(refs, language=''):
    """language 'FR' gives the committee's own French, which is in the same file."""
    suggestion, remark, literal = ('SuggestionFR', 'Remark-FR', 'LiteralFR') if language == 'FR' else ('Suggestion', 'Remark', 'Literal')
    for e in ET.parse(path('HOTTP', 'HOTTP.XML')).getroot():
        verses = list(dict.fromkeys(v for r in e.iter('Reference') for v in refs.code(r.text)))
        text = lambda node, tag: ' '.join((node.findtext(tag) or '').split())
        yield ({'id': e.get('Id'), 'suggestion': text(e, suggestion), 'remark': text(e, remark),
                'readings': [{'hebrew': text(a, 'Source'), 'literal': text(a, literal), 'rating': text(a, 'Rating'),
                              'factors': [f.text for f in a.iter('Factor') if f.text],
                              'versions': [{'name': text(x, 'Text'), 'text': text(x, 'Content')} for x in a.iter('Version')]}
                             for a in e.iter('Alternative')]}, verses)


def load_images(refs):
    for e in ET.parse(path('images', 'ubs-release.xml')).getroot():
        d = next((x for x in e.iter('Definition') if x.get('LanguageCode') == 'en'), None)
        text = lambda node, tag: ' '.join((node.findtext(tag) or '').split()) if node is not None else ''
        if not text(d, 'Title') and not text(d, 'Description'):
            continue                                 # labeled for readers of another language
        folder = text(e, 'Path').split('/')[-1]      # the file repeats the host, which does not work as a link
        yield ({'id': e.get('Id'), 'title': text(d, 'Title'), 'description': text(d, 'Description'),
                'credit': text(e, 'Copyright'), 'aiGenerated': text(e, 'Collection') == 'OPEN-AI',
                'url': f'{IMAGE_HOST}{folder}/{text(e, "FileName")}',
                'articles': [x.text for x in e.iter('ThematicLink') if x.text]},
               list(dict.fromkeys(v for r in e.iter('Reference') for v in refs.code(r.text))),
               refs.chapters(r.text for r in e.iter('Reference')))


def load_parallels(refs):
    for p in ET.parse(path('parallel passages', 'ParallelPassages-MACULA.xml')).getroot():
        rows = [(refs.hebrew(v.get('Ref')), v.get('Text')) for v in p]
        yield ({'id': p.get('Id'), 'passages': [compact(vs) for vs, _ in rows if vs],
                'comparedIn': 'Greek' if any(t != 'MACULA' for _, t in rows) else 'Hebrew'},
               list(dict.fromkeys(v for vs, _ in rows for v in vs)))


def load_routes(refs):
    with open(path('ubs-bible-routes', 'route-references.csv'), encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            verses, chapters = [], []
            for t in (r['references'] or r['event_references']).split(';'):
                if t.strip():
                    vs, ch = refs.english(t)
                    verses += vs
                    chapters += [ch] if ch else []
            yield ({'id': r['route'], 'title': r['map'], 'description': r['description'], 'geojson': r['geojson'],
                    'fromEvent': not r['references']},
                   list(dict.fromkeys(verses)), chapters)


def build(books, render=plain):
    """{book: data}, {article id: article}"""
    refs = Refs()
    wanted, articles = set(books), {}
    data = {b: {'format': 1, 'book': b.lower(), 'versification': 'ufw', 'language': 'en', **LICENSE,
                'verses': collections.defaultdict(lambda: collections.defaultdict(list)),
                'chapters': collections.defaultdict(lambda: collections.defaultdict(list)),
                'textual': {}, 'images': {}, 'parallels': {}, 'routes': {}, 'articles': {}} for b in books}

    def add(kind, item, verses):
        for v in verses:
            if v[0] in wanted:
                data[v[0]]['verses'][cv(v)][kind].append(item['id'])
                data[v[0]][kind][item['id']] = item

    for article, where in load_articles(refs, render):
        for v, lemmas in where.items():
            if v[0] in wanted:
                articles[article['id']] = article
                data[v[0]]['articles'][article['id']] = article['title']
                data[v[0]]['verses'][cv(v)]['articles'].append({'id': article['id'], 'words': [x for x in lemmas if x]})
    for kind, load in (('textual', load_textual), ('parallels', load_parallels)):
        for item, verses in load(refs):
            add(kind, item, verses)
    for kind, load in (('images', load_images), ('routes', load_routes)):
        for item, verses, chapters in load(refs):
            add(kind, item, verses)
            for b, c in chapters:                    # whole-chapter references
                if b in wanted:
                    data[b]['chapters'][str(c)][kind].append(item['id'])
                    data[b][kind][item['id']] = item

    order = lambda k: tuple(-1 if x == 'front' else int(x) for x in k.split(':'))
    for d in data.values():
        d['verses'] = {k: d['verses'][k] for k in sorted(d['verses'], key=order)}
    return data, articles


def dump(obj, file):
    os.makedirs(os.path.dirname(file), exist_ok=True)
    with open(file, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
        f.write('\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('books', nargs='+', type=str.upper)
    ap.add_argument('--out', default=os.path.join(HERE, 'phase-2-sample'))
    args = ap.parse_args()
    unknown = [b for b in args.books if b not in NUM]
    if unknown:
        sys.exit(f'Unknown book: {", ".join(unknown)}')
    data, articles = build(args.books)
    for b, d in data.items():
        dump(d, os.path.join(args.out, 'books', f'{b.lower()}.json'))
        print(b, f'{len(d["verses"])} verses with data;', ', '.join(
            f'{len(d[k])} {k}' for k in ('textual', 'images', 'articles', 'parallels', 'routes')))
    for i, a in articles.items():
        dump(a, os.path.join(args.out, 'articles', i.lower().replace(':', '-') + '.json'))
    left = sum(len(re.findall(r'\d{9,}', p)) for a in articles.values() for s in a['sections'] for p in s['paragraphs'])
    print(f'{len(articles)} articles; {left} codes in their text could not be read')


if __name__ == '__main__':
    main()
