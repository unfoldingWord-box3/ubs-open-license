#!/usr/bin/env python3
"""Write one Markdown research card per verse, with shared articles, routes and images.

  python3 plans/build_research_cards.py RUT --out /path/to/en_resources --image-cache /some/dir

Output, inside --out (existing files with these names are replaced, nothing is deleted)
  rut/1/22.md          one card for each verse with data, in unfoldingWord numbering
  rut/1/chapter.md     what the chapter's verses have, each item listed once
  articles/*.md        handbook articles        shared by all cards
  routes/*.md .geojson Bible routes             shared by all cards
  images/*.jpg         at most 640 pixels       shared by all cards

Images missing from --image-cache are downloaded from UBS. Those whose credit names no license are left
out and listed, as are any that cannot be downloaded. Verses and chapters with nothing to show get no file. Needs macOS (sips) to make the images smaller; otherwise Python 3 only.
"""
import argparse, collections, os, re, shutil, subprocess, sys, unicodedata, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

from build_research_data import BOOKS, CODE, NUM, REPO, Refs, build, plain

NAMES = dict(zip(BOOKS, '''Genesis|Exodus|Leviticus|Numbers|Deuteronomy|Joshua|Judges|Ruth|1 Samuel|2 Samuel|1 Kings|2 Kings
|1 Chronicles|2 Chronicles|Ezra|Nehemiah|Esther|Job|Psalm|Proverbs|Ecclesiastes|Song of Songs|Isaiah|Jeremiah|Lamentations
|Ezekiel|Daniel|Hosea|Joel|Amos|Obadiah|Jonah|Micah|Nahum|Habakkuk|Zephaniah|Haggai|Zechariah|Malachi|Matthew|Mark|Luke|John
|Acts|Romans|1 Corinthians|2 Corinthians|Galatians|Ephesians|Philippians|Colossians|1 Thessalonians|2 Thessalonians|1 Timothy
|2 Timothy|Titus|Philemon|Hebrews|James|1 Peter|2 Peter|1 John|2 John|3 John|Jude|Revelation'''.replace('\n', '').split('|')))
# UBS book numbers after 66 follow the USFM order
DEUTERO = dict(enumerate('''Tobit|Judith|Greek Esther|Wisdom|Sirach|Baruch|Letter of Jeremiah|Song of the Three|Susanna
|Bel and the Dragon|1 Maccabees|2 Maccabees|3 Maccabees|4 Maccabees|1 Esdras|2 Esdras'''.replace('\n', '').split('|'), 67))
RATING = {'A': 'very high probability', 'B': 'probable, with some doubt', 'C': 'possible, with considerable doubt',
          'D': 'highly uncertain'}
VERSIONS = {'RSV': 'Revised Standard Version', 'NEB': 'New English Bible', 'BJ': 'Bible de Jérusalem (French)',
            'LUT': 'Luther Bible (German)', 'TOB': 'Traduction œcuménique de la Bible (French)'}
LICENSED = re.compile(r'\bCC0|\bCC[ -]BY|\bCCA[ -]SA|\bCC Attribution|\bBY-SA\b|public domain|United Bible Societies|\bUBS\b|Open ?AI', re.I)
FOOTER = ('Research data © [United Bible Societies](https://github.com/ubsicap/ubs-open-license), '
          '[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), adapted by unfoldingWord®: '
          'reformatted, with verse numbers converted.')


def image_file(i):
    """A plain file name: a few UBS image IDs contain a space or an accent."""
    return re.sub(r'\s+', '', unicodedata.normalize('NFKD', i).encode('ascii', 'ignore').decode()) + '.jpg'


