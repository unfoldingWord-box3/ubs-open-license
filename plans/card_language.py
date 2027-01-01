"""The language of the research cards. English is built in; other languages add a folder plans/translations/<code>/

  ui.json     wording written by the card script: {English: translation}, plus the settings under "_"
  text.json   UBS text that UBS publishes only in English (articles, textual notes, captions, image
              credits, routes), as {English: translation}. In a translation, ⟦RUT 1 1⟧ is a verse; its label is added here.
  dictionary.json  corrections to UBS's own dictionary in that language (see README.md there)

The dictionaries come from UBS's own edition in that language. What goes on a card is always decided from
the English data, so every language has the same files. Anything untranslated stops the build, so that no
English slips into the cards unnoticed.
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))

NOTE = re.compile(r'(?!QERE|Qere|KETIV|Ketiv|LXX|Brockin[gq]ton|Leningrad|Qumran|Vulgat?[ae]?|[ée]x[áa]pina|daumasontai|egen[êe]th[êe])\b[^\W\d_\u0370-\u05ff]{3,}')


class Language:
    def __init__(self, code='en'):
        self.code, self.ui, self.texts, self.set, self.missing = code, {}, {}, {}, {}
        self.corrections = {}
        if code != 'en':
            folder = os.path.join(HERE, 'translations', code)
            if not os.path.isdir(folder):
                raise SystemExit(f'No translations for {code}: {folder} does not exist')
            self.ui, self.texts = (json.load(open(os.path.join(folder, f), encoding='utf-8')) for f in ('ui.json', 'text.json'))
            self.set = self.ui.pop('_')
            extra = os.path.join(folder, 'dictionary.json')
            if os.path.exists(extra):
                self.corrections = json.load(open(extra, encoding='utf-8'))

    @property
    def english(self):
        return self.code == 'en'

    def find(self, table, kind, s):
        if self.english or not s:
            return s
        if s not in table:
            self.missing[s] = kind
        return table.get(s, s)

    def t(self, s, *values):
        """Wording of the card script; {0}, {1} ... are filled in after translating."""
        s = self.find(self.ui, 'ui', s)
        return s.format(*values) if values else s

    def text(self, s):
        """UBS text."""
        return self.find(self.texts, 'text', s)

    def correct(self, dictionary, meanings):
        """Fill gaps and mend faults in UBS's dictionary in this language. Stops if a correction no longer fits."""
        found = {f'{dictionary} {m["LEXID"]}': m for m in meanings}
        for key, fix in self.corrections.items():
            if not key.startswith(dictionary + ' '):
                continue
            if key not in found:
                raise SystemExit(f'dictionary.json: UBS has no meaning {key}')
            senses = found[key]['LEXSenses']
            if not senses:
                senses.append({})
            sense = senses[0]
            sense.update({k: v for k, v in fix.items() if k != 'replace'})
            for old, new in fix.get('replace', []):
                fields = [k for k in ('DefinitionShort', 'Comments') if old in (sense.get(k) or '')]
                if not fields:
                    raise SystemExit(f'dictionary.json: {key} no longer contains {old!r}')
                for k in fields:
                    sense[k] = sense[k].replace(old, new)

    def translate(self, data, articles, label):
        """Replace the English UBS text in the output of build(). label turns a verse into its name."""
        if self.english:
            return
        def say(s):
            return re.sub(r'⟦(\w{3}) (\d+) (\w+)⟧',
                          lambda m: f'{m[0][:-1]}|{label((m[1], int(m[2]), 0 if m[3] == "front" else int(m[3])))}⟧', self.text(s))
        for a in articles.values():
            own = f'{a["id"]} {a["title"]}'                 # 'Broom' is both a shrub and a household broom
            a['title'] = say(own if own in self.texts else a['title'])
            for s in a['sections']:
                s['heading'], s['paragraphs'] = say(s['heading']), [say(p) for p in s['paragraphs']]
            for w in a['words']:
                w['language'] = self.t(w['language'])
                if '(' in w['transliteration']:             # such as 'zarah (verb)'
                    w['transliteration'] = say(w['transliteration'])
        done = set()                                         # the same note or picture can be in several books
        for d in data.values():
            d['articles'] = {i: articles[i]['title'] for i in d['articles']}
            for kind, fields in (('textual', ['remark']), ('images', ['title', 'description']), ('routes', ['title', 'description'])):
                for x in d[kind].values():
                    if id(x) in done:
                        continue
                    done.add(id(x))
                    for f in fields:
                        x[f] = say(x[f])
                    if kind == 'textual':
                        if not x['suggestion'].startswith('See Remark'):
                            x['suggestion'] = say(x['suggestion'])
                        for r in x['readings']:
                            r['literal'] = say(r['literal'])
                            if NOTE.search(r['hebrew']):     # an editor's remark in English or French
                                r['hebrew'] = self.text(r['hebrew'])

    def check(self):
        if self.missing:
            for s, kind in self.missing.items():
                print(f'Not translated ({kind}): {s}')
            raise SystemExit(f'{len(self.missing)} texts are not in translations/{self.code}. Add them and build again.')
