#!/usr/bin/env python3
"""Build phase-2-sample/ruth-1-sample.html: a mock-up of the gateway-edit popup and research card for Ruth 1.

Run build_research_data.py first. Needs translationCore's UHB, ULT and UHL, and macOS `sips` to shrink images.

  python3 plans/build_research_sample.py --images /folder/with/<image id>.jpg
"""
import argparse, base64, json, os, re, subprocess, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLE = os.path.join(HERE, 'phase-2-sample')
TC = os.path.expanduser('~/translationCore/resources/')
UHL = TC + 'en/lexicons/uhl/v0.3.1_unfoldingWord/content/'


def load(file):
    with open(file, encoding='utf-8') as f:
        return json.load(f)


def objects(o):
    """Every word and text of a verse, in order."""
    if isinstance(o, list):
        for x in o:
            yield from objects(x)
    elif isinstance(o, dict):
        if o.get('type') in ('word', 'text') and 'text' in o:
            yield o
        for x in o.values():
            if isinstance(x, (list, dict)):
                yield from objects(x)


def popup(word, verse):
    """What gateway-edit's popup shows today (its rules, in src/utils/lexiconPopup.js), plus the new link."""
    strong = word['strong'].split(':')[-1]
    m = re.match(r'[HA](\d+)', strong)
    file = f'{UHL}{int(m[1])}.json' if m else ''
    if not os.path.exists(file):
        return {'lemma': word['lemma'], 'strong': strong, 'pos': '', 'sense': None, 'others': []}
    entry = load(file)
    senses = [(w, s) for w in [entry] + (entry.get('otherEntries') or []) for s in w.get('senses', [])]
    hits = [x for x in senses if f'rut 1:{verse}' in (x[1].get('references') or [])]
    hit = hits[0] if len(hits) == 1 else None
    shown = hit[0] if hit else entry
    short = lambda s: {'glosses': ', '.join(s.get('glosses') or []) or s.get('definition', ''),
                       'topic': ', '.join(s.get('domains') or [])}
    return {'lemma': shown.get('lemma', word['lemma']), 'strong': strong,
            'pos': ', '.join(shown.get('partOfSpeech') or []), 'brief': entry.get('brief', ''),
            'sense': {**short(hit[1]), 'definition': hit[1].get('definition', ''), 'links': hit[1].get('links') or []} if hit else None,
            'others': [short(s) for w, s in senses if not hit or s is not hit[1]][:5]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--images', required=True)
    args = ap.parse_args()
    book = load(os.path.join(SAMPLE, 'books', 'rut.json'))
    uhb = load(TC + 'hbo/bibles/uhb/v3.0.0_unfoldingWord/rut/1.json')
    ult = load(TC + 'en/bibles/ult/v93_unfoldingWord/rut/1.json')
    articles = {i: load(os.path.join(SAMPLE, 'articles', i.lower().replace(':', '-') + '.json')) for i in book['articles']}

    verses = []
    for n in range(1, 23):
        words = [{'t': w['text'], **({'p': popup(w, n)} if w['type'] == 'word' else {})} for w in objects(uhb[str(n)]['verseObjects'])]
        verses.append({'hebrew': words, 'ult': re.sub(r'\s+', ' ', ''.join(o['text'] for o in objects(ult[str(n)]['verseObjects']))).strip(),
                       **book['verses'].get(f'1:{n}', {})})
    ids = list(dict.fromkeys(i for v in verses for i in v.get('images', [])))
    images = {}
    with tempfile.TemporaryDirectory() as tmp:
        for i in ids:
            small = os.path.join(tmp, i + '.jpg')
            subprocess.run(['sips', '-Z', '440', '-s', 'format', 'jpeg', '-s', 'formatOptions', '60',
                            os.path.join(args.images, i + '.jpg'), '--out', small], check=True, stdout=subprocess.DEVNULL)
            with open(small, 'rb') as f:
                images[i] = {k: book['images'][i][k] for k in ('title', 'description', 'credit', 'aiGenerated')}
                images[i]['src'] = 'data:image/jpeg;base64,' + base64.b64encode(f.read()).decode()
    count = lambda kind: {c: sum(1 for k, v in book['verses'].items() if k.startswith(f'{c}:') and v.get(kind)) for c in range(1, 5)}
    data = {'verses': verses, 'images': images, 'textual': book['textual'], 'routes': book['routes'],
            'articles': {i: {'title': a['title'], 'words': a['words'], 'sections': a['sections']} for i, a in articles.items()},
            'where': {k: {i: [c for c, v in book['verses'].items() if i in [x['id'] if isinstance(x, dict) else x for x in v.get(k, [])]]
                          for i in book[k]} for k in ('articles', 'textual')},
            'counts': {k: count(k) for k in ('textual', 'articles', 'images', 'routes')}}
    with open(os.path.join(HERE, 'research_sample_template.html'), encoding='utf-8') as f:
        page = f.read()
    text = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')
    out = os.path.join(SAMPLE, 'ruth-1-sample.html')
    with open(out, 'w', encoding='utf-8') as f:
        f.write(page.replace('/*DATA*/null', text))
    print(out, os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__':
    main()
