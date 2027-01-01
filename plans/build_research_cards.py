#!/usr/bin/env python3
"""Write one Markdown research card per verse, with shared articles, routes and images.

  python3 plans/build_research_cards.py RUT --out /path/to/en_resources --image-cache /some/dir
  python3 plans/build_research_cards.py RUT TIT --lang es-419 --out /path/to/es-419_resources --image-cache /some/dir

Output, inside --out (existing files with these names are replaced, nothing is deleted)
  rut/1/22.md          one card for each verse with data, in unfoldingWord numbering
  rut/1/chapter.md     what the chapter's verses have, each item listed once
  articles/*.md        handbook articles        shared by all cards
  words/*.md           Greek translation advice shared by all cards
  routes/*.md .geojson Bible routes             shared by all cards
  guides/*.md          why readings were set aside, linked from textual notes
  images/*.jpg         at most 640 pixels       shared by all cards

Images missing from --image-cache are downloaded from UBS. Those whose credit names no license are left
out and listed, as are any that cannot be downloaded. Verses and chapters with nothing to show get no file.
The Hebrew and Greek Bible text in parallel passages is UHB and UGNT, read from translationCore's resources folder. Needs macOS (sips) to make the images smaller; otherwise Python 3 only.
"""
import argparse, collections, glob, itertools, json, os, re, shutil, subprocess, sys, unicodedata, urllib.error, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

from card_language import Language
from build_research_data import BOOKS, CODE, NUM, REPO, Refs, build, compact, load_textual, path

NAMES = dict(zip(BOOKS, '''Genesis|Exodus|Leviticus|Numbers|Deuteronomy|Joshua|Judges|Ruth|1 Samuel|2 Samuel|1 Kings|2 Kings
|1 Chronicles|2 Chronicles|Ezra|Nehemiah|Esther|Job|Psalm|Proverbs|Ecclesiastes|Song of Songs|Isaiah|Jeremiah|Lamentations
|Ezekiel|Daniel|Hosea|Joel|Amos|Obadiah|Jonah|Micah|Nahum|Habakkuk|Zephaniah|Haggai|Zechariah|Malachi|Matthew|Mark|Luke|John
|Acts|Romans|1 Corinthians|2 Corinthians|Galatians|Ephesians|Philippians|Colossians|1 Thessalonians|2 Thessalonians|1 Timothy
|2 Timothy|Titus|Philemon|Hebrews|James|1 Peter|2 Peter|1 John|2 John|3 John|Jude|Revelation'''.replace('\n', '').split('|')))
# UBS book numbers after 66 follow the USFM order
DEUTERO = dict(enumerate('''Tobit|Judith|Greek Esther|Wisdom|Sirach|Baruch|Letter of Jeremiah|Song of the Three|Susanna
|Bel and the Dragon|1 Maccabees|2 Maccabees|3 Maccabees|4 Maccabees|1 Esdras|2 Esdras'''.replace('\n', '').split('|'), 67))
L = Language()         # set by --lang
RATING = {'A': 'very high probability', 'B': 'probable, with some doubt', 'C': 'possible, with considerable doubt',
          'D': 'highly uncertain'}
VERSIONS = {'RSV': 'Revised Standard Version', 'NEB': 'New English Bible', 'BJ': 'Bible de Jérusalem (French)',
            'LUT': 'Luther Bible (German)', 'TOB': 'Traduction œcuménique de la Bible (French)'}
LICENSED = re.compile(r'\bCC0|\bCC[ -]BY|\bCCA[ -]SA|\bCC Attribution|\bBY-SA\b|public domain|United Bible Societies|\bUBS\b|Open ?AI', re.I)
FOOTER = ('Research data © [United Bible Societies](https://github.com/ubsicap/ubs-open-license), '
          '[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), adapted by unfoldingWord®: '
          'reformatted, with verse numbers converted.')


def dictionary(lang):
    """[(entry, entry in the language of the cards)] of a UBS dictionary; the two editions have the same entries."""
    name = {'hebrew': 'UBSHebrewDic-v0.9.4', 'greek': 'UBSGreekNTDic-v1.1'}[lang]

    def load(code):
        with open(path('dictionaries', lang, 'JSON', f'{name}-{code}.JSON'), encoding='utf-8-sig') as f:
            return json.load(f)
    english = load('en')
    local = english if L.english else load(L.set['dictionary'])
    L.correct(lang, [m for e in local for x in e['BaseForms'] for m in x['LEXMeanings']])
    return list(zip(english, local, strict=True))


def meanings(pair):
    """[(meaning, the same meaning in the language of the cards)]"""
    a, b = ([m for x in e['BaseForms'] for m in x['LEXMeanings']] for e in pair)
    if [m['LEXID'] for m in a] != [m['LEXID'] for m in b]:
        sys.exit(f'The dictionaries differ at {pair[0]["Lemma"]}')
    return zip(a, b)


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


TEXTS = os.path.expanduser('~/translationCore/resources/')
LINKS = path('plans', 'parallel-word-links.tsv')     # from build_parallel_links.py
MAX_VERSES = 100    # a meaning used in more verses than this is too common to repeat on every card
EXCERPT = 350       # characters of advice on a card
SHOW = 5            # sets with more passages than this are listed without their text
ADVICE = re.compile(r'\blanguages?\b|\btranslat|\brender|\bequivalent|\bexpressed\b|\bidiom', re.I)
TRANSLIT = dict(zip('αβγδεζηθικλμνξοπρσςτυφχψω', 'a b g d e z e th i k l m n x o p r s s t y ph ch ps o'.split()), u='u')


