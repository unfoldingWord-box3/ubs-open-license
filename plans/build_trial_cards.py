#!/usr/bin/env python3
"""TRIAL: research cards with idioms, places, and the reasons behind textual notes.

  python3 plans/build_trial_cards.py JOL RUT TIT --out <new folder> --cards <en_resources> --image-cache <folder>

Same output as build_research_cards.py, plus guides/textual-reasons.md. Links to books outside the trial go to
en_resources on Door43, if --cards has that file.
"""
import argparse, collections, json, os, re

from build_research_cards import (LICENSED, MAX_VERSES, Refs, Text, Writer, bare, build, clean, esc, fetch_images, markdown)
from build_research_data import path

DOOR43 = 'https://git.door43.org/unfoldingWord/en_resources/src/branch/master/'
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
FINALS = str.maketrans('ךםןףץ', 'כמנפצ')


def stem(word):
    return bare(word).translate(FINALS)


def tidy(definition, refs):
    """'literally: X; hence: = Y ◄ Z' -> (X or '', 'Y; Z')"""
    definition = re.sub(r'\s*\(\{A:[^}]*\}\)|\{[NA]:[^}]*\}', '', definition)      # footnote and bibliography codes
    text = re.sub(r'\(= ?', '(or ', ' '.join(clean(definition, refs)))
    m = re.match(r'\((an idiom|a set phrase|a title)[^)]*?literally: (.*?)\)\s*(.*)', text) or \
        re.match(r'()literally: (.*?)[;,]?\s*(?:hence:\s*)?=\s*(.*)', text)
    literal, rest = (m[2], m[3]) if m else ('', text)
    rest = re.sub(r'\s*[;,]?\s*[◄►≈=]\s*', '; ', rest).strip(' ;')
    literal = re.sub(r'[;,]?\s*hence\b.*$', '', literal)
    return literal.strip(' ;:"'), rest


class TrialText(Text):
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