def download(url):
    """Some originals are too large for the server, and some are named .JPG where the UBS file says .jpg."""
    tries = [url, url.replace('/0x0/', '/1000x1000/'), re.sub(r'\.jpg$', '.JPG', url)]
    for n, u in enumerate(tries):
        try:
            with urllib.request.urlopen(urllib.parse.quote(u, safe=':/'), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError:
            if n == len(tries) - 1:
                raise


def esc(text):
    return re.sub(r'([\\*_\[\]<`])', r'\\\1', text)


def number_safe(text):
    """Keep '1. Use ...' from starting a list."""
    return re.sub(r'^(\d+)\.', r'\1\\.', text)


def verse_label(v):
    return f'{NAMES[v[0]]} {v[1]}:{v[2]}' if v[2] else f'{NAMES[v[0]]} {v[1]} title'


def reference(code, refs):
    """One UBS code as text; a verse in marks that links() turns into a link where a card exists."""
    found = refs.code(code)
    if found:
        return ' / '.join(f'⟦{v[0]} {v[1]} {v[2] or "front"}|{verse_label(v)}⟧' for v in found)
    b, c, v = int(code[:3]), int(code[3:6]), int(code[6:9])
    name = NAMES[BOOKS[b - 1]] if 1 <= b <= 66 else DEUTERO.get(b)
    if not name:
        return 'a passage outside the 66 books'      # 11200307900004 only: UBS book 112 is not documented
    return f'{name} {c}' + (f':{v}' if v else '')


def markdown(node, refs):
    """A heading or paragraph element as Markdown."""
    def text(t):
        return re.sub(r'<(FAUNA|FLORA|REALIA):([\d.]+?)\.?>', '', t or '')

    def walk(n):
        if n.tag == 's':
            codes = CODE.findall(''.join(n.itertext()))
            if codes:
                return '; '.join(dict.fromkeys(reference(c, refs) for c in codes))
        inner = esc(text(n.text)) + ''.join(walk(k) + esc(text(k.tail)) for k in n)
        if n.tag == 'l':
            m = re.search(r'(FAUNA|FLORA|REALIA):([\d.]+\d)', (n.get('target') or '') + ''.join(n.itertext()))
            return f'⟦{m[1].title()}:{m[2]}|{inner.strip()}⟧' if m else inner
        mark = {'i': '*', 'b': '**'}.get(n.tag)
        if mark and inner.strip():
            a, z = re.match(r'\s*', inner)[0], re.search(r'\s*$', inner)[0]
            return f'{a}{mark}{inner.strip()}{mark}{z}'
        return f'<sup>{inner}</sup>' if n.tag == 'sup' else inner
    out = CODE.sub(lambda m: reference(m[1], refs), ' '.join(walk(node).split()))
    return '' if re.fullmatch('[—\\s]*', out) else out


class Writer:
    def __init__(self, out, data, articles, images):
        self.out, self.data, self.articles, self.images, self.count = out, data, articles, images, collections.Counter()

    def links(self, text, up):
        """⟦target|label⟧ -> a link if this run writes the target, else just the label."""
        def swap(m):
            target, label = m[1], m[2]
            if target in self.articles:
                return f'[{label}]({up}{self.article_file(target)})'
            b, *cv = target.split(' ')
            shown = b in self.data and self.has_card(self.data[b], ':'.join(cv))
            return f'[{label}]({up}{b.lower()}/{cv[0]}/{cv[1]}.md)' if shown else label
        return re.sub(r'⟦([^|⟧]+)\|([^⟧]*)⟧', swap, text)

    def has_card(self, d, cv):
        x = d['verses'].get(cv, {})
        return any(x.get(k) for k in ('textual', 'articles', 'parallels', 'routes')) or any(
            i in self.images for i in x.get('images', []))

    @staticmethod
    def article_file(i):
        return f'articles/{i.lower().replace(":", "-")}.md'

    @staticmethod
    def route_file(i):
        return 'routes/' + re.sub(r'[^a-z0-9]+', '-', i.lower()).strip('-')

    def save(self, file, blocks, kind):
        p = os.path.join(self.out, file)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w', encoding='utf-8') as f:
            f.write('\n\n'.join(b for b in blocks if b) + '\n')
        self.count[kind] += 1

    def image(self, x, up):
        caption = esc(x['description'] or x['title'])
        file = f'{up}images/{image_file(x["id"])}'
        credit = 'Image generated by AI. ' if x['aiGenerated'] else ''
        return f'[![{caption}]({file})]({file})\n\n{caption}. *{credit}Credit: {esc(x["credit"])}*'

    @staticmethod
    def heading(note):
        return 'Textual question' if re.match('See Remark', note['suggestion']) else f'Suggested: “{esc(note["suggestion"])}”'

    def textual(self, note):
        out = [f'### {self.heading(note)}', number_safe(esc(re.sub(r'</?span[^>]*>', '', note['remark'])))]
        rows = []
        for r in note['readings']:
            row = f'- <span lang="he" dir="rtl">{esc(r["hebrew"])}</span>: “{esc(r["literal"])}”'
            if r['rating']:
                grade = RATING.get(r['rating'])
                row += f' **Preferred, rated {r["rating"]}' + (f' ({grade})' if grade else '') + '.**'
            names = list(dict.fromkeys(VERSIONS.get(v['name'], v['name']) for v in r['versions'] if v['name']))
            rows.append(row + (f' Followed by: {", ".join(names)}.' if names else ''))
        return out + ['\n'.join(rows)]

    def card(self, d, v):
        cv = f'{v[1]}:{v[2] or "front"}'
        if not self.has_card(d, cv):
            self.count['verses without data'] += 1
            return
        x, up = d['verses'].get(cv, {}), '../../'
        images = [d['images'][i] for i in x.get('images', []) if i in self.images]
        out = [f'# {verse_label(v)}']
        if x.get('textual'):
            out += ['## Textual notes'] + [b for i in x['textual'] for b in self.textual(d['textual'][i])]
        else:
            out += ['## Textual notes', 'There are no textual notes for this verse.'
                    + (' They cover only the Old Testament.' if NUM[v[0]] > 39 else '')]
        if x.get('articles'):
            out += ['## Background articles', '\n'.join(
                f'- [{esc(d["articles"][a["id"]])}]({up}{self.article_file(a["id"])})'
                + (f' <span dir="auto">{esc(", ".join(a["words"]))}</span>' if a['words'] else '') for a in x['articles'])]
        else:
            out += ['## Background articles', 'There are no background articles for this verse.']
        out += self.parallels(d, x, v)
        if x.get('routes'):
            out += ['## Bible routes', '\n'.join(self.route_link(d['routes'][i], up) for i in x['routes'])]
        if images:
            out += ['## Images'] + [self.image(i, up) for i in images]
        self.save(f'{v[0].lower()}/{v[1]}/{v[2] or "front"}.md', out + ['---', FOOTER], 'verse cards')

    def parallels(self, d, x, v):
        if not x.get('parallels'):
            return []
        return ['## Parallel passages', '\n'.join('- ' + '; '.join(
            re.sub(r'[1-3A-Z]{3}(?= )', lambda m: NAMES[m[0]], p).replace(':front', ' title') for p in d['parallels'][i]['passages'])
            for i in x['parallels'])]

    def route_link(self, r, up):
        return f'- [{esc(self.route_title(r))}]({up}{self.route_file(r["id"])}.md)'

    @staticmethod
    def route_title(r):
        # the map title of route 170 is only its number
        return next(t for t in (re.sub(r'^\d+\w?\. ?', '', x) for x in (r['title'], r['id'])) if t)

    def chapter(self, d, book, c, verses):
        where = collections.defaultdict(lambda: collections.defaultdict(list))
        for v in verses:
            for kind, items in d['verses'].get(f'{c}:{v[2] or "front"}', {}).items():
                for i in items:
                    where[kind][i['id'] if kind == 'articles' else i].append(v[2] or 'front')
        for kind, items in d['chapters'].get(str(c), {}).items():
            for i in items:
                where[kind][i].insert(0, 'whole chapter')
        go = lambda l: ', '.join(x if x == 'whole chapter' else f'[{c} title](front.md)' if x == 'front' else f'[{c}:{x}]({x}.md)' for x in l)
        up, out = '../../', [f'# {NAMES[book]} {c}']
        if where['textual']:
            out += ['## Textual notes', '\n'.join(f'- {go(l)}: {self.heading(d["textual"][i])}' for i, l in where['textual'].items())]
        if where['articles']:
            out += ['## Background articles', '\n'.join(
                f'- [{esc(d["articles"][i])}]({up}{self.article_file(i)}): {go(l)}' for i, l in where['articles'].items())]
        if where['parallels']:
            out += ['## Parallel passages', '\n'.join(f'- {go(l)}' for l in where['parallels'].values())]
        if where['routes']:
            out += ['## Bible routes', '\n'.join(f'{self.route_link(d["routes"][i], up)}: {go(l)}' for i, l in where['routes'].items())]
        images = [(i, l) for i, l in where['images'].items() if i in self.images]
        if images:
            out += ['## Images'] + [f'{self.image(d["images"][i], up)}\n\nVerses: {go(l)}' for i, l in images]
        if len(out) > 1:
            self.save(f'{book.lower()}/{c}/chapter.md', out + ['---', FOOTER], 'chapter files')

    def article(self, a):
        words = '\n'.join(f'- {w["language"]}: <span dir="auto">{esc(w["lemma"])}</span>'
                          + (f' ({esc(w["transliteration"])})' if w['transliteration'] else '') for w in a['words'])
        out = [f'# {esc(a["title"])}', words]
        for s in a['sections']:
            h = s['heading']
            if h and not re.fullmatch('References', h):
                # some headings are really opening sentences
                out.append(f'## {h}' if len(h) <= 60 and not re.search(r'[⟦*]|[.)]$', h) else number_safe(h) + ('' if h[-1] in '.!?”)' else ':'))
            out += [number_safe(p) for p in s['paragraphs']]
        pictures = [x for x in self.images.values() if a['id'] in x['articles']]
        if pictures:
            out += ['## Images'] + [self.image(x, '../') for x in pictures]
        name, _, number = a['id'].partition(':')
        source = f'From *{name}* {number}, a United Bible Societies handbook.'
        self.save(self.article_file(a['id']), [self.links(b, '../') for b in out] + ['---', f'{source} {FOOTER}'], 'articles')

    def route(self, r):
        base = self.route_file(r['id'])
        refs = lambda m: f'⟦{m[1]} {m[2]} {m[3]}|{NAMES[m[1]]} {m[2]}:{m[3]}⟧' if m[1] in NAMES else m[0]
        # descriptions use English numbering, as unfoldingWord does
        text = re.sub(r'\b([1-3A-Z]{3}) (\d+):(\d+)', refs, esc(r['description']))
        self.save(base + '.md', [f'# {esc(self.route_title(r))}', self.links(text, '../'),
                                 f'[Route line for map tools (GeoJSON)]({os.path.basename(base)}.geojson)', '---', FOOTER], 'routes')
        shutil.copyfile(os.path.join(REPO, 'ubs-bible-routes', r['geojson']), os.path.join(self.out, base + '.geojson'))


def fetch_images(wanted, cache, out):
    """Download and shrink the images -> {image id: error} for those that failed."""
    os.makedirs(cache, exist_ok=True)
    os.makedirs(os.path.join(out, 'images'), exist_ok=True)

    def one(x):
        src, dest = os.path.join(cache, x['id'] + '.jpg'), os.path.join(out, 'images', image_file(x['id']))
        try:
            if not os.path.exists(src):
                body = download(x['url'])
                with open(src + '.part', 'wb') as f:
                    f.write(body)
                os.replace(src + '.part', src)
            if os.path.exists(dest) and os.path.getmtime(dest) >= os.path.getmtime(src):
                return None
            size = subprocess.run(['sips', '-g', 'pixelWidth', '-g', 'pixelHeight', src], capture_output=True, text=True, check=True).stdout
            big = max(int(n) for n in re.findall(r'pixel\w+: (\d+)', size))
            subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '70', '-Z', str(min(big, 640)), src,
                            '--out', dest], capture_output=True, check=True)
            return None if os.path.exists(dest) else 'could not be converted'
        except (OSError, ValueError, subprocess.CalledProcessError) as e:
            return f'{type(e).__name__}: {e}'
    with ThreadPoolExecutor(6) as pool:
        return {i: e for i, e in zip(wanted, pool.map(one, wanted.values())) if e}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('books', nargs='+', type=str.upper)
    ap.add_argument('--out', required=True)
    ap.add_argument('--image-cache', required=True, help='folder for the full-size downloads')
    args = ap.parse_args()
    unknown = [b for b in args.books if b not in NUM]
    if unknown:
        sys.exit(f'Unknown book: {", ".join(unknown)}')
    data, articles = build(args.books, markdown)
    every = {i: x for d in data.values() for i, x in d['images'].items()}
    images = {i: x for i, x in every.items() if LICENSED.search(x['credit'])}
    failed = fetch_images(images, args.image_cache, args.out)
    images = {i: x for i, x in images.items() if i not in failed}
    w = Writer(args.out, data, articles, images)
    refs = Refs()
    for b, d in data.items():
        for (book, c), verses in sorted(refs.verses.items()):
            if book == b:
                verses = sorted(verses)
                for v in verses:
                    w.card(d, v)
                w.chapter(d, b, c, verses)
        for r in d['routes'].values():
            w.route(r)
    for a in articles.values():
        w.article(a)
    print(', '.join(f'{n} {k}' for k, n in w.count.items()) + f', {len(images)} images')
    for i, x in every.items():
        if i not in images:
            print(f'Left out: {i} ({"download failed, " + failed[i] if i in failed else "license: " + (x["credit"] or "no credit")})')


if __name__ == '__main__':
    main()