TEXT_CREDIT = (' Hebrew and Greek Bible text in parallel passages: unfoldingWord® Hebrew Bible and unfoldingWord® Greek New '
               'Testament, CC BY-SA 4.0.')

MACULA_CREDIT = (' Matching words found with the MACULA {0} Linguistic Datasets, available at '
                 '[github.com/Clear-Bible/macula-{1}](https://github.com/Clear-Bible/macula-{1}/), © 2022-2024 Biblica, Inc, '
                 '[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).')

# Short wording for the 15 factors in HOTTP/HOTTP-FACTORS-EN.HTML, which explain why a reading was set aside
REASONS = {
    '1': ('it has narrow support', 'It is found in only one textual tradition, such as the Syriac or the Latin Vulgate.'),
    '2': ('its support is less broad than it looks', 'Several traditions have it, but they all follow the same way of explaining a difficult text.'),
    '3': ('it seems to come from one earlier form', 'Scribes and translators solved a difficult text in different ways, and those forms can be traced back to one earlier form.'),
    '4': ('it is an easier reading', 'Scribes and translators tended to simplify difficult texts, so the harder reading is often the older one.'),
    '5': ('it was made to match another passage', 'Scribes sometimes changed wording to agree with a similar or nearby passage.'),
    '6': ('it is an adjustment made in translating', 'Ancient translators had to adjust the wording to suit Greek, Syriac or Latin. That does not mean their Hebrew text was different.'),
    '7': ('it interprets the text', 'Some editors, scribes or translators changed or added words to fit a view, or to make a meaning clear.'),
    '8': ('the language was misunderstood', 'Knowledge of some Hebrew grammar and words was lost, and texts were changed because they were no longer clear.'),
    '9': ('the historical setting was misunderstood', 'Later readers no longer knew some customs and events, and texts were changed to make sense to them.'),
    '10': ('something was left out by accident', 'Copyists sometimes skipped letters, words or sentences, often between two that look alike.'),
    '11': ('something was repeated by accident', 'Copyists sometimes wrote the same letters twice.'),
    '12': ('of another copying mistake', 'Examples are letters confused or swapped, words divided in the wrong place, and words that sound alike.'),
    '13': ('it combines two readings', 'An explanation or alternative written in a manuscript was copied into the text beside the original.'),
    '14': ('it is a conjecture', 'Scholars suggested it because the Hebrew seemed awkward. No Hebrew manuscript or ancient version supports it.'),
    '15': ('the text cannot be fully explained', 'The best text that can be found is still difficult. Translators are often advised to follow an ancient version.'),
}
# UBS map points that do not fit UBS's own description of the place, such as Calneh 'in Syria' with a point in Iraq
DOUBTFUL = {'34.0660665,35.865801', '34.066067,35.865801', '31.765031,35.718565', '32.127213,45.229995',
            '36.005559,32.565267', '34.353071,36.385705', '34.554049,38.265904'}
TAG = {'hebrew': 'lang="he" dir="rtl"', 'greek': 'lang="el-x-koine"'}
FINALS = str.maketrans('ךםןףץ', 'כמנפצ')


def esc(text):
    return re.sub(r'([\\*_\[\]<`])', r'\\\1', text)


def number_safe(text):
    """Keep '1. Use ...' from starting a list."""
    return re.sub(r'^(\d+)\.', r'\1\\.', text)


def verse_label(v):
    return f'{NAMES[v[0]]} {v[1]}:{v[2]}' if v[2] else f'{NAMES[v[0]]} {v[1]} {L.t("title")}'


def reference(code, refs):
    """One UBS code as text; a verse in marks that links() turns into a link where a card exists."""
    found = refs.code(code)
    if found:
        return ' / '.join(f'⟦{v[0]} {v[1]} {v[2] or "front"}|{verse_label(v)}⟧' for v in found)
    b, c, v = int(code[:3]), int(code[3:6]), int(code[6:9])
    name = NAMES[BOOKS[b - 1]] if 1 <= b <= 66 else DEUTERO.get(b)
    if not name:
        return L.t('a passage outside the 66 books')      # 11200307900004 only: UBS book 112 is not documented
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
            # the space keeps 'FAUNA:2.14' and its label '2.14 Elephant' from running together
            m = re.search(r'(FAUNA|FLORA|REALIA):([\d.]*\d)', (n.get('target') or '') + ' ' + ''.join(n.itertext()))
            return f'⟦{m[1].title()}:{m[2]}|{inner.strip()}⟧' if m else inner
        mark = {'i': '*', 'b': '**'}.get(n.tag)
        if mark and inner.strip():
            a, z = re.match(r'\s*', inner)[0], re.search(r'\s*$', inner)[0]
            return f'{a}{mark}{inner.strip()}{mark}{z}'
        return f'<sup>{inner}</sup>' if n.tag == 'sup' else inner
    out = CODE.sub(lambda m: reference(m[1], refs), ' '.join(walk(node).split()))
    return '' if re.fullmatch('[—\\s]*', out) else out


def bare(text):
    return re.sub(r'[^\u05d0-\u05ea\u03b1-\u03c9]', '', unicodedata.normalize('NFD', text.lower()).replace('ς', 'σ'))