class TrialWriter(Writer):
    def __init__(self, out, data, articles, images, refs, cards):
        super().__init__(out, data, articles, images, refs)
        self.cards, self.text = cards, TrialText()
        self.idioms, self.places = collections.defaultdict(list), collections.defaultdict(list)
        for lang, file in (('hebrew', 'UBSHebrewDic-v0.9.4-en.JSON'), ('greek', 'UBSGreekNTDic-v1.1-en.JSON')):
            with open(path('dictionaries', lang, 'JSON', file), encoding='utf-8-sig') as f:
                entries = json.load(f)
            for e in entries:
                for m in (m for b in e['BaseForms'] for m in b['LEXMeanings']):
                    if m.get('LEXCollocations') or m.get('LEXCoordinates'):
                        self.meaning(lang, e['Lemma'], m)

    def meaning(self, lang, lemma, m):
        verses = {v for r in m.get('LEXReferences') or [] for v in self.refs.code(r)}
        sense = (m['LEXSenses'] or [{}])[0]
        glosses = [re.sub(' [>=] ', ', that is, ', re.sub('^(= |literally: )', '', g)).replace('hence:, that', 'that') for g in sense.get('Glosses') or []]
        if not verses or len(verses) > MAX_VERSES or not glosses:
            return
        literal, meaning = tidy(sense.get('DefinitionShort') or '', self.refs)
        phrases = [p for p in m.get('LEXCollocations') or [] if len(re.split('[ ־]', p)) > 1]
        same = lambda t: re.sub(r'\([^)]*\)|[^a-z]', '', t.lower())
        for v in verses:
            if v[0] not in self.data:
                continue
            grammar = re.match('(a )?(marker|reference to (the cause|a space))', meaning) or any(len(stem(w)) < 2 for p in phrases[:1] for w in re.split('[ ־]', p) if stem(w))
            if phrases and literal and not grammar and same(literal) != same(glosses[0]):
                here = phrases[:1] if lang == 'greek' else [p for p in phrases if self.text.has(v, p)][:1]
                self.count['idioms' if here else 'idioms dropped, words not in the verse'] += 1
                if here:
                    self.idioms[v].append((lang, here[0], glosses, literal, meaning, len(verses)))
            if m.get('LEXCoordinates') and lang == 'hebrew':
                names = self.text.names(v)
                ok = all(any(stem(w) in n or n in stem(lemma) for n in names) for w in re.split('[ ־]', lemma) if stem(w)) if names else False
                self.count['places' if ok else 'places dropped, not a name in UHB'] += 1
                if ok:
                    self.places[v].append((lemma, glosses, meaning, m['LEXCoordinates'][0]))

    def has_card(self, v):
        if v[0] not in self.data:
            return os.path.exists(os.path.join(self.cards, v[0].lower(), str(v[1]), f'{v[2] or "front"}.md'))
        return super().has_card(v) or bool(self.idioms.get(v) or self.places.get(v))

    def go(self, v, label, up):
        return super().go(v, label, up if v[0] in self.data else DOOR43)

    def textual(self, note):
        out = super().textual(note)
        rows = out[-1].split('\n')
        for i, r in enumerate(note['readings']):
            found = list(dict.fromkeys(n for f in r['factors'] for n in re.findall(r'^\s*(\d+)', f) if n in REASONS))
            if found and not r['rating']:
                rows[i] += f' [Set aside because](../../guides/textual-reasons.md) {" and ".join(REASONS[n][0] for n in found)}.'
                self.count['readings with reasons'] += 1
        return out[:-1] + ['\n'.join(rows)]

    def parallels(self, x, v):
        return self.idiom_rows(v) + super().parallels(x, v) + self.place_rows(v)

    def idiom_rows(self, v):
        found = {}
        for lang, phrase, glosses, literal, meaning, _ in sorted(self.idioms.get(v, []), key=lambda i: i[5]):
            # the dictionary lists many phrases under each of their words
            key = frozenset(stem(w) for w in re.split('[ ־]', phrase))
            found.setdefault(key, [lang, phrase, [], literal, meaning])[2].extend(glosses[:2])
        rows = []
        for lang, phrase, glosses, literal, meaning in found.values():
            tag = 'lang="he" dir="rtl"' if lang == 'hebrew' else 'lang="el-x-koine"'
            rows.append(f'- <span {tag}>{esc(phrase)}</span>, literally “{self.links(literal, "../../")}”: '
                        f'**{esc(", ".join(list(dict.fromkeys(glosses))[:3]))}**.'
                        + (f' {self.links(meaning[0].upper() + meaning[1:], "../../").rstrip(".")}.' if meaning else ''))
        return ['## Idioms and set phrases', '\n'.join(rows)] if rows else []

    def place_rows(self, v):
        rows = []
        for lemma, glosses, meaning, at in self.places.get(v, []):
            point = re.fullmatch(r'\s*(-?\d+\.\d+)\s*,\s*(-?\d+\.\d+)\s*', at)     # a few are not a single point
            lat, lon = point.groups() if point else ('', '')
            area = re.match('(nation|land|region|territory|country)', meaning)
            link = '' if area or not point or at.strip() in DOUBTFUL else f' [Map](https://www.openstreetmap.org/?mlat={lat}&mlon={lon}#map=10/{lat}/{lon})'
            rows.append(f'- **{esc(glosses[0])}** <span lang="he" dir="rtl">{esc(lemma)}</span>: {self.links(meaning, "../../").rstrip(".")}.{link}')
        rows = list(dict.fromkeys(rows))
        note = ['Map points come from UBS and may be approximate.'] if any('[Map]' in r for r in rows) else []
        return ['## Places', '\n'.join(rows)] + note if rows else []

    def guide(self):
        self.save('guides/textual-reasons.md', [
            '# Why a reading was set aside',
            'The textual notes come from the Hebrew Old Testament Text Project of the United Bible Societies. Its committee compared the '
            'different forms of a text and chose the one most likely to be original. For most of the others, it recorded one or more of these reasons.',
            '\n'.join(f'- **{(t[3:] if t.startswith("of ") else t)[0].upper()}{(t[3:] if t.startswith("of ") else t)[1:]}.** {more}'
                      for t, more in REASONS.values()),
            '---', 'Shortened and reworded from the UBS guide *Factors Involved in Textual Decisions*, © [United Bible Societies]'
            '(https://github.com/ubsicap/ubs-open-license), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).'], 'guides')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('books', nargs='+', type=str.upper)
    for name in ('--out', '--cards', '--image-cache'):
        ap.add_argument(name, required=True)
    args = ap.parse_args()
    data, articles = build(args.books, markdown)
    images = {i: x for d in data.values() for i, x in d['images'].items() if LICENSED.search(x['credit'])}
    failed = fetch_images(images, args.image_cache, args.out) if args.image_cache != 'none' else {}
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
    w.guide()
    print('\n'.join(f'{n} {k}' for k, n in w.count.items()), f'\n{len(failed)} images failed')


if __name__ == '__main__':
    main()
