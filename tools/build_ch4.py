"""Build Chapter 4 ("This weekend"), the verb bank, and the audio manifest.

Run from the project root:  python3 tools/build_ch4.py
Then generate audio:          .venv/bin/python tools/gen_audio.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import P, PERSONS, concat, write_json, save_manifest, reset_voices, sync_word_list, ROOT  # noqa: E402
from verbs import build_verbs  # noqa: E402

WORDS = json.load(open(os.path.join(ROOT, 'data', 'words.json')))
KNOWN_LETTERS = ['ا', 'آ', 'ب', 'پ', 'ت', 'ث', 'ن', 'ی', 'د', 'ر', 'و',      # Chapter 1
                 'ز', 'ذ', 'ژ', 'ج', 'چ', 'ح', 'خ', 'س', 'ش', 'م',           # Chapter 2
                 'ص', 'ض', 'ط', 'ظ', 'ع', 'غ', 'ف', 'ق', 'ک', 'گ']           # Chapter 3


def wid(fa):
    """Id of a word Sam already has, looked up by its Persian spelling."""
    for key in ('persian_spoken', 'persian_written'):
        for w in WORDS:
            if w.get(key) == fa:
                return w['id']
    raise KeyError(fa)


def word(id_, fa, tr, en, w=None, wtr=None, root=None, ex=None, new=True):
    d = {'id': id_, 'isNew': new, **P(fa, tr, en, w=w, wtr=wtr)}
    if root:
        d['root'] = root
    if ex:
        d['example'] = ex
    return d


def review(fa, tr, en, w=None, wtr=None):
    return word(wid(fa), fa, tr, en, w=w, wtr=wtr, new=False)


def scene(lines):
    """lines: (speaker, fa, tr, en). Mass = Dilara, Sam = Farid."""
    out = []
    for spk, fa, tr, en in lines:
        item = P(fa, tr, en, v={'Mass': 'd', 'Sam': 'f'}.get(spk, 'd'))
        if spk:
            item['speaker'] = spk
        out.append(item)
    return out, concat([l['audio'] for l in out], gap=0.6)


def pair(a, b, contrast, rate=None):
    return {'a': P(*a, both=True, rate=rate), 'b': P(*b, both=True, rate=rate), 'contrast': contrast}


def conj(verb, variant, tense, person):
    return {'type': 'conj', 'verb': verb, 'variant': variant, 'tense': tense, 'person': person}


def opt(fa, tr, en=None):
    return P(fa, tr, en, audio=False)


def read_q(fa, answer, others, explain=None):
    q = {'type': 'read', 'item': P(fa, answer), 'options': [answer] + others, 'answer': 0}
    if explain:
        q['explain'] = explain
    return q


def mc(prompt, options, explain=None, item=None):
    """options: English strings, or (fa, tr) tuples. The first is the right answer."""
    q = {'type': 'mc', 'prompt': prompt, 'options': [o if isinstance(o, str) else opt(*o) for o in options], 'answer': 0}
    if explain:
        q['explain'] = explain
    if item:
        q['item'] = item
    return q


def listen_q(fa, tr, en, others):
    return {'type': 'listen', 'item': P(fa, tr, en), 'options': [en] + others, 'answer': 0}


def type_q(fa, tr, en):
    return {'type': 'type', 'item': P(fa, tr, en), 'prompt': 'Type what you hear, in English letters.'}


def build_q(en, tiles):
    return {'type': 'build', 'en': en, 'tiles': [opt(*t) for t in tiles]}


def letter(ch, name, sound, forms, connects, tip, examples):
    return {'ch': ch, 'name': name, 'sound': sound, 'forms': forms, 'connects': connects, 'tip': tip,
            'examples': [P(*e) for e in examples]}


JOINS = lambda ch: {'initial': ch + 'ـ', 'medial': 'ـ' + ch + 'ـ', 'final': 'ـ' + ch, 'isolated': ch}  # noqa: E731


# ── Words ──────────────────────────────────────────────────
NEW = [
    # Day 1: plans
    word(1056, 'آخرِ هفته', 'ākhar-e hafte', 'the weekend', root='ākhar (end) + -e (of) + hafte (week): the end of the week. In Iran that’s Thursday and Friday; in your house, Saturday and Sunday.',
         ex=P('آخرِ هفته چی کار کنیم؟', 'ākhar-e hafte chi kār konim?', 'What should we do this weekend?')),
    word(1057, 'بریم!', 'berim!', 'let’s go!; shall we go?', w='برویم', wtr='beravim',
         root='The subjunctive of raftan for “we,” and the most useful form in the language. Said flat, it’s “let’s go!” With a rising voice, it’s “shall we go?”',
         ex=P('بریم خونه.', 'berim khune.', 'Let’s go home.')),
    word(1058, 'حالشو ندارم', 'hālesho nadāram', 'I don’t feel like it',
         root='hāl (state, energy) + -esh (its) + -o (object marker) + nadāram (I don’t have): I don’t have the energy for it. The same hāl as in hālet chetore.',
         ex=P('امروز حالشو ندارم.', 'emruz hālesho nadāram.', 'I don’t feel like it today.')),
    word(1059, 'منم', 'manam', 'me too; I also', root='man (I) + ham (also), squeezed together. Manam hamintor is “me too” at full length.',
         ex=P('منم می‌خوام بیام.', 'manam mikhām biyām.', 'I want to come too.')),
    # Day 2: who's driving?
    word(1060, 'نوبت', 'nowbat', 'turn (as in “your turn”)', root='Nowbat-e kie? (whose turn is it?) is the question that ends every argument in the back seat.',
         ex=P('نوبتِ توئه.', 'nowbat-e to-e.', 'It’s your turn.')),
    word(1061, 'جاده', 'jādde', 'road, highway (between towns)', ex=P('جاده شلوغه.', 'jādde sholughe.', 'The road is busy.')),
    word(1062, 'بنزین', 'benzin', 'gas, gasoline', root='From French benzine. You don’t buy gas in Persian, you strike it: benzin zadan.',
         ex=P('باید بنزین بزنیم.', 'bāyad benzin bezanim.', 'We have to get gas.')),
    word(1063, 'کمربند', 'kamarband', 'belt; seatbelt', root='kamar (waist) + band (tie, from bastan, to tie): the waist-tie. Kamarbandet ro beband! Put on your seatbelt!',
         ex=P('کمربندتو ببند!', 'kamarbandeto beband!', 'Put on your seatbelt!')),
    # Day 3: what should I wear?
    word(1064, 'لباس', 'lebās', 'clothes; a dress', root='From Arabic. A dress is just lebās; lebās-e khāb (sleep clothes) is pajamas.',
         ex=P('لباست قشنگه.', 'lebāset ghashange.', 'Your dress is pretty.')),
    word(1065, 'رسمی', 'rasmi', 'formal', root='rasm (custom, tradition) + -i: by custom. The opposite of khodemuni, “among ourselves,” casual.',
         ex=P('خیلی رسمیه.', 'kheyli rasmie.', 'It’s very formal.')),
    word(1066, 'ساده', 'sāde', 'simple, plain', ex=P('یه چیزِ ساده بپوش.', 'ye chiz-e sāde bepush.', 'Wear something simple.')),
    word(1067, 'دمِ در', 'dam-e dar', 'by the door, at the door', root='dam (edge, breath) + dar (door). The same dam as in Khayyam’s dami, a moment: the very edge.',
         ex=P('کفشات دمِ دره.', 'kafshāt dam-e dare.', 'Your shoes are by the door.')),
    # Day 4: the story
    word(1068, 'همون', 'hamun', 'that same one; the very', w='همان', wtr='hamān', root='ham (same) + un (that): that-same. Ān → un one more time.',
         ex=P('همون رستوران', 'hamun resturān', 'that same restaurant')),
    word(1069, 'هیچی', 'hichi', 'nothing', root='hich (none) + -i (a thing). Like hichvaght (never), it pairs with a negative verb: hichi nemidunam, I know nothing.',
         ex=P('هیچی نگفتم!', 'hichi nagoftam!', 'I didn’t say anything!')),
    word(1070, 'خب که چی؟', 'khob ke chi?', 'so what?', root='khob (well) + ke (that) + chi (what): well, that what? Shrug while you say it.',
         ex=P('دیر اومد. خب که چی؟', 'dir umad. khob ke chi?', 'He came late. So what?')),
    word(1071, 'جاسوس', 'jāsus', 'a spy', ex=P('تو جاسوسی!', 'to jāsusi!', 'You’re a spy!')),
]

REVIEW = [
    review('کوه', 'kuh', 'mountain'),
    review('هوا', 'havā', 'weather; air'),
    review('سینما', 'sinemā', 'the movies'),
    review('باید', 'bāyad', 'must, have to'),
    review('شاید', 'shāyad', 'maybe'),
    review('شلوغ', 'sholugh', 'busy, crowded'),
    review('راه افتادن', 'rāh oftādan', 'to set off'),
    review('قرمز', 'ghermez', 'red'),
    review('شلوار', 'shalvār', 'pants'),
    review('کفش', 'kafsh', 'shoe'),
    review('امشب', 'emshab', 'tonight'),
    review('رستوران', 'resturān', 'restaurant'),
    review('بالکن', 'bālkon', 'balcony'),
    review('برنامه', 'barnāme', 'plan; program'),
]
RID = {r['tr']: r['id'] for r in REVIEW}
NID = {w['tr']: w['id'] for w in NEW}


def ids(*trs):
    return [NID[t] for t in trs]


# ── Letters ────────────────────────────────────────────────
L_LAM = letter('ل', 'lām', 'l', JOINS('ل'), True,
               'A tall stroke with a curved tail, like a long J written backward. When lām meets alef they fuse into one shape, لا (lā), the only ligature you have to know.',
               [('سلام', 'salām', 'hello'), ('خیلی', 'kheyli', 'very'), ('لباس', 'lebās', 'clothes'), ('گل', 'gol', 'flower')])
L_HE = letter('ه', 'he (he-ye do-cheshm)', 'h; at the end of a word, often the vowel e', {'initial': 'هـ', 'medial': 'ـهـ', 'final': 'ـه', 'isolated': 'ه'}, True,
              'The shape-shifter. Alone it’s a small round loop; at the start of a word it’s a loop with a hook; in the middle it opens into two eyes, which is why Iranians call it he-ye do-cheshm, “two-eyed he.” At the end of a word it usually isn’t h at all but the vowel e: خونه is khune, خسته is khaste.',
              [('هفته', 'hafte', 'week'), ('خونه', 'khune', 'home'), ('معصومه', 'ma’sume', 'Massoumeh'), ('ماه', 'māh', 'month; moon')])
L_HAMZE = letter('ء', 'hamze', 'the glottal stop (’), like ع', {'isolated': 'ء'}, False,
                 'A small hook, written alone at the end of a few Arabic words. It’s the same catch as ع. Most of the time it doesn’t stand on the line but sits on a seat, the next card.',
                 [('شیء', 'shey’', 'a thing (formal)'), ('جزء', 'joz’', 'a part')])
L_HAMZE_YE = letter('ئ', 'hamze on a seat', 'the glottal stop (’) in the middle of a word', JOINS('ئ'), True,
                    'Hamze sitting on a ye with no dots. It marks a catch between two vowels, mostly in Arabic loans. In quick speech the catch often disappears: mas’ale is said masale.',
                    [('رئیس', 'ra’is', 'boss'), ('مسئله', 'mas’ale', 'a problem, an issue')])
LETTERS = ['ل', 'ه', 'ء', 'ئ']


# ── Days ───────────────────────────────────────────────────
SUBJ_INTRO = ('<b>The subjunctive.</b> English hides it (“I want <i>to go</i>,” “I have <i>to go</i>”), but Persian conjugates it for every person. It’s the second verb after <b>mikhām</b> (I want), <b>bāyad</b> (must), <b>shāyad</b> (maybe), and <b>mitunam</b> (I can): '
              '<b>mikhām beram</b>, I want to go; <b>bāyad beram</b>, I have to go. To make it, swap the mi- of the present for <b>be-</b>: miram → <b>beram</b>, mikhoram → <b>bokhoram</b> (be- turns to bo- before an o, as in the commands), mikonam → <b>bokonam</b>. '
              'In fact you already know it: the command boro is just the subjunctive for “you,” and <b>berim!</b>, the subjunctive for “we,” means “let’s go!” Compounds of kardan and shodan drop the be-: sabr konam, bidār sham. The negative uses na-: naram, nakonam. '
              'It’s now the third column in every verb table.')


def day1():
    lines, full = scene([
        ('Mass', 'آخرِ هفته چی کار کنیم؟', 'ākhar-e hafte chi kār konim?', 'What should we do this weekend?'),
        ('Sam', 'می‌خوام برم کوه.', 'mikhām beram kuh.', 'I want to go to the mountains.'),
        ('Mass', 'کوه؟ هوا خیلی سرده!', 'kuh? havā kheyli sarde!', 'The mountains? It’s really cold out!'),
        ('Sam', 'پس بریم سینما.', 'pas berim sinemā.', 'Then let’s go to the movies.'),
        ('Mass', 'باشه. ولی اول باید بریم خرید.', 'bāshe. vali avval bāyad berim kharid.', 'Okay. But first we have to go shopping.'),
        ('Sam', 'حالشو ندارم…', 'hālesho nadāram…', 'I don’t feel like it…'),
        ('Mass', 'باید بیای! یکشنبه می‌خوام خونه بمونم.', 'bāyad biyāy! yekshanbe mikhām khune bemunam.', 'You have to come! On Sunday I want to stay home.'),
        ('Sam', 'منم!', 'manam!', 'Me too!'),
    ])
    return {
        'number': 1,
        'title': P('آخرِ هفته چی کار کنیم؟', 'ākhar-e hafte chi kār konim?', 'What should we do this weekend?'),
        'subtitle': 'The subjunctive: I want to go, I have to go, let’s go',
        'objective': 'Make weekend plans, build the subjunctive of any verb, hear mi- against be-, and read ل, including سلام.',
        'newWordIds': ids('ākhar-e hafte', 'berim!', 'hālesho nadāram', 'manam'),
        'reviewWordIds': [RID['kuh'], RID['havā'], RID['sinemā'], RID['bāyad']],
        'steps': [
            {'type': 'warmup', 'title': 'Warm-up: what do you remember?', 'minutes': 2, 'count': 6,
             'instruction': 'New chapter. Last week’s past tense comes back first.'},
            {'type': 'listen', 'title': 'Listen first', 'minutes': 3, 'audio': full,
             'instruction': 'Thursday night. What are we doing this weekend? Play it twice before you look. The English is hidden: tap a line to reveal it.',
             'lines': lines},
            {'type': 'words', 'title': 'New words', 'minutes': 4,
             'instruction': 'Four words for making plans, and for getting out of them.'},
            {'type': 'verbs', 'title': 'Verb lab: the subjunctive', 'minutes': 9, 'verbs': ['raftan', 'kardan'],
             'intro': SUBJ_INTRO,
             'quiz': [conj('raftan', 'raftan', 'subjunctive', 0), conj('raftan', 'raftan', 'subjunctive', 3), conj('kardan', 'kardan', 'subjunctive', 0),
                      conj('kardan', 'sabr_kardan', 'subjunctive', 1), conj('raftan', 'raftan', 'neg_subjunctive', 0), conj('khordan', 'khordan', 'subjunctive', 3),
                      mc('“I want to go” is…', [('می‌خوام برم', 'mikhām beram'), ('می‌خوام می‌رم', 'mikhām miram'), ('می‌خوام رفتم', 'mikhām raftam'), ('برم می‌خوام', 'beram mikhām')],
                         explain='After mikhām, the second verb goes in the subjunctive: beram.'),
                      mc('“We have to go shopping” is…', [('باید بریم خرید', 'bāyad berim kharid'), ('باید می‌ریم خرید', 'bāyad mirim kharid'), ('باید رفتیم خرید', 'bāyad raftim kharid'), ('بریم باید خرید', 'berim bāyad kharid')],
                         explain='bāyad never changes. The verb after it carries the person: bāyad berim.')]},
            {'type': 'ear', 'title': 'Ear gym: mi- or be-?', 'minutes': 3,
             'instruction': 'From now on the difference between “I go” and “(that) I go” is the first syllable: mi- or be-. In fast speech it’s the whole difference between a fact and a wish. Listen for the opening.',
             'pairs': [pair(('می‌رم', 'miram', 'I go'), ('برم', 'beram', '(that) I go'), 'mi- / be-'),
                       pair(('می‌خورم', 'mikhoram', 'I eat'), ('بخورم', 'bokhoram', '(that) I eat'), 'mi- / bo-'),
                       pair(('میام', 'miyām', 'I come'), ('بیام', 'biyām', '(that) I come'), 'mi- / bi-')],
             'rounds': 6},
            {'type': 'script', 'title': 'Reading: ل', 'minutes': 6, 'letters': [L_LAM],
             'intro': 'Two letters left, and today’s is lām (ل), the l. It’s tall like alef but curls into a tail, and it joins on both sides. Watch for one fusion: lām followed by alef is written لا, not لـا. With lām you can finally write the first word you ever learned: سلام.',
             'readIt': [read_q('سلام', 'salām', ['sām', 'salāmat', 'sobh']), read_q('خیلی', 'kheyli', ['khali', 'khub', 'khāli']),
                        read_q('لباس', 'lebās', ['bālā', 'lab', 'labās']), read_q('بلند شو', 'boland sho', ['bidār sho', 'beshin', 'bolandi'])],
             'aside': 'سلام (salām) comes from the same Semitic root as Hebrew shalom: peace. Every Persian conversation opens with a wish for peace.'},
            {'type': 'shadow', 'title': 'Shadow the scene', 'minutes': 3,
             'instruction': 'Plans are full of be-: beram, berim, biyāy, bemunam. Hit the be- cleanly, with the beat on it: BE-ram, BE-rim.',
             'lines': [lines[1], lines[3], lines[4], lines[6]]},
            {'type': 'check', 'title': 'Day 1 check', 'minutes': 4, 'questions': [
                listen_q('می‌خوام برم کوه', 'mikhām beram kuh', 'I want to go to the mountains.', ['I went to the mountains.', 'I’m going to the mountains.', 'I have to go to the mountains.']),
                conj('raftan', 'raftan', 'subjunctive', 3),
                conj('kardan', 'kardan', 'subjunctive', 0),
                mc('Mass wants to go shopping. You don’t feel like it. What do you say?',
                   [('حالشو ندارم.', 'hālesho nadāram.'), ('منم!', 'manam!'), ('بریم!', 'berim!'), ('باید بریم.', 'bāyad berim.')]),
                mc('What does this mean?', ['Let’s go home.', 'We went home.', 'We’re going home.', 'We have to go home.'], item=P('بریم خونه.', 'berim khune.')),
                type_q('منم', 'manam', 'me too'),
                read_q('سلام', 'salām', ['sām', 'salāmat', 'sobh']),
                build_q('I want to stay home.', [('می‌خوام', 'mikhām'), ('خونه', 'khune'), ('بمونم', 'bemunam')]),
            ]},
            {'type': 'notebook', 'title': 'In your notebook', 'minutes': 10, 'print': True, 'tasks': [
                'Write ل five times in all its shapes, then لا five times. Write سلام, خیلی, لباس, and گل with phonetics and meaning.',
                'Make a page called “The subjunctive.” Write the rule (mi- → be-), then beram, bokonam, bokhoram, and biyām for all six persons.',
                'Write five true wishes in phonetics: mikhām beram…, mikhām bokhoram…, bāyad…',
                'Write your plan for this weekend in phonetics: shanbe bāyad…, yekshanbe mikhām…',
            ]},
            {'type': 'talk', 'title': 'Talk with Mass', 'topic': 'Weekend plans', 'openers': [
                P('آخرِ هفته چی کار کنیم؟', 'ākhar-e hafte chi kār konim?', 'What should we do this weekend?'),
                P('کجا می‌خوای بری؟', 'kojā mikhāy beri?', 'Where do you want to go?'),
                P('بریم سینما؟', 'berim sinemā?', 'Shall we go to the movies?'),
             ], 'practice': [opt('می‌خوام برم', 'mikhām beram'), opt('باید برم', 'bāyad beram'), opt('بریم!', 'berim!'), opt('منم', 'manam'), opt('حالشو ندارم', 'hālesho nadāram')],
             'massNote': 'Sam is learning the subjunctive (mikhām beram, bāyad beram). Plan the weekend with him in Farsi, and say no to his first idea so he has to make another.'},
            {'type': 'teach', 'title': 'Teach the girls: berim!',
             'game': 'Make “let’s” the household word for transitions. Every time you move the girls somewhere, say it in Persian first: berim pārk!, berim māshin!, berim bekhābim! (that one gets a groan). Let them call the next move.',
             'items': [P('بریم!', 'berim!', 'Let’s go!'), P('بریم پارک!', 'berim pārk!', 'Let’s go to the park!'),
                       P('بازی کنیم!', 'bāzi konim!', 'Let’s play!'), P('شام بخوریم!', 'shām bokhorim!', 'Let’s eat dinner!'),
                       P('بریم بخوابیم!', 'berim bekhābim!', 'Let’s go to sleep!')]},
        ],
    }


def day2():
    lines, full = scene([
        ('Sam', 'فردا نوبتِ کیه برونه؟', 'fardā nowbat-e kie berune?', 'Whose turn is it to drive tomorrow?'),
        ('Mass', 'نوبتِ توئه. من خسته‌ام.', 'nowbat-e to-e. man khaste-am.', 'It’s your turn. I’m tired.'),
        ('Sam', 'باشه. ساعت چند باید راه بیفتیم؟', 'bāshe. sā’at chand bāyad rāh biyoftim?', 'Okay. What time do we have to leave?'),
        ('Mass', 'ساعتِ نه. جاده شلوغه.', 'sā’at-e noh. jādde sholughe.', 'At nine. The road is busy.'),
        ('Sam', 'بنزین داریم؟', 'benzin dārim?', 'Do we have gas?'),
        ('Mass', 'نه. باید بنزین بزنیم.', 'na. bāyad benzin bezanim.', 'No. We have to get gas.'),
        ('Sam', 'بچه‌ها، کمربندتونو ببندین!', 'bachchehā, kamarbandetuno bebandin!', 'Kids, put on your seatbelts!'),
        ('Mass', 'هنوز تو خونه‌ایم!', 'hanuz tu khune-im!', 'We’re still in the house!'),
    ])
    h_pairs = [pair(('هست', 'hast', 'there is'), ('است', 'ast', 'is (written)'), 'h / none'),
               pair(('ماه', 'māh', 'month; moon'), ('ما', 'mā', 'we'), 'h / none'),
               pair(('راه', 'rāh', 'road, way'), ('را', 'rā', 'the object marker (written)'), 'h / none')]
    return {
        'number': 2,
        'title': P('کی می‌رونه؟', 'ki mirune?', 'Who’s driving?'),
        'subtitle': 'Drive and stay, and bāyad: what has to happen',
        'objective': 'Plan a drive, use bāyad and nabāyad with the subjunctive, hear h at the end of a word, and read ه, including معصومه.',
        'newWordIds': ids('nowbat', 'jādde', 'benzin', 'kamarband'),
        'reviewWordIds': [RID['sholugh'], RID['rāh oftādan']],
        'steps': [
            {'type': 'warmup', 'title': 'Warm-up: what do you remember?', 'minutes': 2, 'count': 6, 'instruction': 'Yesterday’s plans and some old friends.'},
            {'type': 'listen', 'title': 'Listen first', 'minutes': 3, 'audio': full,
             'instruction': 'Friday night, planning a Saturday drive. Listen twice, then tap lines for the English.', 'lines': lines},
            {'type': 'words', 'title': 'New words', 'minutes': 3, 'instruction': 'Four words for the car. Kamarband is a little machine of a word.'},
            {'type': 'verbs', 'title': 'Verb lab: drive and stay', 'minutes': 8, 'verbs': ['rundan', 'mundan'],
             'intro': 'Two verbs that run on the ān → un rule: written rāndan and māndan, spoken <b>rundan</b> (drive) and <b>mundan</b> (stay). Both are regular apart from that. Today’s helper is <b>bāyad</b>, must. It never changes for the person; the subjunctive after it does: <b>bāyad berunam</b> (I have to drive), <b>bāyad berune</b> (he has to drive). Its negative, <b>nabāyad</b>, means “must not”: nabāyad bemunim, we mustn’t stay. For “don’t have to,” Persian says lāzem nist: it isn’t necessary.',
             'quiz': [conj('rundan', 'rundan', 'present', 2), conj('rundan', 'rundan', 'subjunctive', 1), conj('mundan', 'mundan', 'subjunctive', 3),
                      conj('mundan', 'mundan', 'imperative', 0), conj('rundan', 'rundan', 'past', 0), conj('mundan', 'mundan', 'neg_subjunctive', 0),
                      mc('“You have to drive” (to Mass) is…', [('باید برونی', 'bāyad beruni'), ('باید می‌رونی', 'bāyad miruni'), ('بایدی برونی', 'bāyadi beruni'), ('باید روندی', 'bāyad rundi')],
                         explain='bāyad stays the same; the subjunctive carries “you”: beruni.'),
                      mc('“We mustn’t stay” is…', [('نباید بمونیم', 'nabāyad bemunim'), ('باید نمونیم', 'bāyad namunim'), ('نمی‌مونیم', 'nemimunim'), ('نباید موندیم', 'nabāyad mundim')])]},
            {'type': 'ear', 'title': 'Ear gym: h, or nothing?', 'minutes': 3,
             'instruction': 'With ه arriving today, train your ear for it. At the start of a word h is easy (hast, hafte). At the end it’s a light breath that’s easy to lose: māh (month) against mā (we), rāh (road) against rā. Listen for the breath.',
             'pairs': h_pairs, 'rounds': 6},
            {'type': 'script', 'title': 'Reading: ه', 'minutes': 7, 'letters': [L_HE],
             'intro': 'The second h, and the last letter of the alphabet. It changes shape more than any other letter, so learn its four faces. More important, learn its double life: at the end of a word, ه is usually not h but the vowel e. That’s how Persian writes khune (خونه), khaste (خسته), and hafte (هفته). And it’s how you finally get to write your wife’s name.',
             'readIt': [read_q('معصومه', 'ma’sume', ['ma’sum', 'mahsā', 'māsume']), read_q('خونه', 'khune', ['khun', 'khub', 'khāne']),
                        read_q('هفته', 'hafte', ['haft', 'hamishe', 'hastam']), read_q('خسته نباشی', 'khaste nabāshi', ['khaste-am', 'khosh bāshi', 'khaste nisti']),
                        read_q('حالت چطوره؟', 'hālet chetore?', ['chetori?', 'hālam khube', 'kojāyi?'])],
             'aside': 'Write معصومه for Mass in your best hand. The name means innocent, protected. The ع in the middle is a catch you’ll hear if you listen closely when she says it.'},
            {'type': 'shadow', 'title': 'Shadow the scene', 'minutes': 3,
             'instruction': 'Mass’s last line is pure exasperation. Give it everything.',
             'lines': [lines[0], lines[2], lines[5], lines[7]]},
            {'type': 'check', 'title': 'Day 2 check', 'minutes': 4, 'questions': [
                listen_q('باید بنزین بزنیم', 'bāyad benzin bezanim', 'We have to get gas.', ['We got gas.', 'We don’t have gas.', 'Let’s get gas.']),
                conj('rundan', 'rundan', 'subjunctive', 1),
                conj('mundan', 'mundan', 'subjunctive', 3),
                mc('Whose turn is it? Ask.', [('نوبتِ کیه؟', 'nowbat-e kie?'), ('کی می‌رونه؟', 'ki mirune?'), ('کیه؟', 'kie?'), ('نوبت داری؟', 'nowbat dāri?')]),
                mc('What does Sam tell the kids?', ['Put on your seatbelts!', 'Get in the car!', 'We have to get gas!', 'The road is busy!'], item=P('کمربندتونو ببندین!', 'kamarbandetuno bebandin!')),
                type_q('جاده', 'jādde', 'road'),
                read_q('معصومه', 'ma’sume', ['ma’sum', 'mahsā', 'māsume']),
                build_q('You have to drive.', [('تو', 'to'), ('باید', 'bāyad'), ('برونی', 'beruni')]),
            ]},
            {'type': 'notebook', 'title': 'In your notebook', 'minutes': 10, 'print': True, 'tasks': [
                'Write ه in all four shapes, five times each. Under the final shape, write: “usually e.”',
                'Write معصومه slowly, three times. Then write خونه, هفته, and خسته نباشی with phonetics and meaning.',
                'Write a car-trip list in phonetics: bāyad benzin bezanim, bāyad zud rāh biyoftim… Add two nabāyad sentences.',
                'Add rundan and mundan to “Verbs I own,” with the written forms (rāndan, māndan) beside them.',
            ]},
            {'type': 'talk', 'title': 'Talk with Mass', 'topic': 'Who’s driving?', 'openers': [
                P('فردا کی می‌رونه؟', 'fardā ki mirune?', 'Who’s driving tomorrow?'),
                P('ساعت چند باید راه بیفتیم؟', 'sā’at chand bāyad rāh biyoftim?', 'What time do we have to leave?'),
                P('چی باید بخریم؟', 'chi bāyad bekharim?', 'What do we have to buy?'),
             ], 'practice': [opt('باید', 'bāyad'), opt('نباید', 'nabāyad'), opt('برونم', 'berunam'), opt('بمونیم', 'bemunim'), opt('نوبتِ توئه', 'nowbat-e to-e')],
             'massNote': 'Sam has learned bāyad and nabāyad. Make a list of what has to happen this weekend, in Farsi, and argue about whose turn it is.'},
        ],
    }


def day3():
    lines, full = scene([
        ('Mass', 'امشب چی بپوشم؟', 'emshab chi bepusham?', 'What should I wear tonight?'),
        ('Sam', 'اون لباسِ قرمزه رو بپوش.', 'un lebās-e ghermeze ro bepush.', 'Wear the red dress.'),
        ('Mass', 'نه، اون خیلی رسمیه.', 'na, un kheyli rasmie.', 'No, that’s too formal.'),
        ('Sam', 'پس یه چیزِ ساده بپوش. شاید شلوار جین؟', 'pas ye chiz-e sāde bepush. shāyad shalvār jin?', 'Then wear something simple. Maybe jeans?'),
        ('Mass', 'بذار فکر کنم… کفشامو کجا گذاشتم؟', 'bezār fekr konam… kafshāmo kojā gozāshtam?', 'Let me think… where did I put my shoes?'),
        ('Sam', 'دمِ در. زود باش، دیر می‌شه!', 'dam-e dar. zud bāsh, dir mishe!', 'By the door. Hurry up, we’ll be late!'),
        ('Mass', 'تو همیشه عجله داری!', 'to hamishe ajale dāri!', 'You’re always in a hurry!'),
    ])
    rules = [
        {'name': 'the subjunctive shrinks too', 'text': 'Everything you learned about spoken verbs carries over: -avam drops to -am, h drops out, ān turns to un.',
         'examples': [
             (P('می‌خواهم بروم', 'mikhāham beravam', 'I want to go (written)', v='d'), P('می‌خوام برم', 'mikhām beram', 'I want to go (spoken)', v='d')),
             (P('باید بیایی', 'bāyad biyāyi', 'you have to come (written)', v='f'), P('باید بیای', 'bāyad biyāy', 'you have to come (spoken)', v='f')),
             (P('برویم', 'beravim', 'let’s go (written)', v='d'), P('بریم', 'berim', 'let’s go (spoken)', v='d')),
             (P('نمی‌توانم بمانم', 'nemitavānam bemānam', 'I can’t stay (written)', v='f'), P('نمی‌تونم بمونم', 'nemitunam bemunam', 'I can’t stay (spoken)', v='f'))]},
        {'name': 'bezār: let me', 'text': 'The command of gozāshtan loses its middle: begozār becomes bezār. Followed by a subjunctive, it means “let me…”',
         'examples': [
             (P('بگذار ببینم', 'begozār bebinam', 'let me see (written)', v='d'), P('بذار ببینم', 'bezār bebinam', 'let me see (spoken)', v='d')),
             (P('بگذار فکر کنم', 'begozār fekr konam', 'let me think (written)', v='f'), P('بذار فکر کنم', 'bezār fekr konam', 'let me think (spoken)', v='f'))]},
    ]
    return {
        'number': 3,
        'title': P('چی بپوشم؟', 'chi bepusham?', 'What should I wear?'),
        'subtitle': 'Wear and put: should I…?, let me…, maybe…',
        'objective': 'Ask “what should I…?”, say “let me…” and “maybe…”, hear the plans contract in speech, and read hamze: all 32 letters.',
        'newWordIds': ids('lebās', 'rasmi', 'sāde', 'dam-e dar'),
        'reviewWordIds': [RID['ghermez'], RID['shalvār'], RID['kafsh'], RID['emshab']],
        'steps': [
            {'type': 'warmup', 'title': 'Warm-up: what do you remember?', 'minutes': 2, 'count': 6, 'instruction': 'Retrieval first, always.'},
            {'type': 'listen', 'title': 'Listen first', 'minutes': 3, 'audio': full,
             'instruction': 'Saturday night, getting ready to go out. Listen twice before reading.', 'lines': lines},
            {'type': 'words', 'title': 'New words', 'minutes': 3, 'instruction': 'Four words for getting dressed and out the door.'},
            {'type': 'verbs', 'title': 'Verb lab: wear and put (or let)', 'minutes': 8, 'verbs': ['pushidan', 'gozashtan'],
             'intro': 'The subjunctive on its own, with a rising voice, asks “should I?”: <b>chi bepusham?</b> what should I wear? <b>kojā beram?</b> where should I go? After <b>shāyad</b> (maybe) it’s the same form: shāyad biyād, maybe he’ll come. <b>pushidan</b> (wear) is regular. <b>gozāshtan</b> means put, and in its command, let: <b>bezār ru miz</b> (put it on the table), <b>bezār bebinam</b> (let me see). Spoken Tehrani drops the go- of the present stem: written migozāram, Mass says mizāram.',
             'quiz': [conj('pushidan', 'pushidan', 'subjunctive', 0), conj('pushidan', 'pushidan', 'imperative', 0), conj('gozashtan', 'gozashtan', 'past', 0),
                      conj('gozashtan', 'gozashtan', 'present', 2), conj('gozashtan', 'gozashtan', 'imperative', 0), conj('pushidan', 'pushidan', 'past', 2),
                      mc('“Maybe he’ll come” is…', [('شاید بیاد', 'shāyad biyād'), ('شاید میاد', 'shāyad miyād'), ('شاید اومد', 'shāyad umad'), ('بیاد شاید', 'biyād shāyad')],
                         explain='After shāyad, the subjunctive: biyād. (Shāyad umad is “maybe he came.”)'),
                      mc('“Let me see” is…', [('بذار ببینم', 'bezār bebinam'), ('بذار می‌بینم', 'bezār mibinam'), ('ببین بذارم', 'bebin bezāram'), ('بذارم ببینم', 'bezāram bebinam')])]},
            {'type': 'rule', 'title': 'Ear gym: plans, contracted', 'minutes': 4,
             'instruction': 'Plans come out fast, and the textbook forms you might read are a mouthful longer than what Mass says. Train your ear on both.',
             'rules': rules, 'rounds': 6},
            {'type': 'script', 'title': 'Reading: hamze (ء ئ): the alphabet is done', 'minutes': 6, 'letters': [L_HAMZE, L_HAMZE_YE],
             'intro': 'Hamze isn’t usually counted as one of the 32 letters; it’s a mark for the glottal stop, the same catch as ع. It stands alone at the end of a few words (ء), or sits on a seat: most often a ye without dots (ئ). You’ll see it in Arabic loans like رئیس (boss) and مسئله (problem). One more sighting: on a final ه it writes the ezafe, خانهٔ ما (khāne-ye mā, our house). With this card, you have every letter. Count them on the dashboard.',
             'readIt': [read_q('رئیس', 'ra’is', ['rāz', 'rāhat', 'ris']), read_q('مسئله', 'mas’ale', ['masal', 'mesl-e', 'mas’ul']),
                        read_q('دوستت دارم معصومه', 'duset dāram ma’sume', ['dust dāram ma’sume', 'duset nadāram', 'dustam ma’sume'],
                               explain='The script spells dust-et, friend + you; in speech the first t melts away: duset dāram. Every letter in it is yours now. Say it out loud, then go say it to her.')],
             'aside': 'You started this course on November 16 unable to read a word. You now know every letter of the Persian alphabet. What’s left is speed, which comes from reading every day, and the short vowels, which come from knowing the words.'},
            {'type': 'shadow', 'title': 'Shadow the scene', 'minutes': 3,
             'instruction': '“Chi bepusham?” is a real question with a real tune: up on the last syllable. Copy Mass.',
             'lines': [lines[0], lines[3], lines[4], lines[6]]},
            {'type': 'check', 'title': 'Day 3 check', 'minutes': 4, 'questions': [
                listen_q('امشب چی بپوشم؟', 'emshab chi bepusham?', 'What should I wear tonight?', ['What did you wear tonight?', 'What are you wearing tonight?', 'Where should I go tonight?']),
                conj('pushidan', 'pushidan', 'subjunctive', 0),
                conj('gozashtan', 'gozashtan', 'imperative', 0),
                mc('Mass is deciding. She says:', ['Let me think…', 'Let me see…', 'I don’t feel like it…', 'Maybe…'], item=P('بذار فکر کنم…', 'bezār fekr konam…')),
                mc('“Wear something simple” is…', [('یه چیزِ ساده بپوش', 'ye chiz-e sāde bepush'), ('یه چیزِ رسمی بپوش', 'ye chiz-e rasmi bepush'), ('یه چیزِ ساده پوشیدم', 'ye chiz-e sāde pushidam'), ('ساده نپوش', 'sāde napush')]),
                type_q('رسمی', 'rasmi', 'formal'),
                read_q('رئیس', 'ra’is', ['rāz', 'rāhat', 'ris']),
                build_q('Maybe we’ll go to the movies.', [('شاید', 'shāyad'), ('سینما', 'sinemā'), ('بریم', 'berim')]),
            ]},
            {'type': 'notebook', 'title': 'In your notebook', 'minutes': 10, 'print': True, 'tasks': [
                'Write ء and ئ five times each. Write رئیس and مسئله with phonetics and meaning.',
                'Write the whole alphabet from memory, in order, on one page. Date the page. It’s a milestone.',
                'Write five “should I…?” questions in phonetics: chi bepusham?, kojā beram?, chi bokhoram?…',
                'Write three “let me…” sentences and three “maybe…” sentences in phonetics.',
            ]},
            {'type': 'talk', 'title': 'Talk with Mass', 'topic': 'Getting ready', 'openers': [
                P('چی بپوشم؟', 'chi bepusham?', 'What should I wear?'),
                P('کلیدا رو کجا گذاشتی؟', 'kelidā ro kojā gozāshti?', 'Where did you put the keys?'),
                P('شاید دیر برسیم.', 'shāyad dir beresim.', 'Maybe we’ll be late.'),
             ], 'practice': [opt('بپوشم', 'bepusham'), opt('بذار ببینم', 'bezār bebinam'), opt('بذار فکر کنم', 'bezār fekr konam'), opt('شاید', 'shāyad'), opt('دمِ در', 'dam-e dar')],
             'massNote': 'Sam has learned “should I…?” and “let me…”. Next time you’re getting ready to go out, make him help you choose in Farsi.'},
        ],
    }


def day4():
    story, full = scene([
        ('', 'پنج‌شنبه عصره. سام و معصومه تو بالکن‌ان.', 'panjshanbe asre. sām-o ma’sume tu bālkon-an.', 'It’s Thursday afternoon. Sam and Massoumeh are on the balcony.'),
        ('Mass', 'ببین! همسایه و اون خانومه دارن می‌رن.', 'bebin! hamsāye-o un khānume dāran miran.', 'Look! The neighbor and that woman are leaving.'),
        ('Sam', 'کجا می‌خوان برن؟', 'kojā mikhān beran?', 'Where do they want to go?'),
        ('Mass', 'نمی‌دونم. ولی می‌خوام بدونم!', 'nemidunam. vali mikhām bedunam!', 'I don’t know. But I want to know!'),
        ('Sam', 'معصومه، تو جاسوسی!', 'ma’sume, to jāsusi!', 'Massoumeh, you’re a spy!'),
        ('Mass', 'بذار ببینم… کی می‌رونه؟ خانومه!', 'bezār bebinam… ki mirune? khānume!', 'Let me see… who’s driving? The woman!'),
        ('Sam', 'خب که چی؟', 'khob ke chi?', 'So what?'),
        ('Mass', 'هیچی. شاید برن همون رستورانِ ما.', 'hichi. shāyad beran hamun resturān-e mā.', 'Nothing. Maybe they’re going to our restaurant, the same one.'),
        ('Sam', 'نباید دنبالشون بریم!', 'nabāyad donbāleshun berim!', 'We must not follow them!'),
        ('Mass', 'باشه، باشه. ولی باید به مامانش بگم.', 'bāshe, bāshe. vali bāyad be māmānesh begam.', 'Okay, okay. But I have to tell his mother.'),
        ('Sam', 'نه! بیا بریم تو. شام بخوریم.', 'na! biyā berim tu. shām bokhorim.', 'No! Come on, let’s go inside. Let’s eat dinner.'),
    ])
    sepehri = [P('چترها را باید بست', 'chatrhā rā bāyad bast', 'We should close the umbrellas,', v='f'),
               P('زیر باران باید رفت', 'zir-e bārān bāyad raft', 'we should go out under the rain.', v='f')]
    gossip = [P('بذار ببینم!', 'bezār bebinam!', 'Let me see!'), P('می‌خوای بدونی؟', 'mikhāy beduni?', 'Do you want to know?'),
              P('باید بهت بگم…', 'bāyad behet begam…', 'I have to tell you…'), P('نمی‌خوام بگم، ولی…', 'nemikhām begam, vali…', 'I don’t want to say, but…'),
              P('شاید بدونه.', 'shāyad bedune.', 'Maybe she knows.'), P('نباید بفهمه!', 'nabāyad befahme!', 'He mustn’t find out!'),
              P('بریم ببینیم!', 'berim bebinim!', 'Let’s go see!'), P('به کسی نگی!', 'be kasi nagi!', 'Don’t you tell anyone!')]
    return {
        'number': 4,
        'title': P('جاسوس', 'jāsus', 'The spy'),
        'subtitle': 'Story day: come and be in the subjunctive, gossip kit part 4, and Sepehri in the rain',
        'objective': 'Follow the fourth story, plot in the subjunctive, and read two modern lines of Sepehri built on bāyad.',
        'newWordIds': ids('hamun', 'hichi', 'khob ke chi?', 'jāsus'),
        'reviewWordIds': [RID['resturān'], RID['bālkon'], RID['shāyad']],
        'steps': [
            {'type': 'warmup', 'title': 'Warm-up: what do you remember?', 'minutes': 2, 'count': 8, 'instruction': 'Mixed: this week and older words.'},
            {'type': 'story', 'title': 'Story, episode 4: The spy', 'minutes': 6, 'audio': full,
             'instruction': 'The neighbor, his mother, and the pretty young woman from episode 3. Now they’re going out, and Mass has plans of her own. Listen to the whole episode before reading.',
             'lines': story, 'questions': [
                 mc('Who is driving the neighbor’s car?', ['the young woman', 'the neighbor', 'his mother', 'Sam']),
                 mc('What does Mass want?', ['to know where they’re going', 'to go to the movies', 'to drive', 'to stay home']),
                 mc('What does Sam suggest instead?', [('بیا بریم تو. شام بخوریم.', 'biyā berim tu. shām bokhorim.'), ('بریم ببینیم!', 'berim bebinim!'), ('باید به مامانش بگم.', 'bāyad be māmānesh begam.'), ('بذار ببینم.', 'bezār bebinam.')]),
             ]},
            {'type': 'words', 'title': 'New words', 'minutes': 2, 'instruction': 'Four words for a spy and her skeptical husband.'},
            {'type': 'verbs', 'title': 'Verb lab: come and be, in the subjunctive', 'minutes': 8, 'verbs': ['amadan', 'budan'],
             'intro': 'The two subjunctives that don’t follow the be- rule. <b>āmadan</b> (come) takes bi-, like its command biyā: <b>biyām</b>, biyāy, <b>biyād</b>. You heard it on Day 1: bāyad biyāy, you have to come. <b>budan</b> (be) switches to its command stem, <b>bāsh</b>, with no prefix at all: <b>khub bāsham</b>, (that) I be well. Now you can decode the greeting from Chapter 2: <b>khaste nabāshi</b> is the negative subjunctive, “may you not be tired.” Persian blessings are wishes, and wishes take the subjunctive: <b>khosh bāshi</b>, be happy; <b>salāmat bāshi</b>, be well.',
             'quiz': [conj('amadan', 'amadan', 'subjunctive', 1), conj('amadan', 'amadan', 'subjunctive', 2), conj('amadan', 'amadan', 'neg_subjunctive', 0),
                      conj('budan', 'budan_khub', 'subjunctive', 0), conj('budan', 'budan_khaste', 'neg_subjunctive', 1), conj('budan', 'budan_khoshhal', 'subjunctive', 3),
                      mc('“Khaste nabāshi” literally means…', ['may you not be tired', 'you’re not tired', 'don’t get tired', 'I’m not tired'],
                         explain='na- + bāsh + -i: the negative subjunctive, for “you.” A wish.'),
                      mc('“Maybe they’ll come” is…', [('شاید بیان', 'shāyad biyān'), ('شاید میان', 'shāyad miyān'), ('شاید برن', 'shāyad beran'), ('شاید باشن', 'shāyad bāshan')])]},
            {'type': 'gossip', 'title': 'Gossip kit, part 4', 'minutes': 3,
             'intro': 'Parts 1 to 3 were about what happened. Part 4 is about what you’re going to do about it, so it runs on the subjunctive.',
             'phrases': gossip,
             'proverb': P('تا نباشد چیزکی، مردم نگویند چیزها', 'tā nabāshad chizaki, mardom naguyand chizhā', 'Unless there’s a little something, people don’t say big things. (Where there’s smoke, there’s fire.)'),
             'tip': 'The proverb is in the written subjunctive: nabāshad, naguyand. Mass would quote it that way too; proverbs keep their old clothes.'},
            {'type': 'verse', 'title': 'Sepehri in the rain', 'minutes': 4, 'poet': 'Sohrab Sepehri of Kashan, 20th century',
             'lines': sepehri,
             'gloss': [opt('چتر', 'chatr', 'umbrella'), opt('ها', '-hā', 'plural'), opt('را', 'rā', 'object marker (Mass says ro)'), opt('باید', 'bāyad', 'must, should'),
                       opt('بست', 'bast', 'close (short form of bastan)'), opt('زیرِ', 'zir-e', 'under'), opt('باران', 'bārān', 'rain (Mass says bārun)'),
                       opt('رفت', 'raft', 'go (short form of raftan)')],
             'note': 'Sohrab Sepehri (1928–1980) was a painter as well as a poet, and these lines come from his long poem “The Sound of Water’s Footsteps.” Look at the grammar. After bāyad, Mass uses the subjunctive with a person: bāyad berim, we have to go. Written Persian can instead use a short form, the bare past stem, for “one must”: bāyad raft, one must go. Same bāyad, two grammars. Sepehri’s version belongs to no one in particular, which is why it sounds like advice to everyone.'},
            {'type': 'roots', 'title': 'Word stories: -dān, the holder', 'minutes': 3,
             'intro': '-dān means a container: the thing that holds something. In speech, ān → un as always, so the kitchen is full of -duns. (It’s unrelated to dān-, know, from dunestan: two words that happen to look alike.)',
             'items': [
                 {'word': P('نمکدون', 'namakdun', 'saltshaker'), 'parts': [opt('نمک', 'namak', 'salt'), opt('دون', 'dun', 'holder')], 'story': 'The salt holder. Written namakdān.'},
                 {'word': P('قندون', 'ghandun', 'sugar bowl'), 'parts': [opt('قند', 'ghand', 'sugar cube'), opt('دون', 'dun', 'holder')], 'story': 'The sugar-cube holder, on every Iranian tea tray.'},
                 {'word': P('گلدون', 'goldun', 'vase'), 'parts': [opt('گل', 'gol', 'flower'), opt('دون', 'dun', 'holder')], 'story': 'The flower holder. You knew this one from Mango.'},
                 {'word': P('آشغالدونی', 'āshghālduni', 'trash can'), 'parts': [opt('آشغال', 'āshghāl', 'trash'), opt('دون', 'dun', 'holder'), opt('ی', '-i', '')], 'story': 'The trash holder.'},
                 {'word': P('چمدون', 'chamedun', 'suitcase'), 'parts': [opt('جامه', 'jāme', 'clothes (old word)'), opt('دون', 'dun', 'holder')], 'story': 'The clothes holder, worn down from jāme-dān over centuries. Russian borrowed it as chemodan.'},
             ]},
            {'type': 'check', 'title': 'Day 4 check', 'minutes': 4, 'questions': [
                conj('amadan', 'amadan', 'subjunctive', 2),
                conj('budan', 'budan_khaste', 'neg_subjunctive', 1),
                mc('Whisper “He mustn’t find out!”', [('نباید بفهمه!', 'nabāyad befahme!'), ('نفهمید!', 'nafahmid!'), ('باید بفهمه!', 'bāyad befahme!'), ('نمی‌فهمه!', 'nemifahme!')]),
                listen_q('می‌خوای بدونی؟', 'mikhāy beduni?', 'Do you want to know?', ['Do you know?', 'Did you know?', 'Do you want to go?']),
                read_q('خسته نباشی', 'khaste nabāshi', ['khaste-am', 'khosh bāshi', 'khaste nisti']),
                mc('In Sepehri’s line, Mass would say “bāyad bārun…”', [('بریم', 'berim'), ('رفتیم', 'raftim'), ('می‌ریم', 'mirim'), ('رفت', 'raft')],
                   explain='In speech, bāyad + subjunctive with a person: bāyad berim.'),
                build_q('Maybe they’re going to the same restaurant.', [('شاید', 'shāyad'), ('همون رستوران', 'hamun resturān'), ('برن', 'beran')]),
            ]},
            {'type': 'notebook', 'title': 'In your notebook', 'minutes': 10, 'print': True, 'tasks': [
                'Copy Sepehri’s two lines in script and phonetics. You can read every letter now. Under them, write Mass’s version: bāyad chatrā ro bebandim, bāyad berim zir-e bārun.',
                'Add the -dān family to “Word stories,” with the spoken -dun beside each.',
                'Write gossip kit part 4 in phonetics. Mark three for this weekend.',
                'Write three blessings in phonetics with what they literally mean: khaste nabāshi, khosh bāshi, salāmat bāshi.',
            ]},
            {'type': 'talk', 'title': 'Talk with Mass', 'topic': 'What should we do about it?', 'openers': [
                P('می‌خوای بدونی؟', 'mikhāy beduni?', 'Do you want to know?'),
                P('چی کار کنیم؟', 'chi kār konim?', 'What should we do?'),
                P('نباید بفهمه!', 'nabāyad befahme!', 'He mustn’t find out!'),
             ], 'practice': [opt('بذار ببینم', 'bezār bebinam'), opt('باید بهت بگم', 'bāyad behet begam'), opt('شاید', 'shāyad'), opt('خب که چی؟', 'khob ke chi?'), opt('هیچی', 'hichi')],
             'massNote': 'Sam has learned to plot in the subjunctive. Invent a harmless secret plan together, a surprise for the girls or a gift for someone, entirely in Farsi.'},
        ],
    }


def day5():
    secret = [P('سلام عزیزم!', 'salām azizam!', 'Hello, my dear!'), P('دوستت دارم، معصومه', 'duset dāram, ma’sume', 'I love you, Massoumeh'),
              P('حالت چطوره؟', 'hālet chetore?', 'How are you?'), P('خسته نباشی!', 'khaste nabāshi!', 'Welcome home! (may you not be tired)'),
              P('آخرِ هفته چی کار کنیم؟', 'ākhar-e hafte chi kār konim?', 'What should we do this weekend?'), P('بریم سینما؟', 'berim sinemā?', 'Shall we go to the movies?'),
              P('خیلی خوش گذشت!', 'kheyli khosh gozasht!', 'We had a great time!'), P('شب یلدا مبارک!', 'shab-e yaldā mobārak!', 'Happy Yalda night!')]
    return {
        'number': 5,
        'title': P('الفبا', 'alefbā', 'The whole alphabet'),
        'subtitle': 'Review day: every letter, the subjunctive everywhere, and the -ande family',
        'objective': 'Read secret messages with all 32 letters, conjugate the subjunctive on demand, and plan next weekend with Mass.',
        'newWordIds': [],
        'reviewWordIds': [RID['barnāme'], RID['bāyad']],
        'steps': [
            {'type': 'warmup', 'title': 'Warm-up: the whole week', 'minutes': 3, 'count': 10, 'chapterOnly': True, 'instruction': 'Ten words from this chapter, shuffled.'},
            {'type': 'earmix', 'title': 'Ear gym: mixed review', 'minutes': 4,
             'instruction': 'mi- against be-, and h against nothing, shuffled together.', 'rounds': 10},
            {'type': 'verbgym', 'title': 'Verb gym: the subjunctive, everywhere', 'minutes': 8, 'count': 16,
             'verbs': ['rundan', 'mundan', 'pushidan', 'gozashtan', 'raftan', 'kardan', 'amadan', 'budan', 'khordan', 'goftan', 'kharidan'],
             'instruction': 'This week’s verbs plus old friends, with the subjunctive in the mix now. Watch for bi- on biyām and bāsh- on budan.'},
            {'type': 'secret', 'title': 'Secret messages: all 32 letters', 'minutes': 5,
             'instruction': 'There’s no letter left that you haven’t learned. Read each one out loud, then tap to check. Read the second one to Mass tonight, from the screen or from your notebook.',
             'items': secret},
            {'type': 'roots', 'title': 'Word stories: -ande, the one who does', 'minutes': 4,
             'intro': 'Present stem + -ande = the person (or thing) that does it. You can make one from almost any verb you know.',
             'items': [
                 {'word': P('نویسنده', 'nevisande', 'writer'), 'parts': [opt('نویس', 'nevis', 'write (present stem of neveshtan)'), opt('ـنده', '-ande', 'one who')], 'story': 'The one who writes. That’s you.'},
                 {'word': P('راننده', 'rānande', 'driver'), 'parts': [opt('ران', 'rān', 'drive (written stem of rundan)'), opt('ـنده', '-ande', 'one who')], 'story': 'The one who drives. Note it keeps the written ā: nobody says runande.'},
                 {'word': P('خواننده', 'khānande', 'singer; reader'), 'parts': [opt('خوان', 'khān', 'read, sing (stem of khundan)'), opt('ـنده', '-ande', 'one who')], 'story': 'Reading aloud and singing were once the same act, so one word covers both.'},
                 {'word': P('بیننده', 'binande', 'viewer'), 'parts': [opt('بین', 'bin', 'see'), opt('ـنده', '-ande', 'one who')], 'story': 'The one who sees: a TV viewer. The bin of durbin again.'},
                 {'word': P('آینده', 'āyande', 'the future'), 'parts': [opt('آی', 'āy', 'come (written stem of āmadan)'), opt('ـنده', '-ande', 'that which')], 'story': 'That which is coming. Persian’s word for the future is “the coming one.”'},
             ]},
            {'type': 'check', 'title': 'Chapter 4 check', 'minutes': 5, 'questions': [
                conj('raftan', 'raftan', 'subjunctive', 3), conj('kardan', 'kardan', 'subjunctive', 0), conj('rundan', 'rundan', 'subjunctive', 1),
                conj('mundan', 'mundan', 'subjunctive', 0), conj('pushidan', 'pushidan', 'subjunctive', 0), conj('gozashtan', 'gozashtan', 'imperative', 0),
                conj('amadan', 'amadan', 'subjunctive', 2), conj('budan', 'budan_khaste', 'neg_subjunctive', 1),
                listen_q('شنبه باید بریم خرید، یکشنبه می‌خوام بمونم خونه', 'shanbe bāyad berim kharid, yekshanbe mikhām bemunam khune',
                         'Saturday we have to go shopping; Sunday I want to stay home.',
                         ['Saturday we went shopping; Sunday I stayed home.', 'Saturday I want to go shopping; Sunday we have to stay home.', 'We don’t have to go shopping on Saturday.']),
                read_q('دوستت دارم، معصومه', 'duset dāram, ma’sume', ['dust dāram, ma’sume', 'duset nadāram', 'dustam, ma’sume']),
                build_q('We have to leave at nine.', [('ساعتِ نه', 'sā’at-e noh'), ('باید', 'bāyad'), ('راه بیفتیم', 'rāh biyoftim')]),
            ]},
            {'type': 'notebook', 'title': 'In your notebook', 'minutes': 12, 'print': True, 'tasks': [
                'Write the whole alphabet from memory, then the eight secret messages in script with phonetics under each.',
                'Write a note to Mass in script, three short lines, using only words you know: سلام عزیزم… Leave it where she’ll find it. She can’t read it either, so read it to her.',
                'One page: the subjunctive of raftan, kardan, āmadan, and budan (khub bāsham), all six persons, from memory.',
                'Add the -ande family to “Word stories.” Make two of your own from verbs you know (hint: kharidan, didan).',
            ]},
            {'type': 'talk', 'title': 'Talk with Mass', 'topic': 'Next weekend', 'openers': [
                P('آخرِ هفته‌ی بعد چی کار کنیم؟', 'ākhar-e hafte-ye ba’d chi kār konim?', 'What should we do next weekend?'),
                P('یلدا کجا بریم؟', 'yaldā kojā berim?', 'Where should we go for Yalda?'),
                P('کی باید بیاد؟', 'ki bāyad biyād?', 'Who has to come?'),
             ], 'practice': [opt('باید', 'bāyad'), opt('شاید', 'shāyad'), opt('می‌خوام', 'mikhām'), opt('بریم!', 'berim!'), opt('بذار ببینم', 'bezār bebinam')],
             'massNote': 'Yalda is December 21, the longest night of the year. Plan it with Sam in Farsi: who’s coming, what to eat, and which poems to read. Next week’s chapter is about Yalda.'},
            {'type': 'teach', 'title': 'Teach the girls: what do you want to do?',
             'game': 'Give them a choice of two, every time, in Persian: “pārk yā khune?” They answer with a whole sentence: “mikhām beram pārk!” Accept English nouns at first, but hold out for mikhām.',
             'items': [P('چی کار می‌خوای بکنی؟', 'chi kār mikhāy bokoni?', 'What do you want to do?'), P('پارک یا خونه؟', 'pārk yā khune?', 'The park or home?'),
                       P('می‌خوام برم پارک!', 'mikhām beram pārk!', 'I want to go to the park!'), P('می‌خوام بازی کنم!', 'mikhām bāzi konam!', 'I want to play!'),
                       P('باید بخوابی!', 'bāyad bekhābi!', 'You have to sleep!')]},
            {'type': 'massvoice', 'title': 'Optional: Mass’s voice', 'minutes': 0,
             'instruction': 'If Mass is willing, ask her to record these on her phone at her normal speed. Plans at her tempo are the thing to train.',
             'items': [P('آخرِ هفته چی کار کنیم؟', 'ākhar-e hafte chi kār konim?', 'What should we do this weekend?'), P('باید بیای!', 'bāyad biyāy!', 'You have to come!'),
                       P('حالشو ندارم.', 'hālesho nadāram.', 'I don’t feel like it.'), P('نوبتِ توئه.', 'nowbat-e to-e.', 'It’s your turn.'),
                       P('چی بپوشم؟', 'chi bepusham?', 'What should I wear?'), P('بذار فکر کنم…', 'bezār fekr konam…', 'Let me think…'),
                       P('نباید بفهمه!', 'nabāyad befahme!', 'He mustn’t find out!'), P('بیا بریم!', 'biyā berim!', 'Come on, let’s go!')]},
        ],
    }


def chapter():
    days = [day1(), day2(), day3(), day4(), day5()]
    labels = [
        P('نمکدون', 'namakdun', 'saltshaker'), P('قندون', 'ghandun', 'sugar bowl'), P('گلدون', 'goldun', 'vase'),
        P('آشغالدونی', 'āshghālduni', 'trash can'), P('لباس', 'lebās', 'clothes (closet)'), P('چی بپوشم؟', 'chi bepusham?', 'what should I wear? (closet mirror)'),
        P('کفش', 'kafsh', 'shoes (shoe rack)'), P('دمِ در', 'dam-e dar', 'by the door (shoe rack)'), P('کمربند!', 'kamarband!', 'seatbelt! (car keys)'),
        P('بریم!', 'berim!', 'let’s go! (front door)'), P('باید برم!', 'bāyad beram!', 'I have to go! (front door)'), P('بمون!', 'bemun!', 'stay! (guest chair)'),
        P('بذار ببینم…', 'bezār bebinam…', 'let me see… (window)'), P('خسته نباشی!', 'khaste nabāshi!', 'welcome home! (front door, inside)'),
        P('سلام', 'salām', 'hello (front door, outside)'), P('آخرِ هفته', 'ākhar-e hafte', 'the weekend (calendar, Sat–Sun)'),
    ]
    weekend = [
        {'day': 'Saturday', 'topic': 'Plan Sunday together', 'openers': [
            P('فردا چی کار کنیم؟', 'fardā chi kār konim?', 'What should we do tomorrow?'),
            P('کجا بریم؟', 'kojā berim?', 'Where should we go?'),
            P('کی برونه؟', 'ki berune?', 'Who should drive?')],
         'practice': [opt('بریم', 'berim'), opt('بمونیم', 'bemunim'), opt('باید', 'bāyad'), opt('شاید', 'shāyad'), opt('منم', 'manam')],
         'massNote': 'Plan tomorrow entirely in Farsi, and let Sam make the final call with a sentence that starts “berim…”.'},
        {'day': 'Sunday', 'topic': 'Gossip walk 4: the plot', 'openers': [
            P('بذار ببینم!', 'bezār bebinam!', 'Let me see!'),
            P('می‌خوای بدونی؟', 'mikhāy beduni?', 'Do you want to know?'),
            P('نباید بفهمه!', 'nabāyad befahme!', 'He mustn’t find out!')],
         'practice': [opt('باید بهت بگم', 'bāyad behet begam'), opt('شاید بدونه', 'shāyad bedune'), opt('بریم ببینیم', 'berim bebinim'), opt('خب که چی؟', 'khob ke chi?')],
         'massNote': 'Somewhere public, pick a stranger and invent their weekend plans in Farsi, in the subjunctive: “shāyad bekhād bere…” Sam adds one detail each time.'},
    ]
    return {
        'number': 4,
        'season': 1,
        'week': '2026-12-07',
        'title': P('آخرِ هفته', 'ākhar-e hafte', 'This weekend'),
        'description': 'Making plans. The subjunctive (I want to go, I have to go, let’s go), four new verbs, and the last letters of the alphabet.',
        'objectives': [
            'Make plans: what you want to do, what you have to do, what you might do, and what we should do (berim!).',
            'Build the subjunctive of any verb you know, and use it after mikhām, bāyad, nabāyad, shāyad, and bezār.',
            'Conjugate four new verbs (drive, stay, put or let, wear) in every tense so far.',
            'Hear mi- against be- and a final h against nothing, and follow plans at Mass’s speed.',
            'Read and write ل, ه, and hamze: the whole alphabet, including معصومه.',
        ],
        'letters': LETTERS,
        'words': NEW + REVIEW,
        'days': days,
        'weekendCards': weekend,
        'labels': labels,
    }


# ── Checks ─────────────────────────────────────────────────
def check_letters(ch):
    """Reading material may use only letters already taught. Fail loudly if not."""
    norm = lambda s: ''.join(c for c in s if '؀' <= c <= 'ۿ' and c not in 'ًٌٍَُِّْٰٔ‌،؛؟ـ')  # noqa: E731
    known = set(KNOWN_LETTERS)
    problems = []
    for d in ch['days']:
        for s in d['steps']:
            if s['type'] == 'script':
                for l in s['letters']:
                    known.add(l['ch'])
                for l in s['letters']:
                    for e in l['examples']:
                        bad = set(norm(e['fa'])) - known
                        if bad:
                            problems.append(f"day {d['number']} {l['ch']} example {e['fa']}: {' '.join(sorted(bad))}")
                for q in s.get('readIt', []):
                    bad = set(norm(q['item']['fa'])) - known
                    if bad:
                        problems.append(f"day {d['number']} readIt {q['item']['fa']}: {' '.join(sorted(bad))}")
            items = s.get('items', []) if s['type'] == 'secret' else [q['item'] for q in s.get('questions', []) if q.get('type') == 'read']
            for it in items:
                bad = set(norm(it['fa'])) - known
                if bad:
                    problems.append(f"day {d['number']} {s['type']} {it['fa']}: {' '.join(sorted(bad))}")
    if problems:
        raise SystemExit('Letters not yet taught:\n  ' + '\n  '.join(problems))


def check_conj(ch, verbs):
    """Every conj question must point at a form that exists."""
    problems = []
    for d in ch['days']:
        for s in d['steps']:
            for q in s.get('questions', []) + s.get('quiz', []):
                if q.get('type') != 'conj':
                    continue
                v = verbs.get(q['verb'])
                var = v and next((x for x in v['variants'] if x['id'] == q['variant']), None)
                if not var or q['person'] >= len(var.get(q['tense'], [])):
                    problems.append(f"day {d['number']}: {q['verb']}/{q['variant']} {q['tense']} {q['person']}")
    if problems:
        raise SystemExit('Missing verb forms:\n  ' + '\n  '.join(problems))


if __name__ == '__main__':
    verbs = build_verbs()
    write_json('data/verbs.json', {'persons': PERSONS, 'verbs': verbs})
    reset_voices()
    ch = chapter()
    check_letters(ch)
    check_conj(ch, verbs)
    new = [w for w in ch['words'] if w['isNew']]
    assert 15 <= len(new) <= 20, len(new)
    write_json('data/chapter-4.json', ch)
    sync_word_list(NEW, chapter=4, theme='This Weekend')
    save_manifest()