def clean(comment, refs, pointer=r'(For|See)\b[^.]*(\bsee\b[^.]*)?'):
    """Comment markup as Markdown: {S:code} is a reference, {L:word<..>} a word, [b] a meaning letter."""
    comment = re.sub(r'\s*\(\{A:[^}]*\}\)|\{[NA]:[^}]*\}', '', comment)      # footnote and bibliography codes
    text = re.sub(r'\{L:([^<}]+)(?:<[^}]*>)?\}', r'\1', comment)
    text = re.sub(r'\{D:([\d.]+)\}', L.t('domain {0}', r'\1'), text)
    text = re.sub(r'(?<=[\u0370-\u03ff\u1f00-\u1fff])\[[a-z]{1,2}\]', '', text)
    text = re.sub(r'([\u0370-\u03ff\u1f00-\u1fff]+) \(\1\)', r'\1', text)      # a word followed by itself

    def references(m):
        """One code, several, or a range 'code-code'."""
        found = [reference(c, refs) for c in dict.fromkeys(re.findall(r'\d{14}', m[1]))]
        if '-' in m[1] and len(found) == 2:
            return L.t(' to ').join(found)
        return ', '.join(dict.fromkeys(found))
    out = []
    for paragraph in text.split('|'):
        # a paragraph that only points to another dictionary entry is no help here
        if paragraph.strip() and not re.fullmatch(rf'\s*{pointer}\.?\s*', paragraph):
            out.append(' '.join(re.sub(r'\{S:([\d\s-]+)\}', references, esc(paragraph)).split()))
    return out


def load_advice(refs):
    """[meaning with a comment that gives translation advice]"""
    seen, out = collections.Counter(), []
    local = {} if L.english else {'pointer': L.set['pointer']}
    for pair in dictionary('greek'):
        e = pair[0]
        for m, shown in meanings(pair):
            verses = list(dict.fromkeys(v for r in m.get('LEXReferences') or [] for v in refs.code(r)))
            for s, x in itertools.zip_longest(m['LEXSenses'], shown['LEXSenses'], fillvalue={}):   # a few are missing in translation
                if s.get('Comments') and verses:
                    name = ''.join(TRANSLIT.get(c, '') for c in re.sub('(?<=[αεο])υ', 'u', bare(e['Lemma'])))
                    seen[name] += 1
                    named = {v for c in re.findall(r'\d{14}', s['Comments']) for v in refs.code(c)}
                    comment = clean(x.get('Comments') or '', refs, **local)
                    out.append({'file': f'words/{name}-{seen[name]}.md', 'lemma': e['Lemma'], 'raw': s['Comments'],
                                'glosses': [re.sub(r' \((see|ver|veja|véase|voir)( también| aussi)? \{L:[^}]*\}\)|\{N:\d+\}', '', g) for g in x.get('Glosses') or []],
                                'definition': ' '.join(clean(x.get('DefinitionShort') or '', refs, **local)),
                                'comment': comment, 'ours': bool(x.get('AIGenerated')), 'verses': verses, 'named': named,
                                'advice': bool(comment) and any(ADVICE.search(p) for p in clean(s['Comments'], refs))})
    return out


def stem(word):
    return bare(word).translate(FINALS)


def tidy_local(definition, refs):
    """tidy() for the language of the cards, whose wording for 'literally' and 'hence' is in ui.json."""
    if L.english:
        return tidy(definition, refs)
    text = re.sub(r'\(= ?', '(', ' '.join(clean(definition, refs, pointer=L.set['pointer'])))
    literally, hence = L.set['literally'], L.set['hence']
    m = re.match(rf"\([^()]*?{literally}\s*('.*?'|[^()]*)\)\s*(.*)", text) or \
        re.match(rf'()=?\s*{literally}\s*(.*?)[;,]?\s*(?:{hence}:?\s*=?|=)\s*(.*)', text)
    literal, rest = m.groups()[-2:] if m else ('', text)
    rest = re.sub(r'\s*[;,]?\s*[◄►≈=]\s*', '; ', rest).strip(' ;')
    literal = re.sub(rf'[;,]?\s*{hence}\b.*$', '', literal)
    return literal.strip(' ;:"\'“”«»'), rest


def tidy(definition, refs):
    """'literally: X; hence: = Y ◄ Z' -> (X or '', 'Y; Z')"""
    text = re.sub(r'\(= ?', '(or ', ' '.join(clean(definition, refs)))
    m = re.match(r'\((an idiom|a set phrase|a title)[^)]*?literally: (.*?)\)\s*(.*)', text) or \
        re.match(r'()literally: (.*?)[;,]?\s*(?:hence:\s*)?=\s*(.*)', text)
    literal, rest = (m[2], m[3]) if m else ('', text)
    rest = re.sub(r'\s*[;,]?\s*[◄►≈=]\s*', '; ', rest).strip(' ;')
    literal = re.sub(r'[;,]?\s*hence\b.*$', '', literal)
    return literal.strip(' ;:"'), rest


