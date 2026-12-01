"""Build Chapter 3 ("Last week"), the verb bank, and the audio manifest.

Run from the project root:  python3 tools/build_ch3.py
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
                 'ز', 'ذ', 'ژ', 'ج', 'چ', 'ح', 'خ', 'س', 'ش', 'م']           # Chapter 2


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
    # Day 1: where did you go?
    word(1038, 'پیش', 'pish', 'ago; at (someone’s place)',
         root='Two jobs. After a time it means ago: do ruz pish, two days ago; hafte-ye pish, last week. Before a person it means at their place: pish-e māmānam, at my mom’s.',
         ex=P('دو روز پیش', 'do ruz pish', 'two days ago')),
    word(1039, 'کاپشن', 'kāpshen', 'winter jacket, parka', ex=P('کاپشنت کجاست؟', 'kāpshenet kojāst?', 'Where’s your jacket?')),
    word(1040, 'ارزون', 'arzun', 'cheap', w='ارزان', wtr='arzān', root='The ān → un rule again: written arzān, spoken arzun. Its opposite, gerun (expensive), follows the same rule.',
         ex=P('خیلی ارزون بود!', 'kheyli arzun bud!', 'It was really cheap!')),
    word(1041, 'بعدش', 'ba’desh', 'after that, then', root='ba’d (after) + -esh (it): after it. The glue of every story: avval… ba’desh… ba’desh… ākharesh.',
         ex=P('بعدش چی شد؟', 'ba’desh chi shod?', 'And then what happened?')),
    word(1042, 'یهو', 'yeho', 'suddenly', w='ناگهان', wtr='nāgahān', root='Pure kitchen-table Persian. Writing uses a different word, nāgahān.',
         ex=P('یهو برف اومد!', 'yeho barf umad!', 'Suddenly it snowed!')),
    # Day 2: who cooked?
    word(1043, 'اول', 'avval', 'first; at first', root='From Arabic. Avval-e hafte is the start of the week, and avval to! means “you first!”',
         ex=P('اول تو بگو.', 'avval to begu.', 'You tell it first.')),
    word(1044, 'آخرش', 'ākharesh', 'in the end, finally', root='ākhar (the end) + -esh (of it). Ākhar-e hafte, the end of the week, is next chapter’s title: the weekend.',
         ex=P('آخرش چی شد؟', 'ākharesh chi shod?', 'How did it end?')),
    word(1045, 'سیر', 'sir', 'full (from eating); also, garlic', root='Two words, one spelling. Sir shodam, “I became full,” is how you turn down a third helping. Siram is “I’m full.”',
         ex=P('مرسی، سیر شدم.', 'mersi, sir shodam.', 'Thanks, I’m full.')),
    word(1046, 'کثیف', 'kasif', 'dirty', ex=P('آشپزخونه کثیفه.', 'āshpazkhune kasife.', 'The kitchen is dirty.')),
    # Day 3: a cold
    word(1047, 'مریض', 'mariz', 'sick', root='From Arabic. Bimār is the Persian word, kept for buildings: bimārestān, the hospital (Day 4).',
         ex=P('مریضی؟', 'marizi?', 'Are you sick?')),
    word(1048, 'سرما خوردن', 'sarmā khordan', 'to catch a cold', root='sarmā (cold, the weather) + khordan (eat): you eat the cold. Sarmā khordam, I caught a cold.',
         ex=P('سرما خوردم.', 'sarmā khordam.', 'I caught a cold.')),
    word(1049, 'پریروز', 'pariruz', 'the day before yesterday', root='Persian has a word for every day within reach: pariruz, diruz, emruz, fardā, pas-fardā.',
         ex=P('پریروز رفتم پارک.', 'pariruz raftam pārk.', 'I went to the park the day before yesterday.')),
    word(1050, 'دارو', 'dāru', 'medicine', root='dārukhune, “the medicine house,” is a pharmacy.',
         ex=P('داروتو خوردی؟', 'dāruto khordi?', 'Did you take your medicine? (literally “eat”)')),
    word(1051, 'یادم رفت', 'yādam raft', 'I forgot', root='yād (memory) + -am (my) + raft (went): my memory went. Yādet nare! is “don’t forget!” (may it not leave your memory).',
         ex=P('ببخشید، یادم رفت.', 'bebakhshid, yādam raft.', 'Sorry, I forgot.')),
    # Day 4: the news
    word(1052, 'دروغ', 'dorugh', 'a lie', root='One of the oldest words you know: Old Persian drauga, the Lie, the enemy Darius denounces on his inscriptions. Dorugh goftan is to tell a lie.',
         ex=P('دروغ نگو!', 'dorugh nagu!', 'Don’t lie!')),
    word(1053, 'با هم', 'bā ham', 'together', root='bā (with) + ham (each other, the same ham as in hamsar). With-each-other.',
         ex=P('با هم رفتیم.', 'bā ham raftim.', 'We went together.')),
    word(1054, 'خوش گذشت', 'khosh gozasht', 'it was fun; (I) had a good time',
         root='khosh (pleasant) + gozasht (it passed): the time passed pleasantly. The person goes after be: be man khosh gozasht, I had a good time. Khosh gozasht? Did you have fun?',
         ex=P('خیلی خوش گذشت!', 'kheyli khosh gozasht!', 'We had a great time!')),
    word(1055, 'همه‌ش', 'hamash', 'the whole time; all of it', w='همه‌اش', wtr='hame-ash', root='hame (all) + -ash (of it).',
         ex=P('همه‌ش خوابیدم.', 'hamash khābidam.', 'I slept the whole time.')),
]

REVIEW = [
    review('فروشگاه', 'forushgāh', 'store'),
    review('گرون', 'gerun', 'expensive', w='گران', wtr='gerān'),
    review('برف', 'barf', 'snow'),
    review('خوشمزه', 'khoshmaze', 'delicious'),
    review('هنوز', 'hanuz', 'still; yet'),
    review('تمیز', 'tamiz', 'clean'),
    review('آشپزخونه', 'āshpazkhune', 'kitchen', w='آشپزخانه', wtr='āshpazkhāne'),
    review('دیشب', 'dishab', 'last night'),
    review('پارک', 'pārk', 'park'),
    review('سرد', 'sard', 'cold'),
    review('قشنگ', 'ghashang', 'pretty, lovely'),
    review('جوون', 'javun', 'young', w='جوان', wtr='javān'),
    review('گذشته', 'gozashte', 'past; last (hafte-ye gozashte, last week)'),
    review('پارسال', 'pārsāl', 'last year'),
]
RID = {r['tr']: r['id'] for r in REVIEW}
NID = {w['tr']: w['id'] for w in NEW}


def ids(*trs):
    return [NID[t] for t in trs]


# ── Letters ────────────────────────────────────────────────
L_SAD = letter('ص', 'sād', 's (in words from Arabic)', JOINS('ص'), True,
               'A long, flat loop with a little tooth after it. At the end of a word it adds a bowl, like sin. You’ve said it since Chapter 1: sobh and sabr both start with sād.',
               [('صبح', 'sobh', 'morning'), ('صبر', 'sabr', 'patience'), ('صدا', 'sedā', 'sound; voice')])
L_ZAD = letter('ض', 'zād', 'z (in words from Arabic)', JOINS('ض'), True,
               'Sād with a dot on top. Rare, but it’s in a word you hear at every meal: hāzer, ready.',
               [('حاضر', 'hāzer', 'ready'), ('مریض', 'mariz', 'sick'), ('راضی', 'rāzi', 'satisfied')])
L_TA = letter('ط', 'tā', 't (in words from Arabic)', JOINS('ط'), True,
              'A loop with a tall stroke rising out of it, like a flag on a pole. Write the loop first and the pole last. It’s the t in chetori.',
              [('چطور', 'chetor', 'how'), ('وسط', 'vasat', 'middle'), ('خط', 'khat', 'line; handwriting')])
L_ZA = letter('ظ', 'zā', 'z (in words from Arabic)', JOINS('ظ'), True,
              'Tā with a dot. The fourth and last z: ز ذ ض ظ. You met it in Chapter 2’s zohr (noon).',
              [('نظر', 'nazar', 'opinion; a look'), ('منتظر', 'montazer', 'waiting')])
L_EYN = letter('ع', 'eyn', 'the glottal stop (’), or just a longer vowel', JOINS('ع'), True,
               'An open c sitting on a tail. In the middle of a word it closes into a small filled triangle. It’s the catch you trained in Chapter 2: sā’at, rob’.',
               [('عزیزم', 'azizam', 'my dear'), ('ساعت', 'sā’at', 'hour; clock'), ('بعد', 'ba’d', 'after')])
L_GHEYN = letter('غ', 'gheyn', 'gh', JOINS('غ'), True,
                 'Eyn with a dot on top. The gargled gh from Chapter 2’s ear gym.',
                 [('غذا', 'ghazā', 'food'), ('باغ', 'bāgh', 'garden'), ('دروغ', 'dorugh', 'a lie')])
L_FE = letter('ف', 'fe', 'f', JOINS('ف'), True,
              'A small loop on a line with one dot above. With it you can write the name of the language: فارسی.',
              [('فارسی', 'fārsi', 'Persian'), ('فردا', 'fardā', 'tomorrow'), ('حرف', 'harf', 'talk; a letter')])
L_GHAF = letter('ق', 'ghāf', 'gh', JOINS('ق'), True,
                'Fe with two dots, and at the end of a word its bowl dips deep below the line. In Tehran it sounds exactly like غ; you just learn which words use which.',
                [('قند', 'ghand', 'sugar cube'), ('اتاق', 'otāgh', 'room'), ('عاشق', 'āshegh', 'in love; a lover')])
L_KAF = letter('ک', 'kāf', 'k', JOINS('ک'), True,
               'A tall stroke with a slanted roof. Joined, it leans forward; at the end of a word it sits on a wide base.',
               [('کجا', 'kojā', 'where'), ('کار', 'kār', 'work'), ('کتاب', 'ketāb', 'book')])
L_GAF = letter('گ', 'gāf', 'g', JOINS('گ'), True,
               'Kāf with a second roof. Two roofs for g, one for k. It’s Persian’s fourth homemade letter, after پ چ ژ.',
               [('بزرگ', 'bozorg', 'big'), ('گوش', 'gush', 'ear'), ('بگو', 'begu', 'tell me!')])
LETTERS = ['ص', 'ض', 'ط', 'ظ', 'ع', 'غ', 'ف', 'ق', 'ک', 'گ']


# ── Days ───────────────────────────────────────────────────
def day1():
    lines, full = scene([
        ('Mass', 'جمعه کجا رفتی؟', 'jome kojā rafti?', 'Where did you go on Friday?'),
        ('Sam', 'رفتم فروشگاه. یه کاپشن خریدم.', 'raftam forushgāh. ye kāpshen kharidam.', 'I went to the store. I bought a jacket.'),
        ('Mass', 'گرون بود؟', 'gerun bud?', 'Was it expensive?'),
        ('Sam', 'نه! خیلی ارزون بود.', 'na! kheyli arzun bud.', 'No! It was really cheap.'),
        ('Mass', 'کی برگشتی؟', 'key bargashti?', 'When did you get back?'),
        ('Sam', 'ساعتِ دو. بعدش رفتم پیشِ مامانم.', 'sā’at-e do. ba’desh raftam pish-e māmānam.', 'At two. After that I went to my mom’s.'),
        ('Sam', 'یهو برف اومد!', 'yeho barf umad!', 'Suddenly it snowed! (literally “snow came”)'),
        ('Mass', 'پس کاپشنو خوب خریدی! نشونم بده.', 'pas kāpshen-o khub kharidi! neshunam bede.', 'Then that was a good buy! Show me.'),
    ])
    return {
        'number': 1,
        'title': P('کجا رفتی؟', 'kojā rafti?', 'Where did you go?'),
        'subtitle': 'Buy and come back: the past is the easy tense',
        'objective': 'Tell where you went and what you bought, find the past stem in any infinitive, hear sh against s, and read ص ض ط ظ.',
        'newWordIds': ids('pish', 'kāpshen', 'arzun', 'ba’desh', 'yeho'),
        'reviewWordIds': [RID['forushgāh'], RID['gerun'], RID['barf']],
        'steps': [
            {'type': 'warmup', 'title': 'Warm-up: what do you remember?', 'minutes': 2, 'count': 6,
             'instruction': 'New chapter. Last week’s words come back first, mixed with Mango.'},
            {'type': 'listen', 'title': 'Listen first', 'minutes': 3, 'audio': full,
             'instruction': 'Monday evening. Mass wants to know what Sam did on Black Friday. Play it twice before you look. The English is hidden: tap a line to reveal it.',
             'lines': lines},
            {'type': 'words', 'title': 'New words', 'minutes': 4,
             'instruction': 'Five words for telling what happened, including the two that move a story along: ba’desh (after that) and yeho (suddenly).'},
            {'type': 'verbs', 'title': 'Verb lab: buy and come back', 'minutes': 8, 'verbs': ['kharidan', 'bargashtan'],
             'intro': '<b>The past is the easy tense.</b> Every infinitive hides its past stem: cut off the -an. kharidan → <b>kharid</b>, bargashtan → <b>bargasht</b>, raftan → raft. Add the endings you already know (-am, -i, nothing, -im, -in, -an) and you’re done: no mi-, no spoken shrinking. The present stem is the one you have to learn by heart (kharid → khar, bargasht → bargard). <b>bargashtan</b> has a front piece, bar- (back), that stays in front of everything, so mi- and na- go inside: <b>barmigardam</b>, <b>barnagashtam</b>.',
             'quiz': [conj('kharidan', 'kharidan', 'past', 0), conj('kharidan', 'kharidan', 'past', 4), conj('bargashtan', 'bargashtan', 'past', 1),
                      conj('bargashtan', 'bargashtan', 'neg_past', 0), conj('kharidan', 'kharidan', 'present', 2), conj('bargashtan', 'bargashtan', 'present', 0),
                      conj('kharidan', 'kharidan', 'neg_past', 3), conj('bargashtan', 'bargashtan', 'imperative', 0)]},
            {'type': 'ear', 'title': 'Ear gym: sh or s?', 'minutes': 3,
             'instruction': 'Easy for English ears, until it’s fast. This week’s new word sir (full) has a twin, shir (milk), and one of these pairs is your own name.',
             'pairs': [pair(('شیر', 'shir', 'milk; lion'), ('سیر', 'sir', 'full; garlic'), 'sh / s'),
                       pair(('شام', 'shām', 'dinner'), ('سام', 'sām', 'Sam'), 'sh / s'),
                       pair(('شال', 'shāl', 'shawl'), ('سال', 'sāl', 'year'), 'sh / s')],
             'rounds': 6},
            {'type': 'script', 'title': 'Reading: ص ض ط ظ', 'minutes': 7, 'letters': [L_SAD, L_ZAD, L_TA, L_ZA],
             'intro': 'Persian borrowed thousands of words from Arabic and kept their spelling, so it has spare letters for sounds it already had. Today’s four turn up mostly in Arabic loans: ص is another s, ط is another t, and ض and ظ are two more z’s. Two shape families: ص and ض are a long loop with a tooth; ط and ظ are a loop with a tall pole. The dot is what turns s into z, and t into z.',
             'readIt': [read_q('صبح بخیر', 'sobh bekheyr', ['shab bekheyr', 'sabr kon', 'sobhune']), read_q('چطوری؟', 'chetori?', ['chi?', 'chand?', 'cherā?']),
                        read_q('مریض', 'mariz', ['mādar', 'rāzi', 'miz']), read_q('حاضر', 'hāzer', ['hāfez', 'khāter', 'zard'])],
             'aside': 'Why four letters for z? Arabic says them differently; Persian kept the spelling but not the sounds. Iranian schoolkids take a weekly dictation test, emlā, largely to get these letters right.'},
            {'type': 'shadow', 'title': 'Shadow the scene', 'minutes': 3,
             'instruction': 'In the past tense the beat falls on the stem, not the ending: RAF-tam, kha-RI-dam, bar-GASH-ti. Endings are light. In the negative the beat jumps to na-: NA-raftam.',
             'lines': [lines[1], lines[3], lines[5], lines[6]]},
            {'type': 'check', 'title': 'Day 1 check', 'minutes': 4, 'questions': [
                listen_q('یه کاپشن خریدم', 'ye kāpshen kharidam', 'I bought a jacket.', ['I’m buying a jacket.', 'I didn’t buy a jacket.', 'I want a jacket.']),
                conj('kharidan', 'kharidan', 'past', 0),
                conj('bargashtan', 'bargashtan', 'past', 1),
                mc('Mass asks “gerun bud?” It was a bargain. What do you say?',
                   [('نه، ارزون بود!', 'na, arzun bud!'), ('آره، گرون بود.', 'āre, gerun bud.'), ('نه، ارزونه!', 'na, arzune!'), ('گرون نیست.', 'gerun nist.')],
                   explain='bud is “was.” Arzune would be “it’s cheap,” right now.'),
                mc('What does this mean?', ['at my mom’s', 'before my mom', 'my mom’s jacket', 'with my mom'], item=P('پیشِ مامانم', 'pish-e māmānam')),
                type_q('یهو', 'yeho', 'suddenly'),
                read_q('مریض', 'mariz', ['mādar', 'rāzi', 'miz']),
                build_q('Suddenly it snowed.', [('یهو', 'yeho'), ('برف', 'barf'), ('اومد', 'umad')]),
            ]},
            {'type': 'notebook', 'title': 'In your notebook', 'minutes': 10, 'print': True, 'tasks': [
                'Write ص, ض, ط, and ظ five times each, in all four shapes. Say the sound every time.',
                'Write صبح بخیر, چطوری؟, حاضر, and مریض. Under each: phonetics and meaning.',
                'Make a list called “Past stems for free.” Write ten infinitives you know (raftan, khordan, didan, kardan, goftan…) and next to each, its past stem.',
                'Write your Black Friday, or any day last week, in five phonetic sentences: raftam…, kharidam…, ba’desh…, yeho…',
            ]},
            {'type': 'talk', 'title': 'Talk with Mass', 'topic': 'Where did you go?', 'openers': [
                P('جمعه کجا رفتی؟', 'jome kojā rafti?', 'Where did you go on Friday?'),
                P('چی خریدی؟', 'chi kharidi?', 'What did you buy?'),
                P('کی برگشتی؟', 'key bargashti?', 'When did you get back?'),
             ], 'practice': [opt('رفتم', 'raftam'), opt('خریدم', 'kharidam'), opt('برگشتم', 'bargashtam'), opt('بعدش', 'ba’desh'), opt('یهو', 'yeho'), opt('ارزون', 'arzun')],
             'massNote': 'Sam is learning the past tense in depth. Ask him what he did yesterday, and after every answer say “ba’desh?” (and then?) until he runs out.'},
            {'type': 'teach', 'title': 'Teach the girls: what did you do today?',
             'game': 'Make it the pickup routine. Every afternoon, ask the same four questions in the same order. They can answer in English at first; you echo the answer back in Persian. Within a couple of weeks, the questions are just what pickup sounds like.',
             'items': [P('امروز چی کار کردی؟', 'emruz chi kār kardi?', 'What did you do today?'),
                       P('ناهار چی خوردی؟', 'nāhār chi khordi?', 'What did you have for lunch?'),
                       P('با کی بازی کردی؟', 'bā ki bāzi kardi?', 'Who did you play with?'),
                       P('خوش گذشت؟', 'khosh gozasht?', 'Did you have fun?')]},
        ],
    }


def day2():
    lines, full = scene([
        ('Mass', 'بوقلمونِ پنج‌شنبه خیلی خوشمزه بود!', 'bughalamun-e panjshanbe kheyli khoshmaze bud!', 'Thursday’s turkey was really delicious!'),
        ('Sam', 'مرسی! اول فکر کردم خشک می‌شه.', 'mersi! avval fekr kardam khoshk mishe.', 'Thanks! At first I thought it would come out dry.'),
        ('Mass', 'کی پختش؟ تو یا مامانت؟', 'ki pokhtesh? to yā māmānet?', 'Who cooked it? You or your mom?'),
        ('Sam', 'من پختم! مامانم فقط پای آورد.', 'man pokhtam! māmānam faghat pāy āvord.', 'I cooked it! My mom just brought pie.'),
        ('Mass', 'آخرش همه سیر شدن.', 'ākharesh hame sir shodan.', 'In the end, everyone was stuffed.'),
        ('Sam', 'من هنوز سیرم!', 'man hanuz siram!', 'I’m still full!'),
        ('Mass', 'پس چرا آشپزخونه هنوز کثیفه؟', 'pas cherā āshpazkhune hanuz kasife?', 'Then why is the kitchen still dirty?'),
        ('Sam', 'فردا تمیز می‌کنم!', 'fardā tamiz mikonam!', 'I’ll clean it tomorrow!'),
        ('Mass', 'همیشه می‌گی فردا!', 'hamishe migi fardā!', 'You always say tomorrow!'),
    ])
    return {
        'number': 2,
        'title': P('کی پخت؟', 'ki pokht?', 'Who cooked?'),
        'subtitle': 'Cook and bring: Thanksgiving, after the fact',
        'objective': 'Tell a story in order (first, then, in the end), conjugate two kitchen verbs, hear past from present at speed, and read ع غ ف ق, including فارسی.',
        'newWordIds': ids('avval', 'ākharesh', 'sir', 'kasif'),
        'reviewWordIds': [RID['khoshmaze'], RID['hanuz'], RID['tamiz'], RID['āshpazkhune']],
        'steps': [
            {'type': 'warmup', 'title': 'Warm-up: what do you remember?', 'minutes': 2, 'count': 6, 'instruction': 'Yesterday’s words and some old friends.'},
            {'type': 'listen', 'title': 'Listen first', 'minutes': 3, 'audio': full,
             'instruction': 'The Thanksgiving postmortem. Listen twice, then tap lines for the English.', 'lines': lines},
            {'type': 'words', 'title': 'New words', 'minutes': 3, 'instruction': 'Four words for the end of a big meal. Avval and ākharesh are the bookends of every story.'},
            {'type': 'verbs', 'title': 'Verb lab: cook and bring', 'minutes': 8, 'verbs': ['pokhtan', 'avordan'],
             'intro': 'Two kitchen verbs with stubborn present stems. <b>pokhtan</b> (cook): past pokht, present <b>paz</b>, the paz hiding in āshpaz, a cook. <b>āvordan</b> (bring): past āvord, present āvar, which Mass squeezes to <b>-yār</b>: miyāram (I bring), <b>biyār!</b> (bring it!). One more thing about the past: the script stays the same between spoken and written, but here the vowel doesn’t. The page says āvardam; Mass says āvordam. Turn on written forms to see both.',
             'quiz': [conj('pokhtan', 'pokhtan', 'past', 0), conj('avordan', 'avordan', 'past', 2), conj('avordan', 'avordan', 'imperative', 0),
                      conj('pokhtan', 'pokhtan', 'present', 2), conj('avordan', 'avordan', 'present', 3), conj('pokhtan', 'pokhtan', 'neg_past', 0),
                      conj('avordan', 'avordan', 'neg_past', 1), conj('pokhtan', 'pokhtan', 'imperative', 0)]},
            {'type': 'ear', 'title': 'Ear gym: past or present, at speed', 'minutes': 3,
             'instruction': 'Real questions come fast. “Where are you going?” and “Where did you go?” differ by one syllable in the middle of a rush. Listen for the mi- (present) or a bare stem (past). These play a little faster than usual.',
             'pairs': [pair(('کجا می‌ری؟', 'kojā miri?', 'Where are you going?'), ('کجا رفتی؟', 'kojā rafti?', 'Where did you go?'), 'present / past', rate='+15%'),
                       pair(('چی می‌خوری؟', 'chi mikhori?', 'What are you eating?'), ('چی خوردی؟', 'chi khordi?', 'What did you eat?'), 'present / past', rate='+15%'),
                       pair(('مامانم میاد.', 'māmānam miyād.', 'My mom is coming.'), ('مامانم اومد.', 'māmānam umad.', 'My mom came.'), 'present / past', rate='+15%')],
             'rounds': 6},
            {'type': 'script', 'title': 'Reading: ع غ ف ق', 'minutes': 7, 'letters': [L_EYN, L_GHEYN, L_FE, L_GHAF],
             'intro': 'Two pairs. ع (eyn) and غ (gheyn) share a shape; the dot makes the gh. ف (fe) and ق (ghāf) share a loop; one dot on top is f, two is gh. So Persian has two gh letters, غ and ق, and in Tehran they sound the same. ع is the odd one: it’s the glottal stop from Chapter 2, or, in quick Tehrani speech, nothing but a slightly longer vowel.',
             'readIt': [read_q('فارسی', 'fārsi', ['fardā', 'pārsi', 'fārs']), read_q('ساعت', 'sā’at', ['sād', 'sabr', 'sāz']),
                        read_q('غذا', 'ghazā', ['ghand', 'ghadā', 'zabān']),
                        read_q('عاشقتم', 'āsheghetam', ['āsheghet', 'āshegh nistam', 'azizam'],
                               explain='āshegh (in love) + -et (with you) + -am (I am): I’m in love with you.'),
                        read_q('خداحافظ', 'khodāhāfez', ['khodā', 'hāfez', 'khoshhāl'])],
             'aside': 'You just read فارسی, the name of the language. Fārs is the province around Shiraz, home of Hafez and Saadi. The Greeks heard it as Persis, and that’s where “Persian” comes from.'},
            {'type': 'shadow', 'title': 'Shadow the scene', 'minutes': 3,
             'instruction': 'Mass’s last line is a complaint with a tune: up on hamishe, down on fardā. Copy the tune.',
             'lines': [lines[0], lines[3], lines[4], lines[8]]},
            {'type': 'check', 'title': 'Day 2 check', 'minutes': 4, 'questions': [
                listen_q('مامانم فقط پای آورد', 'māmānam faghat pāy āvord', 'My mom just brought pie.', ['My mom is bringing pie.', 'My mom made pie.', 'My mom didn’t bring pie.']),
                conj('pokhtan', 'pokhtan', 'past', 0),
                conj('avordan', 'avordan', 'imperative', 0),
                mc('How do you say “In the end, everyone was full”?',
                   [('آخرش همه سیر شدن.', 'ākharesh hame sir shodan.'), ('اول همه سیر شدن.', 'avval hame sir shodan.'),
                    ('آخرش همه شیر خوردن.', 'ākharesh hame shir khordan.'), ('آخرش همه سیرن.', 'ākharesh hame siran.')]),
                type_q('کثیف', 'kasif', 'dirty'),
                read_q('فارسی', 'fārsi', ['fardā', 'pārsi', 'fārs']),
                build_q('My mom brought pie.', [('مامانم', 'māmānam'), ('پای', 'pāy'), ('آورد', 'āvord')]),
            ]},
            {'type': 'notebook', 'title': 'In your notebook', 'minutes': 10, 'print': True, 'tasks': [
                'Write ع, غ, ف, and ق five times each in all their shapes.',
                'Write فارسی, ساعت, غذا, عاشقتم, and خداحافظ. Under each: phonetics and meaning.',
                'Retell Thanksgiving in phonetics, in order: avval…, ba’desh…, ba’desh…, ākharesh…',
                'Add pokhtan and āvordan to “Verbs I own,” with both stems. Next to āvordan write: biyār!',
            ]},
            {'type': 'talk', 'title': 'Talk with Mass', 'topic': 'Thanksgiving, after the fact', 'openers': [
                P('پنج‌شنبه چی پختی؟', 'panjshanbe chi pokhti?', 'What did you cook on Thursday?'),
                P('کی چی آورد؟', 'ki chi āvord?', 'Who brought what?'),
                P('سیر شدی؟', 'sir shodi?', 'Are you full?'),
             ], 'practice': [opt('پختم', 'pokhtam'), opt('آورد', 'āvord'), opt('اول', 'avval'), opt('بعدش', 'ba’desh'), opt('آخرش', 'ākharesh'), opt('سیر شدم', 'sir shodam')],
             'massNote': 'Sam is learning to tell a story in order. Ask him to tell you the whole Thanksgiving dinner: avval, ba’desh, ākharesh. Then tell him your version.'},
        ],
    }


def day3():
    lines, full = scene([
        ('Mass', 'دیشب خوب خوابیدی؟', 'dishab khub khābidi?', 'Did you sleep well last night?'),
        ('Sam', 'نه. مریضم. سرما خوردم.', 'na. marizam. sarmā khordam.', 'No. I’m sick. I caught a cold.'),
        ('Mass', 'ای وای! کی؟', 'ey vāy! key?', 'Oh no! When?'),
        ('Sam', 'پریروز. تو پارک خیلی سرد بود.', 'pariruz. tu pārk kheyli sard bud.', 'The day before yesterday. It was really cold in the park.'),
        ('Mass', 'دارو گرفتی؟', 'dāru gerefti?', 'Did you get medicine?'),
        ('Sam', 'نه… یادم رفت.', 'na… yādam raft.', 'No… I forgot.'),
        ('Mass', 'امروز سرِ کار نرو. بخواب!', 'emruz sar-e kār naro. bekhāb!', 'Don’t go to work today. Sleep!'),
        ('Sam', 'نمی‌تونم. ساعتِ ده جلسه دارم.', 'nemitunam. sā’at-e dah jalase dāram.', 'I can’t. I have a meeting at ten.'),
        ('Mass', 'تو همیشه جلسه داری!', 'to hamishe jalase dāri!', 'You always have a meeting!'),
    ])
    ezafe = [pair(('خونه‌ی بزرگ', 'khune-ye bozorg', 'a big house'), ('خونه بزرگه', 'khune bozorge', 'the house is big'), 'ezafe / is'),
             pair(('چایِ داغ', 'chāy-e dāgh', 'hot tea'), ('چای داغه', 'chāy dāghe', 'the tea is hot'), 'ezafe / is'),
             pair(('دخترِ خوب', 'dokhtar-e khub', 'a good girl'), ('دختر خوبه', 'dokhtar khube', 'the girl is good'), 'ezafe / is')]
    return {
        'number': 3,
        'title': P('سرما خوردم', 'sarmā khordam', 'I caught a cold'),
        'subtitle': 'Sleep and get: a sick day, the little -e that glues words, and the last letters but two',
        'objective': 'Say how you got sick and what you forgot, conjugate sleep and get, hear the ezafe, and read ک گ: 30 letters.',
        'newWordIds': ids('mariz', 'sarmā khordan', 'pariruz', 'dāru', 'yādam raft'),
        'reviewWordIds': [RID['dishab'], RID['pārk'], RID['sard']],
        'steps': [
            {'type': 'warmup', 'title': 'Warm-up: what do you remember?', 'minutes': 2, 'count': 6, 'instruction': 'Retrieval first, always.'},
            {'type': 'listen', 'title': 'Listen first', 'minutes': 3, 'audio': full,
             'instruction': 'Wednesday morning, and Sam sounds terrible. Listen twice before reading.', 'lines': lines},
            {'type': 'words', 'title': 'New words', 'minutes': 4, 'instruction': 'Five words for a sick day. Two of them are little sentences with a story inside.'},
            {'type': 'verbs', 'title': 'Verb lab: sleep and get', 'minutes': 8, 'verbs': ['khabidan', 'gereftan'],
             'intro': '<b>khābidan</b> (sleep) is perfectly regular: past khābid, present khāb, with the silent vāv of khāstan. <b>gereftan</b> (get, take) is the third great Lego verb after kardan and dādan: past gereft, present <b>gir</b>. Open the tab: dush (shower) + gereftan = take a shower. And notice how Persian catches a cold: sarmā khordam, “I ate cold.” Sickness is something you swallow.',
             'quiz': [conj('khabidan', 'khabidan', 'past', 1), conj('khabidan', 'khabidan', 'imperative', 0), conj('gereftan', 'gereftan', 'past', 1),
                      conj('gereftan', 'gereftan', 'present', 0), conj('gereftan', 'dush_gereftan', 'past', 0), conj('khabidan', 'khabidan', 'neg_past', 0),
                      conj('gereftan', 'gereftan', 'imperative', 0), conj('khabidan', 'khabidan', 'present', 3)]},
            {'type': 'ear', 'title': 'Ear gym: the ezafe', 'minutes': 4,
             'instruction': 'The ezafe is the tiny -e that glues a noun to whatever describes it: khune-ye bozorg, a big house; pish-e māmānam, at my mom’s. It’s almost never written; here it’s marked with a small stroke under the letter (ِ). Move the same sound to the end and it means “is”: khune bozorge, the house is big. One vowel, two different sentences. Listen for where it lands.',
             'pairs': ezafe, 'rounds': 6},
            {'type': 'script', 'title': 'Reading: ک گ, and the family of twins', 'minutes': 7, 'letters': [L_KAF, L_GAF],
             'intro': 'Kāf (ک) is a tall stroke with a slanted roof. Add a second roof and it’s gāf (گ), g. With these, here’s the whole story of Persian’s duplicate letters. s: س ص ث. z: ز ذ ض ظ. t: ت ط. gh: غ ق. h: ح, and next week ه. One sound, several spellings, because Persian kept the Arabic spelling of every word it borrowed. When you hear a word, you can’t always know how it’s spelled; when you see it, you always know how it sounds.',
             'readIt': [read_q('کجا رفتی؟', 'kojā rafti?', ['kojā miri?', 'chi gofti?', 'key bargashti?']),
                        read_q('چی گفتی؟', 'chi gofti?', ['chi kharidi?', 'ki goft?', 'chi khordi?']),
                        read_q('بزرگ', 'bozorg', ['barg', 'berenj', 'zard']),
                        read_q('خوش گذشت', 'khosh gozasht', ['khosh umadi', 'khoshgel', 'khub gozasht'])],
             'aside': 'Count them: you know 30 of Persian’s 32 letters. Only ل and ه are left, and they come next week. Then the whole language is open.'},
            {'type': 'shadow', 'title': 'Shadow the scene', 'minutes': 3,
             'instruction': 'Sam has a cold, so his lines are allowed to sound miserable. Mass’s are allowed to sound unimpressed.',
             'lines': [lines[0], lines[1], lines[5], lines[8]]},
            {'type': 'check', 'title': 'Day 3 check', 'minutes': 4, 'questions': [
                listen_q('سرما خوردم', 'sarmā khordam', 'I caught a cold.', ['I ate dinner.', 'It’s cold.', 'I slept.']),
                conj('khabidan', 'khabidan', 'past', 1),
                conj('gereftan', 'gereftan', 'past', 1),
                mc('You forgot to buy medicine. What do you say?',
                   [('یادم رفت.', 'yādam raft.'), ('یادم نرفت.', 'yādam naraft.'), ('دارو گرفتم.', 'dāru gereftam.'), ('خوابیدم.', 'khābidam.')],
                   explain='yādam raft, literally “my memory went”: I forgot.'),
                mc('Which means “the tea is hot”?', [('چای داغه', 'chāy dāghe'), ('چایِ داغ', 'chāy-e dāgh'), ('چای داغ نیست', 'chāy dāgh nist'), ('چای خوردم', 'chāy khordam')],
                   explain='chāy-e dāgh, with the ezafe, is just “hot tea.” The -e at the end is “is.”'),
                type_q('پریروز', 'pariruz', 'the day before yesterday'),
                read_q('کجا رفتی؟', 'kojā rafti?', ['kojā miri?', 'chi gofti?', 'key bargashti?']),
                build_q('I didn’t sleep well last night.', [('دیشب', 'dishab'), ('خوب', 'khub'), ('نخوابیدم', 'nakhābidam')]),
            ]},
            {'type': 'notebook', 'title': 'In your notebook', 'minutes': 10, 'print': True, 'tasks': [
                'Write ک and گ five times each in all their shapes.',
                'Make a table of twins: s (س ص ث), z (ز ذ ض ظ), t (ت ط), gh (غ ق), h (ح). Write one word you know for each letter.',
                'Write three ezafe pairs in phonetics: khune-ye bozorg / khune bozorge, and two of your own.',
                'Write a sick-day story in phonetics: when you got sick, what you did, what you forgot.',
            ]},
            {'type': 'talk', 'title': 'Talk with Mass', 'topic': 'How did you sleep?', 'openers': [
                P('دیشب خوب خوابیدی؟', 'dishab khub khābidi?', 'Did you sleep well last night?'),
                P('چی گرفتی؟', 'chi gerefti?', 'What did you get?'),
                P('یادت رفت؟', 'yādet raft?', 'Did you forget?'),
             ], 'practice': [opt('خوابیدم', 'khābidam'), opt('نخوابیدم', 'nakhābidam'), opt('گرفتم', 'gereftam'), opt('یادم رفت', 'yādam raft'), opt('سرما خوردم', 'sarmā khordam'), opt('پریروز', 'pariruz')],
             'massNote': 'Sam has learned khābidan and gereftan. Every morning this week, ask “dishab khub khābidi?” and make him answer with a full sentence.'},
        ],
    }


def day4():
    story, full = scene([
        ('', 'دوشنبه‌ست. سام و معصومه سرِ میزِ صبحونه‌ان.', 'doshanbe-st. sām-o ma’sume sar-e miz-e sobhune-an.', 'It’s Monday. Sam and Massoumeh are at the breakfast table.'),
        ('Mass', 'شنیدی؟', 'shenidi?', 'Did you hear?'),
        ('Sam', 'چیو؟', 'chiro?', 'Hear what?'),
        ('Mass', 'مهمونای همسایه… فهمیدم کی بودن!', 'mehmunā-ye hamsāye… fahmidam ki budan!', 'The neighbor’s guests… I found out who they were!'),
        ('Sam', 'خب؟ کی بودن؟', 'khob? ki budan?', 'Well? Who were they?'),
        ('Mass', 'مادرش و یه خانومِ جوون. خیلی قشنگ بود!', 'mādaresh-o ye khānum-e javun. kheyli ghashang bud!', 'His mother and a young woman. She was very pretty!'),
        ('Sam', 'از کجا فهمیدی؟', 'az kojā fahmidi?', 'How did you find out?'),
        ('Mass', 'از خانومِ طبقه‌ی پایین شنیدم.', 'az khānum-e tabaghe-ye pāyin shenidam.', 'I heard it from the lady downstairs.'),
        ('Sam', 'شاید دروغ می‌گه.', 'shāyad dorugh mige.', 'Maybe she’s lying.'),
        ('Mass', 'نه! خودم دیدم. جمعه با هم رفتن بیرون، همه‌ش خندیدن!', 'na! khodam didam. jome bā ham raftan birun, hamash khandidan!', 'No! I saw it myself. On Friday they went out together and laughed the whole time!'),
        ('Sam', 'پس به همسایه خوش گذشت!', 'pas be hamsāye khosh gozasht!', 'So the neighbor had a good time!'),
        ('Mass', 'آره. ولی به کسی نگو!', 'āre. vali be kasi nagu!', 'Yes. But don’t tell anyone!'),
    ])
    rudaki = [P('بوی جوی مولیان آید همی', 'bu-ye ju-ye muliyān āyad hami', 'The scent of the Muliyan stream comes to me,', v='f'),
              P('یاد یار مهربان آید همی', 'yād-e yār-e mehrabān āyad hami', 'the memory of a kind friend comes to me.', v='f')]
    gossip = [P('شنیدی؟', 'shenidi?', 'Did you hear?'), P('فهمیدی؟', 'fahmidi?', 'Did you find out? (also: did you get it?)'),
              P('کی بهت گفت؟', 'ki behet goft?', 'Who told you?'), P('خودم دیدم.', 'khodam didam.', 'I saw it myself.'),
              P('باورم نشد!', 'bāvaram nashod!', 'I couldn’t believe it!'), P('بعدش چی شد؟', 'ba’desh chi shod?', 'And then what happened?'),
              P('دروغ می‌گه!', 'dorugh mige!', 'She’s lying!'), P('نگفتم؟!', 'nagoftam?!', 'Didn’t I tell you?!')]
    return {
        'number': 4,
        'title': P('شنیدی؟', 'shenidi?', 'Did you hear?'),
        'subtitle': 'Story day: hear and find out, gossip kit part 3, and Rudaki on memory',
        'objective': 'Follow the third story, report what you heard and found out, and read Rudaki’s most famous couplet with a word-by-word key.',
        'newWordIds': ids('dorugh', 'bā ham', 'khosh gozasht', 'hamash'),
        'reviewWordIds': [RID['ghashang'], RID['javun']],
        'steps': [
            {'type': 'warmup', 'title': 'Warm-up: what do you remember?', 'minutes': 2, 'count': 8, 'instruction': 'Mixed: this week and older words.'},
            {'type': 'story', 'title': 'Story, episode 3: Did you hear?', 'minutes': 6, 'audio': full,
             'instruction': 'Last time, the neighbor walked in with a huge turkey, and he never has guests. Mass has done some research. Listen to the whole episode before reading.',
             'lines': story, 'questions': [
                 mc('Who were the neighbor’s guests?', ['his mother and a young woman', 'his brother', 'Sam’s mom', 'nobody came']),
                 mc('How did Mass find out?', ['The lady downstairs told her, and she saw them herself.', 'The neighbor told her.', 'Sam told her.', 'She guessed.']),
                 mc('What does Sam say when he doubts the story?', [('شاید دروغ می‌گه.', 'shāyad dorugh mige.'), ('خودم دیدم.', 'khodam didam.'), ('به کسی نگو!', 'be kasi nagu!'), ('شنیدی؟', 'shenidi?')]),
             ]},
            {'type': 'words', 'title': 'New words', 'minutes': 3, 'instruction': 'Four words for the aftermath. Dorugh is one of the oldest words in the language.'},
            {'type': 'verbs', 'title': 'Verb lab: hear and find out', 'minutes': 8, 'verbs': ['shenidan', 'fahmidan'],
             'intro': 'The two gossip verbs. <b>shenidan</b> (hear): past shenid, present shenav, which speech squeezes to mishnavam. <b>fahmidan</b> means both understand and find out: fahmidi? is “did you get it?” and also “did you hear the news?” Your most useful sentence with Mass may be <b>nafahmidam</b>, I didn’t understand. Then: dobāre begu.',
             'quiz': [conj('shenidan', 'shenidan', 'past', 1), conj('fahmidan', 'fahmidan', 'past', 0), conj('fahmidan', 'fahmidan', 'neg_past', 0),
                      conj('shenidan', 'shenidan', 'neg_past', 0), conj('fahmidan', 'fahmidan', 'present', 1), conj('shenidan', 'shenidan', 'present', 0),
                      conj('fahmidan', 'fahmidan', 'past', 5), conj('shenidan', 'shenidan', 'past', 5)]},
            {'type': 'gossip', 'title': 'Gossip kit, part 3', 'minutes': 3,
             'intro': 'Part 1 pointed. Part 2 carried the news. Part 3 is the aftermath: who heard what, who saw it, and whether to believe it.',
             'phrases': gossip,
             'proverb': P('دروغگو کم‌حافظه است.', 'dorughgu kam-hāfeze ast.', 'A liar has a short memory.'),
             'tip': 'Past-tense gossip needs a source. Shenidam (I heard) protects you. Khodam didam (I saw it myself) is for when you’re sure.'},
            {'type': 'verse', 'title': 'Rudaki on memory', 'minutes': 4, 'poet': 'Rudaki of Samarkand, 10th century',
             'lines': rudaki,
             'gloss': [opt('بو', 'bu', 'scent'), opt('ـی', '-ye', 'of'), opt('جوی', 'ju', 'stream'), opt('مولیان', 'muliyān', 'the Muliyan, a stream at Bukhara'),
                       opt('آید', 'āyad', 'comes (old form of miyād)'), opt('همی', 'hami', 'keeps (old marker of ongoing action)'),
                       opt('یاد', 'yād', 'memory'), opt('یار', 'yār', 'friend, beloved'), opt('مهربان', 'mehrabān', 'kind')],
             'note': 'Rudaki is called the father of Persian poetry. The story goes that the emir of Bukhara stayed away so long, summering in Herat, that his homesick courtiers paid Rudaki to bring him home. Rudaki sang this poem, and the emir rode for Bukhara at once, without stopping to put on his boots. Look at hami: a thousand years ago it marked an action in progress, and over the centuries it wore down to mi-, the mi- in every present-tense verb you say. And yād is the same yād as in yādam raft: my memory went.'},
            {'type': 'roots', 'title': 'Word stories: -stān, the place of', 'minutes': 3,
             'intro': '-stān means the place where something is, or where there’s a lot of it. It names seasons, buildings, gardens, and countries.',
             'items': [
                 {'word': P('تابستون', 'tābestun', 'summer'), 'parts': [opt('تاب', 'tāb', 'heat, shine'), opt('ستان', 'stān', 'place of')], 'story': 'The season of heat. Written tābestān; spoken, with ān → un, tābestun.'},
                 {'word': P('زمستون', 'zemestun', 'winter'), 'parts': [opt('زم', 'zem', 'cold (an ancient word)'), opt('ستان', 'stān', 'place of')], 'story': 'The season of cold. Zem survives almost nowhere else.'},
                 {'word': P('بیمارستان', 'bimārestān', 'hospital'), 'parts': [opt('بیمار', 'bimār', 'sick'), opt('ستان', 'stān', 'place of')], 'story': 'The place of the sick.'},
                 {'word': P('گلستان', 'golestān', 'rose garden'), 'parts': [opt('گل', 'gol', 'flower, rose'), opt('ستان', 'stān', 'place of')], 'story': 'The place of roses. Also the title of Saadi’s great book, which you’ll meet in Chapter 8.'},
                 {'word': P('کودکستان', 'kudakestān', 'kindergarten'), 'parts': [opt('کودک', 'kudak', 'child'), opt('ستان', 'stān', 'place of')], 'story': 'The place of children.'},
                 {'word': P('انگلستان', 'engelestān', 'England'), 'parts': [opt('انگلیس', 'engelis', 'English'), opt('ستان', 'stān', 'place of')], 'story': 'And countries: Afghānestān, Pākestān, Kordestān, Engelestān.'},
             ]},
            {'type': 'check', 'title': 'Day 4 check', 'minutes': 4, 'questions': [
                conj('shenidan', 'shenidan', 'past', 1),
                conj('fahmidan', 'fahmidan', 'neg_past', 0),
                mc('Whisper “Who told you?”', [('کی بهت گفت؟', 'ki behet goft?'), ('کی گفتی؟', 'key gofti?'), ('چی شنیدی؟', 'chi shenidi?'), ('کی اومد؟', 'ki umad?')]),
                listen_q('خودم دیدم', 'khodam didam', 'I saw it myself.', ['I heard it.', 'I found out.', 'I didn’t see it.']),
                read_q('دروغ', 'dorugh', ['dorost', 'dur', 'dāru']),
                mc('In Rudaki’s couplet, hami is the ancestor of…', [('می‌', 'mi-'), ('هم', 'ham'), ('همه', 'hame'), ('همیشه', 'hamishe')],
                   explain='hami → mi-: the present-tense prefix in miram, mikhoram, midunam.'),
                build_q('On Friday they laughed the whole time.', [('جمعه', 'jome'), ('همه‌ش', 'hamash'), ('خندیدن', 'khandidan')]),
            ]},
            {'type': 'notebook', 'title': 'In your notebook', 'minutes': 10, 'print': True, 'tasks': [
                'Copy Rudaki’s couplet in phonetics with the English under it. Circle both hami and write “→ mi-” above them.',
                'Add the -stān family to “Word stories.”',
                'Write gossip kit part 3 in phonetics. Mark three for this weekend.',
                'Write the neighbor’s story so far (episodes 1 to 3) in five phonetic sentences, in the past tense.',
                'In script: دروغ، خوش گذشت، فارسی، عاشقتم. Every letter is yours.',
            ]},
            {'type': 'talk', 'title': 'Talk with Mass', 'topic': 'The news this week', 'openers': [
                P('شنیدی؟', 'shenidi?', 'Did you hear?'),
                P('چی شد؟', 'chi shod?', 'What happened?'),
                P('کی بهت گفت؟', 'ki behet goft?', 'Who told you?'),
             ], 'practice': [opt('شنیدم', 'shenidam'), opt('فهمیدم', 'fahmidam'), opt('نفهمیدم', 'nafahmidam'), opt('خودم دیدم', 'khodam didam'), opt('بعدش چی شد؟', 'ba’desh chi shod?')],
             'massNote': 'Sam has learned shenidan and fahmidan. Tell him one real piece of family news, and let him keep asking “ba’desh chi shod?” until the story runs out.'},
        ],
    }


def day5():
    secret = [P('صبح بخیر!', 'sobh bekheyr!', 'Good morning!'), P('چطوری؟', 'chetori?', 'How are you?'),
              P('عزیزم', 'azizam', 'my dear'), P('عاشقتم', 'āsheghetam', 'I’m in love with you'),
              P('قربونت برم', 'ghorbunet beram', 'my love (literally “may I be sacrificed for you”)'), P('کجا رفتی؟', 'kojā rafti?', 'Where did you go?'),
              P('خوش گذشت؟', 'khosh gozasht?', 'Did you have fun?'), P('خداحافظ', 'khodāhāfez', 'Goodbye')]
    return {
        'number': 5,
        'title': P('هفته‌ی پیش', 'hafte-ye pish', 'Last week'),
        'subtitle': 'Review day: eight past-tense verbs, 30 letters, and the -ār family',
        'objective': 'Tell last week in order, conjugate this week’s verbs on demand, and read secret messages with 30 letters.',
        'newWordIds': [],
        'reviewWordIds': [RID['gozashte'], RID['pārsāl']],
        'steps': [
            {'type': 'warmup', 'title': 'Warm-up: the whole week', 'minutes': 3, 'count': 10, 'chapterOnly': True, 'instruction': 'Ten words from this chapter, shuffled.'},
            {'type': 'earmix', 'title': 'Ear gym: mixed review', 'minutes': 4,
             'instruction': 'sh against s, past against present at speed, and the ezafe against “is,” shuffled together.', 'rounds': 10},
            {'type': 'verbgym', 'title': 'Verb gym: this week’s eight', 'minutes': 8, 'count': 14,
             'verbs': ['kharidan', 'bargashtan', 'pokhtan', 'avordan', 'khabidan', 'gereftan', 'shenidan', 'fahmidan'],
             'instruction': 'Random persons, tenses, and verbs. The past should feel easy by now; the present stems are the real test.'},
            {'type': 'secret', 'title': 'Secret messages', 'minutes': 5,
             'instruction': 'Thirty letters. Every one in these is yours. Read each out loud, then tap to check. Several are worth reading to Mass.',
             'items': secret},
            {'type': 'roots', 'title': 'Word stories: the past stem becomes a noun', 'minutes': 4,
             'intro': 'Add -ār to a past stem and you get a noun: the thing that was done, or the one who does it.',
             'items': [
                 {'word': P('گفتار', 'goftār', 'speech, words'), 'parts': [opt('گفت', 'goft', 'said'), opt('ار', 'ār', '-ing, the thing')], 'story': 'What was said.'},
                 {'word': P('رفتار', 'raftār', 'behavior'), 'parts': [opt('رفت', 'raft', 'went'), opt('ار', 'ār', 'the way of')], 'story': 'How you go is how you behave.'},
                 {'word': P('دیدار', 'didār', 'a meeting, a visit'), 'parts': [opt('دید', 'did', 'saw'), opt('ار', 'ār', 'the act of')], 'story': 'Be omid-e didār, “in hope of seeing you,” is a warm goodbye.'},
                 {'word': P('کردار', 'kerdār', 'deeds'), 'parts': [opt('کرد', 'kerd', 'did (old form of kard)'), opt('ار', 'ār', 'the thing')], 'story': 'The old Zoroastrian motto is pendār-e nik, goftār-e nik, kerdār-e nik: good thoughts, good words, good deeds.'},
                 {'word': P('خریدار', 'kharidār', 'buyer, customer'), 'parts': [opt('خرید', 'kharid', 'bought'), opt('ار', 'ār', 'the one who')], 'story': 'The one who buys.'},
                 {'word': P('خواستگار', 'khāstgār', 'suitor'), 'parts': [opt('خواست', 'khāst', 'wanted'), opt('گار', 'gār', 'the one who')], 'story': 'A cousin suffix, -gār. The one who wanted. Khāstegāri is the formal visit where a suitor’s family asks for the bride. Ask Mass how it’s done.'},
             ]},
            {'type': 'check', 'title': 'Chapter 3 check', 'minutes': 5, 'questions': [
                conj('kharidan', 'kharidan', 'past', 0), conj('bargashtan', 'bargashtan', 'past', 3), conj('pokhtan', 'pokhtan', 'past', 2),
                conj('avordan', 'avordan', 'imperative', 0), conj('khabidan', 'khabidan', 'past', 1), conj('gereftan', 'gereftan', 'past', 0),
                conj('shenidan', 'shenidan', 'past', 1), conj('fahmidan', 'fahmidan', 'neg_past', 0),
                listen_q('اول رفتیم پارک، بعدش یهو برف اومد', 'avval raftim pārk, ba’desh yeho barf umad', 'First we went to the park, then suddenly it snowed.',
                         ['First it snowed, then we went to the park.', 'We’re going to the park, and it’s snowing.', 'We didn’t go to the park because it snowed.']),
                read_q('خداحافظ', 'khodāhāfez', ['khodā', 'hāfez', 'khoshhāl']),
                build_q('First I cooked, then I slept.', [('اول', 'avval'), ('پختم', 'pokhtam'), ('بعدش', 'ba’desh'), ('خوابیدم', 'khābidam')]),
            ]},
            {'type': 'notebook', 'title': 'In your notebook', 'minutes': 12, 'print': True, 'tasks': [
                'From memory, write all 30 letters you know. Then check against the dashboard.',
                'Write the eight secret messages in script, with phonetics under each.',
                'Write last week in phonetics, one sentence a day from shanbe to jome, all in the past tense.',
                'One page, from memory: the past of all eight verbs for “I” and “we.” Then the present for “I.” Mark the present stems that surprised you.',
                'Add the -ār family to “Word stories.”',
            ]},
            {'type': 'talk', 'title': 'Talk with Mass', 'topic': 'How was your week?', 'openers': [
                P('هفته‌ی پیش چی کار کردی؟', 'hafte-ye pish chi kār kardi?', 'What did you do last week?'),
                P('کجا رفتی؟', 'kojā rafti?', 'Where did you go?'),
                P('خوش گذشت؟', 'khosh gozasht?', 'Did you have fun?'),
             ], 'practice': [opt('اول', 'avval'), opt('بعدش', 'ba’desh'), opt('یهو', 'yeho'), opt('آخرش', 'ākharesh'), opt('خوش گذشت', 'khosh gozasht'), opt('یادم رفت', 'yādam raft')],
             'massNote': 'Sam can tell a story in the past now. Ask him about last week and let him talk for two minutes without helping. Then tell him one thing he got wrong.'},
            {'type': 'teach', 'title': 'Teach the girls: raftam bāzār',
             'game': 'The memory game “I went to the market and bought…” Each person repeats the whole list and adds one thing: raftam bāzār, ye sib kharidam. Raftam bāzār, ye sib-o ye moz kharidam… Whoever forgets is out. Use English for things they don’t know yet; swap in Persian as you learn it.',
             'items': [P('رفتم بازار…', 'raftam bāzār…', 'I went to the market…'), P('یه سیب خریدم.', 'ye sib kharidam.', 'I bought an apple.'),
                       P('یه موز', 'ye moz', 'a banana'), P('یه نون', 'ye nun', 'a bread'), P('یه بستنی', 'ye bastani', 'an ice cream'),
                       P('یادت رفت!', 'yādet raft!', 'You forgot!')]},
            {'type': 'massvoice', 'title': 'Optional: Mass’s voice', 'minutes': 0,
             'instruction': 'If Mass is willing, ask her to record these on her phone at her normal speed. The past tense at her tempo is the thing to train.',
             'items': [P('کجا رفتی؟', 'kojā rafti?', 'Where did you go?'), P('چی خریدی؟', 'chi kharidi?', 'What did you buy?'),
                       P('دیشب خوب خوابیدی؟', 'dishab khub khābidi?', 'Did you sleep well last night?'), P('یادت رفت؟', 'yādet raft?', 'Did you forget?'),
                       P('شنیدی؟', 'shenidi?', 'Did you hear?'), P('بعدش چی شد؟', 'ba’desh chi shod?', 'And then what happened?'),
                       P('خوش گذشت؟', 'khosh gozasht?', 'Did you have fun?'), P('همیشه می‌گی فردا!', 'hamishe migi fardā!', 'You always say tomorrow!')]},
        ],
    }


def chapter():
    days = [day1(), day2(), day3(), day4(), day5()]
    labels = [
        P('بیار!', 'biyār!', 'bring it! (fridge)'), P('بپز!', 'bepaz!', 'cook! (stove)'), P('خوشمزه!', 'khoshmaze!', 'delicious! (stove)'),
        P('سیر شدم.', 'sir shodam.', 'I’m full. (dining table)'), P('کثیف', 'kasif', 'dirty (laundry basket)'), P('تمیز', 'tamiz', 'clean (dish rack)'),
        P('دارو', 'dāru', 'medicine (medicine cabinet)'), P('بخواب!', 'bekhāb!', 'sleep! (bedroom door)'), P('دوش بگیر!', 'dush begir!', 'take a shower! (bathroom)'),
        P('یادت نره!', 'yādet nare!', 'don’t forget! (front door)'), P('کاپشن', 'kāpshen', 'jacket (coat hooks)'), P('کجا رفتی؟', 'kojā rafti?', 'where did you go? (front door)'),
        P('برگرد!', 'bargard!', 'come back! (front door, inside)'), P('با هم', 'bā ham', 'together (family photo)'), P('خوش گذشت؟', 'khosh gozasht?', 'did you have fun? (backpacks)'),
        P('شنیدی؟', 'shenidi?', 'did you hear? (window)'),
    ]
    weekend = [
        {'day': 'Saturday', 'topic': 'The best part of last week', 'openers': [
            P('هفته‌ی پیش چی کار کردی؟', 'hafte-ye pish chi kār kardi?', 'What did you do last week?'),
            P('بهترین روزت کدوم بود؟', 'behtarin ruzet kodum bud?', 'Which was your best day?'),
            P('چرا؟', 'cherā?', 'Why?')],
         'practice': [opt('رفتیم', 'raftim'), opt('خریدیم', 'kharidim'), opt('پختیم', 'pokhtim'), opt('با هم', 'bā ham'), opt('خیلی خوش گذشت', 'kheyli khosh gozasht')],
         'massNote': 'Ask Sam about his best day last week, then tell him yours. Use only the past tense.'},
        {'day': 'Sunday', 'topic': 'Tell the family about Thanksgiving', 'openers': [
            P('پنج‌شنبه مهمون داشتیم.', 'panjshanbe mehmun dāshtim.', 'We had guests on Thursday.'),
            P('من بوقلمون پختم!', 'man bughalamun pokhtam!', 'I cooked the turkey!'),
            P('خیلی خوش گذشت.', 'kheyli khosh gozasht.', 'We had a great time.')],
         'practice': [opt('پختم', 'pokhtam'), opt('آوردن', 'āvordan'), opt('خوشمزه بود', 'khoshmaze bud'), opt('همه سیر شدن', 'hame sir shodan')],
         'massNote': 'If you call your family this weekend, hand Sam the phone for one minute. He can now tell them what we did for Thanksgiving.'},
    ]
    return {
        'number': 3,
        'season': 1,
        'week': '2026-11-30',
        'title': P('هفته‌ی پیش', 'hafte-ye pish', 'Last week'),
        'description': 'Telling what happened. The past tense in depth, eight new verbs, how to tell a story in order, and ten more letters, leaving two.',
        'objectives': [
            'Tell what you did last week in order: avval, ba’desh, yeho, ākharesh.',
            'Find the past stem of any verb, and conjugate eight new verbs (buy, come back, cook, bring, sleep, get, hear, find out) in present and past.',
            'Hear sh against s, past against present at speed, and the ezafe against “is.”',
            'Read and write 10 more letters (ص ض ط ظ ع غ ف ق ک گ): 30 of 32, enough to read فارسی and عاشقتم.',
            'Add gossip kit part 3, and play “raftam bāzār” with the girls.',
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
    norm = lambda s: ''.join(c for c in s if '؀' <= c <= 'ۿ' and c not in 'ًٌٍَُِّْٰ‌،؛؟ـ')  # noqa: E731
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
                if not var or q['person'] >= len(var[q['tense']]):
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
    write_json('data/chapter-3.json', ch)
    sync_word_list(NEW, chapter=3, theme='Last Week')
    save_manifest()
