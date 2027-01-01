"""The language of the research cards. English is built in; other languages add a folder plans/translations/<code>/

  ui.json     wording written by the card script: {English: translation}, plus the settings under "_"
  text.json   UBS text that UBS publishes only in English (articles, textual notes, captions, image
              credits, routes), as {English: translation}. In a translation, ⟦RUT 1 1⟧ is a verse; its label is added here.
  dictionary.json  corrections to UBS's own dictionary in that language (see README.md there)
  notes.json  corrections to the textual notes, where UBS has them in that language ("textual" in ui.json)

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
        self.corrections, self.note_fixes = {}, {}
        if code != 'en':
            folder = os.path.join(HERE, 'translations', code)
            if not os.path.isdir(folder):
                raise SystemExit(f'No translations for {code}: {folder} does not exist')
            self.ui, self.texts = (json.load(open(os.path.join(folder, f), encoding='utf-8')) for f in ('ui.json', 'text.json'))
            self.set = self.ui.pop('_')
            extra = os.path.join(folder, 'dictionary.json')
            if os.path.exists(extra):
                self.corrections = json.load(open(extra, encoding='utf-8'))
            extra = os.path.join(folder, 'notes.json')
            if os.path.exists(extra):
                self.note_fixes = json.load(open(extra, encoding='utf-8'))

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

    @property
    def own_notes(self):
        """UBS has the textual notes in this language, so we did not translate them."""
        return bool(self.set.get('textual'))

    def notes(self, notes):
        """{note id: note} from UBS's textual notes in this language, with notes.json applied.

        notes.json has {'01234 remark': 'whole text'} for text UBS leaves out, or [[old, new], ...] to mend it.
        The parts are remark, suggestion, and literal 1, literal 2 ... Stops if a correction no longer fits."""
        out = {n['id']: n for n, _ in notes}
        for key, fix in self.note_fixes.items():
            i, part, *number = key.split(' ')
            holder = out[i]['readings'][int(number[0]) - 1] if number else out[i]
            if isinstance(fix, str):
                if holder[part]:
                    raise SystemExit(f'notes.json: UBS now has text for {key}')
                holder[part] = fix
                continue
            for old, new in fix:
                if old not in holder[part]:
                    raise SystemExit(f'notes.json: {key} no longer contains {old!r}')
                holder[part] = holder[part].replace(old, new)
        for n in out.values():
            for holder, part in [(n, 'remark'), (n, 'suggestion'), *((r, 'literal') for r in n['readings'])]:
                holder[part] = ' '.join(re.sub(r'\\\+?[a-z]+(?:\*|\s)?', '', holder[part]).split())    # \heb ... \heb* around Hebrew
        return out

    def typography(self, text):
        """French puts a space inside « » and before : ; ! ? Other languages are left alone."""
        if self.set.get('typography') != 'french':
            return text
        out = []
        for part in re.split(r'(<span (?:lang="(?:he|el)|dir="auto")[^>]*>.*?</span>|<[^>]*>|\]\([^)]*\)|https?://[^\s)]+)', text):
            if not re.match(r'<|\]\(|https?:', part):
                part = re.sub(r'“\s*', '«\u00a0', re.sub(r'\s*”', '\u00a0»', part))
                part = re.sub(r'(?<=[^\s:;!?(&])(?<!&lt)(?<!&gt)(?<!&amp)[ \u00a0]*([:;!?]+)(?=[\s)*»\u00a0]|$)', '\u00a0\\1', part)
                if out:                                     # right after a link or a Hebrew or Greek word
                    part = re.sub(r'^ ?([:;!?]+)(?=\s|$)', '\u00a0\\1', part)
            out.append(part)
        return ''.join(out)

    def translate(self, data, articles, label, notes=()):
        """Replace the English UBS text in the output of build(). label turns a verse into its name;
        notes are UBS's own textual notes in this language, if it has them."""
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
        own = self.notes(notes)
        for d in data.values():
            d['articles'] = {i: articles[i]['title'] for i in d['articles']}
            for kind, fields in (('textual', ['remark']), ('images', ['title', 'description']), ('routes', ['title', 'description'])):
                for x in d[kind].values():
                    if id(x) in done:
                        continue
                    done.add(id(x))
                    if kind == 'textual' and self.own_notes:
                        self.own_note(x, own[x['id']])
                        continue
                    for f in fields:
                        x[f] = say(x[f])
                    if kind == 'textual':
                        if not x['suggestion'].startswith('See Remark'):
                            x['suggestion'] = say(x['suggestion'])
                        for r in x['readings']:
                            r['literal'] = say(r['literal'])
                            if NOTE.search(r['hebrew']):     # an editor's remark in English or French
                                r['hebrew'] = self.text(r['hebrew'])

    def own_note(self, note, ours):
        """Put UBS's own wording in a note. English still decides what the note has."""
        for holder, source, part in [(note, ours, 'remark'), (note, ours, 'suggestion'),
                                     *((r, o, 'literal') for r, o in zip(note['readings'], ours['readings'], strict=True))]:
            if part == 'suggestion' and holder[part].startswith('See Remark'):
                continue
            if holder[part] and not source[part]:
                self.missing[f'{note["id"]} {part}: {holder[part]}'] = 'note'
            holder[part] = source[part]
        for r in note['readings']:
            if NOTE.search(r['hebrew']):
                r['hebrew'] = self.text(r['hebrew'])

    def check(self):
        if self.missing:
            for s, kind in self.missing.items():
                print(f'Not translated ({kind}): {s}')
            raise SystemExit(f'{len(self.missing)} texts are not in translations/{self.code}. Add them and build again.')