class Text:
    """Words of UHB and UGNT, found by UBS or MACULA word number."""
    def __init__(self):
        newest = lambda p: max(glob.glob(TEXTS + p), key=lambda d: [int(n) for n in re.findall(r'\d+', os.path.basename(d))])
        self.dirs = {False: newest('hbo/bibles/uhb/v*'), True: newest('el-x-koine/bibles/ugnt/v*')}
        self.cache, self.lemma, self.index = {}, collections.defaultdict(set), {}
        self.links = {}                                      # code -> (verse, word number), where counting is unreliable
        if os.path.exists(LINKS):
            with open(LINKS, encoding='utf-8') as f:
                for code, v, n in (l.rstrip('\n').split('\t') for l in f if l[0] != '#' and not l.startswith('code')):
                    b, c, v = re.match(r'(\w+) (\d+):(\w+)', v).groups()
                    self.links[code] = ((b, int(c), 0 if v == 'front' else int(v)), int(n))
        for pair in dictionary('greek'):
            for m, _ in meanings(pair):
                for r in m.get('LEXReferences') or []:
                    self.lemma[r[:14]].add(bare(pair[0]['Lemma']))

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

    def names(self, v):
        """Stems of the words UHB tags as proper names in a verse."""
        self.verse(v)
        out = set()

        def walk(o):
            if isinstance(o, list):
                for x in o:
                    walk(x)
            elif isinstance(o, dict):
                if o.get('type') == 'word' and 'Np' in o.get('morph', ''):
                    out.add(stem(o.get('lemma') or o['text']))
                for x in o.values():
                    walk(x)
        chapter = next(c for f, c in self.cache.items() if f.endswith(os.path.join(v[0].lower(), f'{v[1]}.json')))
        walk(chapter.get(str(v[2] or 'front'), {}))
        return out

    def has(self, v, phrase):
        """Whether the words of a Hebrew phrase, given in dictionary form, are in the verse."""
        verse = [(stem(t), stem(l)) for t, l in self.verse(v) if l is not None]
        for word in re.split('[ ־]', phrase):
            q = stem(word)
            if not q:
                continue
            forms = {q, re.sub('ימ$', '', q), re.sub('^[בכלמ]', '', q), re.sub('^[בכלמ]|ימ$', '', q)}
            if not any(q == l or (len(q) == 1 and t.startswith(q)) or any(len(f) > 1 and (f == l or f in t or l.startswith(f)) for f in forms)
                       for t, l in verse):
                return False
        return True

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
        """The verses with matching words in bold, or None if the words cannot be placed in our text."""
        spots = self.counted(verses, full, refs)
        if spots is None and all(self.links.get(c, (None,))[0] in verses for c in full):
            spots = collections.defaultdict(set)
            for v, n in map(self.links.get, full):
                spots[v].add(n)
        return None if spots is None else self.bold(verses, spots)

    def counted(self, verses, full, refs):
        """{verse: word numbers} by counting words, or None if the numbers do not fit our text."""
        codes, good, tested, out = collections.defaultdict(list), 0, 0, collections.defaultdict(set)
        for code in full:
            found = refs.code('0' + code[1:9] + '00000' if code[0] == 'o' else code)
            if len(found) != 1 or found[0] not in verses:
                return None
            codes[found[0]].append(code)
        for v in verses:
            words = [bare(lemma) for _, lemma in self.verse(v) if lemma is not None]
            for code in codes[v]:
                n, forms = self.known(code)
                if not 1 <= n <= len(words):
                    return None
                out[v].add(n)
                if forms:
                    tested += 1
                    fits = lambda i: 1 <= i <= len(words) and words[i - 1] in forms
                    good += fits(n)
                    if not fits(n) and any(fits(n + d) for d in (-2, -1, 1, 2)):
                        return None                         # the numbering looks shifted here
        return out if tested and good / tested >= .7 else None

    def bold(self, verses, spots):
        out = []
        for v in verses:
            verse, n = self.verse(v), 0
            text = ''
            for t, lemma in verse:
                n += lemma is not None
                text += f'<b>{esc(t)}</b>' if lemma is not None and n in spots[v] else esc(t)
            out.append(re.sub(r'</b>( |־)<b>', r'\1', ' '.join(text.split())))
        nt = NUM[verses[0][0]] > 39
        if ' '.join(out).count('<b>') > 9:
            # gateway-edit's Markdown converter loses text when more than about ten tags are nested in one,
            # so keep long passages in one direction with invisible marks instead of a span
            return ('' if nt else '\u2067') + ' '.join(out) + ('' if nt else '\u2069')
        return f'<span lang="{"el-x-koine" if nt else "he"}" dir="{"ltr" if nt else "rtl"}">{" ".join(out)}</span>'


def bare_reason(t):
    """'of another copying mistake' follows 'because', so drop the 'of' when it stands alone."""
    of = L.t('of another copying mistake').split(' ')[0] + ' '
    return t[len(of):] if t == L.t('of another copying mistake') else t


def footer(translated=False):
    """The credit line; translated means the file has UBS text that we translated."""
    return L.t(FOOTER) + (' ' + L.t('_ai_footer') if translated and not L.english else '')


class Writer:
    def __init__(self, out, data, articles, images, refs):
        self.out, self.data, self.articles, self.images, self.count = out, data, articles, images, collections.Counter()
        self.refs, self.text, self.words = refs, Text(), {}
        self.advice = collections.defaultdict(list)          # verse -> comments worth showing on its card
        for a in load_advice(refs):
            for v in a['verses']:
                if v[0] in data and a['advice'] and (len(a['verses']) <= MAX_VERSES or v in a['named']):
                    self.advice[v].append(a)
        self.idioms, self.places = collections.defaultdict(list), collections.defaultdict(list)
        for lang in ('hebrew', 'greek'):
            for pair in dictionary(lang):
                for m, shown in meanings(pair):
                    if m.get('LEXCollocations') or m.get('LEXCoordinates'):
                        self.meaning(lang, pair[0]['Lemma'], m, shown)
        self.sets = {p.get('Id'): [(refs.hebrew(x.get('Ref')), x.get('Text'), (x.findtext('Full') or '').split()) for x in p]
                     for p in ET.parse(os.path.join(REPO, 'parallel passages', 'ParallelPassages-MACULA.xml')).getroot()}

    def meaning(self, lang, lemma, m, shown):
        verses = {v for r in m.get('LEXReferences') or [] for v in self.refs.code(r)}
        sense = (m['LEXSenses'] or [{}])[0]
        glosses = [re.sub(' [>=] ', ', that is, ', re.sub('^(= |literally: )', '', g)).replace('hence:, that', 'that') for g in sense.get('Glosses') or []]
        if not verses or len(verses) > MAX_VERSES or not glosses:
            return
        literal, meaning = tidy(sense.get('DefinitionShort') or '', self.refs)
        phrases = [p for p in m.get('LEXCollocations') or [] if len(re.split('[ ־]', p)) > 1]
        same = lambda t: re.sub(r'\([^)]*\)|[^a-z]', '', t.lower())
        # the English text decides what to show; these are the words shown
        local = (shown['LEXSenses'] or [{}])[0]
        said = glosses if L.english else [re.sub(' [>=] ', L.t(', that is, '), re.sub(rf'^(= |{L.set["literally"]} *)', '', g)) for g in local.get('Glosses') or []] or glosses
        literal_said, meaning_said = tidy_local(local.get('DefinitionShort') or '', self.refs)
        ai, area = bool(local.get('AIGenerated')), bool(re.match('(nation|land|region|territory|country)', meaning))
        for v in verses:
            if v[0] not in self.data:
                continue
            grammar = re.match('(a )?(marker|reference to (the cause|a space))', meaning) or any(len(stem(w)) < 2 for p in phrases[:1] for w in re.split('[ ־]', p) if stem(w))
            if phrases and literal and not grammar and same(literal) != same(glosses[0]):
                here = phrases[:1] if lang == 'greek' else [p for p in phrases if self.text.has(v, p)][:1]
                self.count['idioms' if here else 'idioms dropped, words not in the verse'] += 1
                if here:
                    self.idioms[v].append((lang, here[0], said, literal_said, meaning_said, len(verses), ai))
            if m.get('LEXCoordinates') and lang == 'hebrew':
                names = self.text.names(v)
                ok = all(any(stem(w) in n or n in stem(lemma) for n in names) for w in re.split('[ ־]', lemma) if stem(w)) if names else False
                self.count['places' if ok else 'places dropped, not a name in UHB'] += 1
                if ok:
                    self.places[v].append((lemma, said, meaning_said, m['LEXCoordinates'][0], area, ai))

    def links(self, text, up):
        """⟦target|label⟧ -> a link if this run writes the target, else just the label."""
        def swap(m):
            target, label = m[1], m[2]
            if target in self.articles:
                return f'[{label}]({up}{self.article_file(target)})'
            if ' ' not in target:
                return label                             # an article outside this run
            b, c, v = target.split(' ')
            return self.go((b, int(c), 0 if v == 'front' else int(v)), label, up)
        return re.sub(r'⟦([^|⟧]+)\|([^⟧]*)⟧', swap, text)

    def has_card(self, v):
        x = self.data[v[0]]['verses'].get(f'{v[1]}:{v[2] or "front"}', {}) if v[0] in self.data else {}
        return any(x.get(k) for k in ('textual', 'articles', 'parallels', 'routes')) or any(
            i in self.images for i in x.get('images', [])) or bool(self.advice.get(v) or self.idioms.get(v) or self.places.get(v))

    def go(self, v, label, up):
        """A link to a verse's card, or just the label if it has none."""
        return f'[{label}]({up}{v[0].lower()}/{v[1]}/{v[2] or "front"}.md)' if self.has_card(v) else label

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
            f.write(L.typography('\n\n'.join(b for b in blocks if b) + '\n'))
        self.count[kind] += 1

    def image(self, x, up):
        caption = esc(x['description'] or x['title'])
        file = f'{up}images/{image_file(x["id"])}'
        credit = L.t('Image generated by AI.') + ' ' if x['aiGenerated'] else ''
        return f'[![{caption}]({file})]({file})\n\n{caption}. *{credit}{L.t("Credit")}: {esc(L.text(x["credit"]))}*'

    @staticmethod
    def heading(note):
        return L.t('Textual question') if re.match('See Remark', note['suggestion']) else f'{L.t("Suggested")}: “{esc(note["suggestion"])}”'

    def textual(self, note):
        out = [f'### {self.heading(note)}', number_safe(esc(re.sub(r'</?span[^>]*>', '', note['remark'])))]
        rows = []
        for r in note['readings']:
            row = f'- <span lang="he" dir="rtl">{esc(r["hebrew"])}</span>: “{esc(r["literal"])}”'
            if r['rating']:
                grade = L.t(RATING.get(r['rating']))
                row += ' **' + L.t('Preferred, rated {0}', r['rating']) + (f' ({grade})' if grade else '') + '.**'
            names = list(dict.fromkeys(L.t(VERSIONS[v['name']]) if v['name'] in VERSIONS else v['name'] for v in r['versions'] if v['name']))
            row += f' {L.t("Followed by")}: {", ".join(names)}.' if names else ''
            found = list(dict.fromkeys(n for f in r['factors'] for n in re.findall(r'^\s*(\d+)', f) if n in REASONS))
            if found and not r['rating']:
                row += f' [{L.t("Set aside because")}](../../guides/textual-reasons.md) {L.t(" and ").join(L.t(REASONS[n][0]) for n in found)}.'
                self.count['readings with reasons'] += 1
            rows.append(row)
        return out + ['\n'.join(rows)]

    def card(self, d, v):
        cv = f'{v[1]}:{v[2] or "front"}'
        if not self.has_card(v):
            self.count['verses without data'] += 1
            return
        x, up = d['verses'].get(cv, {}), '../../'
        images = [d['images'][i] for i in x.get('images', []) if i in self.images]
        out = [f'# {verse_label(v)}']
        if x.get('textual'):
            out += ['## ' + L.t('Textual notes'), L.t('_ai_text') if not L.english and not L.own_notes else ''] + [b for i in x['textual'] for b in self.textual(d['textual'][i])]
        else:
            out += ['## ' + L.t('Textual notes'), L.t('There are no textual notes for this verse.')
                    + (' ' + L.t('They cover only the Old Testament.') if NUM[v[0]] > 39 else '')]
        if x.get('articles'):
            out += ['## ' + L.t('Background articles'), '\n'.join(
                f'- [{esc(d["articles"][a["id"]])}]({up}{self.article_file(a["id"])})'
                + (f' <span dir="auto">{esc(", ".join(a["words"]))}</span>' if a['words'] else '') for a in x['articles'])]
        else:
            out += ['## ' + L.t('Background articles'), L.t('There are no background articles for this verse.')]
        self.macula = set()                                  # languages whose passages need the MACULA credit
        out += self.translation(v) + self.idiom_rows(v) + self.parallels(x, v) + self.place_rows(v)
        if x.get('routes'):
            out += ['## ' + L.t('Bible routes'), '\n'.join(self.route_link(d['routes'][i], up) for i in x['routes'])]
        if images:
            out += ['## ' + L.t('Images')] + [self.image(i, up) for i in images]
        self.save(f'{v[0].lower()}/{v[1]}/{v[2] or "front"}.md', out + ['---', footer(x.get('textual') and not L.own_notes or x.get('articles') or x.get('routes') or images) + (L.t(TEXT_CREDIT) if any('<b>' in b for b in out) else '')
                  + ''.join(L.t(MACULA_CREDIT, L.t(m[0]), m[1]) for m in sorted(self.macula, reverse=True))], 'verse cards')

    def passages(self, verses, up):
        label = re.sub(r'^\w{3}', lambda m: NAMES[m[0]], compact(verses)).replace(':front', ' ' + L.t('title'))
        return self.go(verses[0], label, up)

    def translation(self, v):
        # most specific first: advice that names this verse, then the rarest meaning
        rows, seen = [], {}
        for a in sorted(self.advice.get(v, []), key=lambda a: (v not in a['named'], len(a['verses']))):
            if a['raw'] in seen:
                seen[a['raw']]['also'].append(a['lemma'])
                self.words[a['file']] = a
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
                for sentence in re.split(r'(?<=[.!?’”)]) (?=[A-Z‘“(⟦])' if L.english else L.set['sentence'], text):
                    if cut and shown(cut + sentence) > EXCERPT:
                        break
                    cut = f'{cut} {sentence}'.strip()
                text = cut
            words = ', '.join(dict.fromkeys([a['lemma'], *row['also']]))
            gloss = ', '.join(a['glosses'][:3])
            out.append(f'- [{esc(words)}](../../{a["file"]})' + (f' “{esc(gloss)}”' if gloss else '') + f': {self.links(text, "../../")}'
                       + ('' if short else f' [{L.t("Read more")}](../../{a["file"]})'))
            self.words[a['file']] = a
            self.count['pieces of advice'] += 1
        return ['## ' + L.t('Translation advice'), '\n'.join(out)]

    def parallels(self, x, v):
        out = []
        for i in x.get('parallels', []):
            rows = [r for r in self.sets[i] if r[0]]
            others = [r for r in rows if v not in r[0]]
            kinds = {t for _, t, _ in rows}
            nt, plain = NUM[v[0]] > 39, len(rows) <= SHOW
            lines = []
            for verses, kind, full in sorted(rows, key=lambda r: v not in r[0]) if plain else []:
                text = self.text.marked(verses, full, self.refs) if kind != 'LXX' and full else None
                self.count['passages highlighted' if text else 'Septuagint passages' if kind == 'LXX' else 'passages without highlighting'] += 1
                if text:
                    # Hebrew words are marked with MACULA ids; Greek ones use MACULA only through the links file
                    self.macula |= {('Hebrew', 'hebrew')} if kind == 'MACULA' else set() if self.text.counted(verses, full, self.refs) else {('Greek', 'greek')}
                    lines.append(f'- {L.t("This passage") if v in verses else self.passages(verses, "../../")}: {text}')
                elif v not in verses:
                    lines.append(f'- {self.passages(verses, "../../")}')
            names = lambda l: ', '.join(NAMES[r[0][0][0]] + ' ' + compact(r[0]).split(' ', 1)[1].replace(':front', ' ' + L.t('title')) for r in l)
            if 'LXX' in kinds:
                quoted = [r for r in others if (NUM[r[0][0][0]] > 39) != nt] or others
                out.append(f'### {L.t("Old Testament wording used here" if nt else "Used in the New Testament")}: {names(quoted)}')
            else:
                out.append('### ' + L.t('Shares wording with {0}', names(others) if plain else L.t('{0} other passages', len(others))))
            out.append('\n'.join(lines) if plain else ', '.join(self.passages(r[0], '../../') for r in others) + '.')
            if 'LXX' in kinds:
                out.append(L.t('The match was made with the Septuagint, the ancient Greek translation of the Old Testament, '
                               'so it may be less close in Hebrew.'))
        if not out:
            return []
        note = [L.t('Matching words are in bold.')] if any('<b>' in b for b in out) else []
        return ['## ' + L.t('Parallel passages')] + note + out

    def phrases(self, v):
        """{words: [language, phrase, glosses, literal, meaning, AI-written]}, rarest first"""
        found = {}
        for lang, phrase, glosses, literal, meaning, _, ai in sorted(self.idioms.get(v, []), key=lambda i: i[5]):
            # the dictionary lists many phrases under each of their words
            key = frozenset(stem(w) for w in re.split('[ ־]', phrase))
            row = found.setdefault(key, [lang, phrase, [], literal, meaning, False])
            row[2].extend(glosses[:2])
            row[5] |= ai
        return found

    def idiom_rows(self, v):
        rows = []
        for lang, phrase, glosses, literal, meaning, ai in self.phrases(v).values():
            rows.append(f'- <span {TAG[lang]}>{esc(phrase)}</span>'
                        + (f', {L.t("literally")} “{self.links(literal, "../../")}”' if literal else '') + ': '
                        f'**{esc(", ".join(list(dict.fromkeys(glosses))[:3]))}**.'
                        + (f' {self.links(meaning[0].upper() + meaning[1:], "../../").rstrip(".")}.' if meaning else '') + (f' *({L.t("AI")})*' if ai else ''))
        return ['## ' + L.t('Idioms and set phrases'), '\n'.join(rows)] + self.ai_note(rows) if rows else []

    @staticmethod
    def ai_note(rows):
        """UBS marks some dictionary text outside English as written by AI, and asks for a human check."""
        return [L.t('_ai_dictionary')] if not L.english and any(f'*({L.t("AI")})*' in r for r in rows) else []

    def place_rows(self, v):
        rows = []
        for lemma, glosses, meaning, at, area, ai in self.places.get(v, []):
            point = re.fullmatch(r'\s*(-?\d+\.\d+)\s*,\s*(-?\d+\.\d+)\s*', at)     # a few are not a single point
            lat, lon = point.groups() if point else ('', '')
            link = '' if area or not point or at.strip() in DOUBTFUL else f' [{L.t("Map")}](https://www.openstreetmap.org/?mlat={lat}&mlon={lon}#map=10/{lat}/{lon})'
            rows.append(f'- **{esc(glosses[0])}** <span lang="he" dir="rtl">{esc(lemma)}</span>: {self.links(meaning, "../../").rstrip(".")}.{link}' + (f' *({L.t("AI")})*' if ai else ''))
        rows = list(dict.fromkeys(rows))
        note = [L.t('Map points come from UBS and may be approximate.')] if any(f'[{L.t("Map")}](' in r for r in rows) else []
        return ['## ' + L.t('Places'), '\n'.join(rows)] + note + self.ai_note(rows) if rows else []

    def guide(self):
        self.save('guides/textual-reasons.md', [
            '# ' + L.t('Why a reading was set aside'),
            L.t('The textual notes come from the Hebrew Old Testament Text Project of the United Bible Societies. Its committee compared the '
            'different forms of a text and chose the one most likely to be original. For most of the others, it recorded one or more of these reasons.'),
            '\n'.join(f'- **{bare_reason(t)[0].upper()}{bare_reason(t)[1:]}.** {more}'
                      for t, more in ((L.t(t), L.t(more)) for t, more in REASONS.values())),
            '---', L.t('Shortened and reworded from the UBS guide *Factors Involved in Textual Decisions*, © [United Bible Societies]'
            '(https://github.com/ubsicap/ubs-open-license), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).')], 'guides')

    def word_files(self):
        for file, a in self.words.items():
            by = collections.defaultdict(list)
            for v in sorted(a['verses'], key=lambda v: (NUM[v[0]], *v[1:])):
                by[v[0]].append(v)
            out = [f'# {a["lemma"]}', f'**{esc(", ".join(a["glosses"]))}**' if a['glosses'] else '',
                   self.links(a['definition'], '../'), '## ' + L.t('Translation advice')] + [number_safe(self.links(p, '../')) for p in a['comment']]
            out += [f'## {L.t("Verses with this meaning")} ({len(a["verses"])})', '\n'.join(
                f'- {NAMES[b]}: ' + ', '.join(self.go(v, f'{v[1]}:{v[2]}', '../') for v in l) for b, l in by.items())]
            self.save(file, out + ['---', L.t('From the *UBS Greek New Testament Dictionary*.') + (' ' + L.t('_ai_word') if a['ours'] and not L.english else '') + ' ' + footer()], 'word files')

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
                where[kind][i].insert(0, L.t('whole chapter'))
        advice = collections.defaultdict(list)
        for v in verses:
            for a in self.advice.get(v, []):
                advice[a['file']].append(v[2])
        idioms, places = {}, {}
        for v in verses:
            for key, (lang, phrase, glosses, *_) in self.phrases(v).items():
                idioms.setdefault(key, (lang, phrase, glosses[0], []))[3].append(v[2] or 'front')
            for lemma, glosses, *_ in self.places.get(v, []):
                l = places.setdefault((lemma, glosses[0]), [])
                l += [v[2] or 'front'] if (v[2] or 'front') not in l else []
        go = lambda l: ', '.join(x if x == L.t('whole chapter') else f'[{c} {L.t("title")}](front.md)' if x == 'front' else f'[{c}:{x}]({x}.md)' for x in l)
        up, out = '../../', [f'# {NAMES[book]} {c}']
        if where['textual']:
            out += ['## ' + L.t('Textual notes'), '\n'.join(f'- {go(l)}: {self.heading(d["textual"][i])}' for i, l in where['textual'].items())]
        if where['articles']:
            out += ['## ' + L.t('Background articles'), '\n'.join(
                f'- [{esc(d["articles"][i])}]({up}{self.article_file(i)}): {go(l)}' for i, l in where['articles'].items())]
        if advice:
            out += ['## ' + L.t('Translation advice'), '\n'.join(
                f'- [{esc(self.words[f]["lemma"])}](../../{f}) “{esc(", ".join(self.words[f]["glosses"][:3]))}”: {go(l)}'
                for f, l in advice.items())]
        if idioms:
            out += ['## ' + L.t('Idioms and set phrases'), '\n'.join(
                f'- <span {TAG[lang]}>{esc(phrase)}</span> “{esc(gloss)}”: {go(l)}'
                for lang, phrase, gloss, l in idioms.values())]
        if where['parallels']:
            verses_in = sorted({x for l in where['parallels'].values() for x in l}, key=lambda x: 0 if x == 'front' else x)
            out += ['## ' + L.t('Parallel passages'), go(verses_in)]
        if places:
            out += ['## ' + L.t('Places'), '\n'.join(
                f'- {esc(gloss)} <span lang="he" dir="rtl">{esc(lemma)}</span>: {go(l)}' for (lemma, gloss), l in places.items())]
        if where['routes']:
            out += ['## ' + L.t('Bible routes'), '\n'.join(f'{self.route_link(d["routes"][i], up)}: {go(l)}' for i, l in where['routes'].items())]
        images = [(i, l) for i, l in where['images'].items() if i in self.images]
        if images:
            out += ['## ' + L.t('Images')] + [f'{self.image(d["images"][i], up)}\n\n{L.t("Verses")}: {go(l)}' for i, l in images]
        if len(out) > 1:
            self.save(f'{book.lower()}/{c}/chapter.md', out + ['---', footer(where['textual'] and not L.own_notes or where['articles'] or where['routes'] or images)], 'chapter files')

    def article(self, a):
        words = '\n'.join(f'- {w["language"]}: <span dir="auto">{esc(w["lemma"])}</span>'
                          + (f' ({esc(w["transliteration"])})' if w['transliteration'] else '') for w in a['words'])
        out = [f'# {esc(a["title"])}', L.t('_ai_article') if not L.english else '', words]
        for s in a['sections']:
            h = s['heading']
            if h and h not in ('References', L.texts.get('References')):
                # some headings are really opening sentences
                out.append(f'## {h}' if len(h) <= 60 and not re.search(r'[⟦*]|[.)]$', h) else number_safe(h) + ('' if h[-1] in '.!?”)' else ':'))
            out += [number_safe(p) for p in s['paragraphs']]
        pictures = [x for x in self.images.values() if a['id'] in x['articles']]
        if pictures:
            out += ['## ' + L.t('Images')] + [self.image(x, '../') for x in pictures]
        name, _, number = a['id'].partition(':')
        source = L.t('From *{0}* {1}, a United Bible Societies handbook.', name, number)
        self.save(self.article_file(a['id']), [self.links(b, '../') for b in out] + ['---', f'{source} {footer()}'], 'articles')

    def route(self, r):
        base = self.route_file(r['id'])
        refs = lambda m: f'⟦{m[1]} {m[2]} {m[3]}|{NAMES[m[1]]} {m[2]}:{m[3]}⟧' if m[1] in NAMES else m[0]
        # descriptions use English numbering, as unfoldingWord does
        text = re.sub(r'\b([1-3A-Z]{3}) (\d+):(\d+)', refs, esc(r['description']))
        self.save(base + '.md', [f'# {esc(self.route_title(r))}', L.t('_ai_text') if not L.english else '', self.links(text, '../'),
                                 f'[{L.t("Route line for map tools (GeoJSON)")}]({os.path.basename(base)}.geojson)', '---', footer()], 'routes')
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
    global L
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('books', nargs='+', type=str.upper)
    ap.add_argument('--out', required=True)
    ap.add_argument('--image-cache', required=True, help='folder for the full-size downloads')
    ap.add_argument('--lang', default='en', help='en, or a folder in plans/translations')
    args = ap.parse_args()
    unknown = [b for b in args.books if b not in NUM]
    if unknown:
        sys.exit(f'Unknown book: {", ".join(unknown)}')
    data, articles = build(args.books, markdown)             # with English names, which text.json has too
    L = Language(args.lang)
    NAMES.update(L.set.get('books', {}))
    DEUTERO.update({int(n): name for n, name in L.set.get('deuterocanon', {}).items()})
    L.translate(data, articles, verse_label, load_textual(Refs(), L.set['textual']) if L.set.get('textual') else ())
    L.check()
    every = {i: x for d in data.values() for i, x in d['images'].items()}
    images = {i: x for i, x in every.items() if LICENSED.search(x['credit'])}
    failed = fetch_images(images, args.image_cache, args.out)
    images = {i: x for i, x in images.items() if i not in failed}
    refs = Refs()
    w = Writer(args.out, data, articles, images, refs)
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
    w.word_files()
    w.guide()
    L.check()
    print(', '.join(f'{n} {k}' for k, n in w.count.items()) + f', {len(images)} images')
    for i, x in every.items():
        if i not in images:
            print(f'Left out: {i} ({"download failed, " + failed[i] if i in failed else "license: " + (x["credit"] or "no credit")})')


if __name__ == '__main__':
    main()
