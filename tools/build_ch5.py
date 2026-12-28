"""Build Chapter 5 ("Family photos"), the verb bank, and the audio manifest.

Run from the project root:  python3 tools/build_ch5.py
Then generate audio:          .venv/bin/python tools/gen_audio.py

Step types that start here: possess (my/your/his tables), decode (reading without vowels),
rhythm (a poem's long and short beats), speak (unscripted, timed, recorded).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import P, PERSONS, concat, form, write_json, save_manifest, reset_voices, sync_word_list, ROOT  # noqa: E402
from verbs import build_verbs  # noqa: E402

WORDS = json.load(open(os.path.join(ROOT, 'data', 'words.json')))
KNOWN_LETTERS = ['ا', 'آ', 'ب', 'پ', 'ت', 'ث', 'ن', 'ی', 'د', 'ر', 'و',      # Chapter 1
                 'ز', 'ذ', 'ژ', 'ج', 'چ', 'ح', 'خ', 'س', 'ش', 'م',           # Chapter 2
                 'ص', 'ض', 'ط', 'ظ', 'ع', 'غ', 'ف', 'ق', 'ک', 'گ',           # Chapter 3
                 'ل', 'ه', 'ء', 'ئ']                                         # Chapter 4: the alphabet is complete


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
    """lines: (speaker, fa, tr, en). Mass = Dilara, Sam = Farid, Shirin = Dilara, slower."""
    out = []
    for spk, fa, tr, en in lines:
        item = P(fa, tr, en, v={'Mass': 'd', 'Sam': 'f'}.get(spk, 'd'), rate='-12%' if spk == 'Shirin' else None)
        if spk:
            item['speaker'] = spk
        out.append(item)
    return out, concat([l['audio'] for l in out], gap=0.6)


def pair(a, b, contrast):
    """a, b: (fa, tr, en) or (fa, tr, en, say), where say is the spelling to feed the voice."""
    def side(x):
        return P(*x[:3], say=x[3] if len(x) > 3 else None, both=True)
    return {'a': side(a), 'b': side(b), 'contrast': contrast}


def conj(verb, variant, tense, person):
    return {'type': 'conj', 'verb': verb, 'variant': variant, 'tense': tense, 'person': person}


def opt(fa, tr, en=None):
    return P(fa, tr, en, audio=False)


def read_q(fa, answer, others, explain=None, en=None, say=None):
    """say: the spelling to feed the voice when the bare script (what Sam reads) is ambiguous."""
    q = {'type': 'read', 'item': P(fa, answer, en, say=say), 'options': [answer] + others, 'answer': 0}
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


def listen_q(fa, tr, en, others, rate=None):
    return {'type': 'listen', 'item': P(fa, tr, en, rate=rate), 'options': [en] + others, 'answer': 0}


def type_q(fa, tr, en):
    return {'type': 'type', 'item': P(fa, tr, en), 'prompt': 'Type what you hear, in English letters.'}


def build_q(en, tiles):
    return {'type': 'build', 'en': en, 'tiles': [opt(*t) for t in tiles]}


def card(fa, see, *readings, note=None):
    """A decoding card: the bare script, what the letters give you, then the word (or the two words) it can be.
    readings: (fa, tr, en) or (fa, tr, en, say), where say is the marked spelling for the voice."""
    d = {'fa': fa, 'see': see, 'items': [P(*r[:3], say=r[3] if len(r) > 3 else None) for r in readings]}
    if note:
        d['note'] = note
    return d


# ── Possession ─────────────────────────────────────────────
OWNERS = [('من', 'man', 'my'), ('تو', 'to', 'your'), ('اون', 'un', 'his / her'), ('ما', 'mā', 'our'), ('شما', 'shomā', 'your (polite/plural)'), ('اونا', 'unā', 'their')]


def noun(label, note, short, glue):
    """short: six rows of spoken | phonetics | written | phonetics, endings in [brackets].
    glue: (script, phonetics with [-e] or [-ye], written script, written phonetics) of the long way."""
    fa, tr, en = label
    rows = [[c.strip() for c in r.split('|')] for r in short.strip().splitlines()]
    assert len(rows) == 6, label
    g, gtr, gw, gwtr = glue
    return {
        'label': P(fa, tr, en), 'note': note,
        'short': [form(f, t, w, wt, f'{o[2]} {en}') for (f, t, w, wt), o in zip(rows, OWNERS)],
        'long': [form(f'{g} {o[0]}', f'{gtr} {o[1]}', f'{gw} {o[0]}' if gw else None, f'{gwtr} {o[1]}' if gw else None, f'{o[2]} {en}') for o in OWNERS],
    }


def feet(text):
    """'YU so FE gom | GASH te BA ...': capitals mark the long syllables, | splits the feet."""
    out = []
    for foot in text.split('|'):
        out.append([[s.lower(), 1 if s != s.lower() else 0] for s in foot.split()])
    return out


# ── Words ──────────────────────────────────────────────────
NEW = [
    # Day 1: the album
    word(1072, 'آلبوم', 'ālbom', 'photo album', root='From French album, like so much of early photography in Iran. Nāser al-Din Shah, the fourth Qajar king, got so hooked on the camera that he took pictures and captioned them himself.',
         ex=P('آلبومو بیار!', 'ālbomo biyār!', 'Bring the album!')),
    word(1073, 'عروسی', 'arusi', 'wedding', root='arus (bride) + -i: the bride thing. The groom, dāmād, doesn’t get a mention. Dāmād also means son-in-law: that’s you.',
         ex=P('عروسیِ ما خیلی خوش گذشت.', 'arusi-ye mā kheyli khosh gozasht.', 'Our wedding was a great time.')),
    word(1074, 'وسط', 'vasat', 'the middle; in the middle', ex=P('من اون وسطم.', 'man un vasatam.', 'I’m there in the middle.')),
    word(1075, 'یادش بخیر', 'yādesh bekheyr', 'those were the days', root='yād (memory) + -esh (its) + bekheyr (in goodness): may its memory be good. The same bekheyr as in sobh bekheyr. Say it with a sigh, over any old photo.',
         ex=P('یادش بخیر، چه جشنی بود!', 'yādesh bekheyr, che jashni bud!', 'Those were the days. What a party!')),
    # Day 2: whose is it?
    word(1076, 'مالِ', 'māl-e', 'belonging to; (someone’s) own', root='māl (property) + the ezafe. Māl-e man, “property of me,” is the way to say “mine.” It never stands alone: it always needs an owner after it.',
         ex=P('این مالِ منه.', 'in māl-e mane.', 'This is mine.')),
    word(1077, 'انار', 'anār', 'pomegranate', root='The red heart of the Yalda table, native to Iran. You’ve had the word since Mango, inside robb-e anār, pomegranate paste.',
         ex=P('انار دوست داری؟', 'anār dust dāri?', 'Do you like pomegranate?')),
    word(1078, 'هندونه', 'hendune', 'watermelon', w='هندوانه', wtr='hendevāne', root='From Hend, India: the Indian fruit. One slice on Yalda night is supposed to protect you from the heat of next summer.',
         ex=P('هندونه شیرینه.', 'hendune shirine.', 'The watermelon is sweet.')),
    word(1079, 'آجیل', 'ājil', 'mixed nuts and dried fruit', ex=P('یه کم آجیل بخور.', 'ye kam ājil bokhor.', 'Have some nuts.')),
    # Day 3: who does she look like?
    word(1080, 'چشم', 'cheshm', 'eye', root='Written chashm, said cheshm. Said the old way, chashm! is also an answer: “on my eye,” meaning yes, right away. It’s what a polite child says, or a wise husband.',
         ex=P('چشماش قهوه‌ایه.', 'cheshmāsh ghahve’ie.', 'Her eyes are brown.')),
    word(1081, 'مو', 'mu', 'hair', ex=P('موهات قشنگه.', 'muhāt ghashange.', 'Your hair is pretty.')),
    word(1082, 'بچگی', 'bachchegi', 'childhood', root='bachche (child) + -gi (-ness). The g isn’t decoration; it’s a letter that died a thousand years ago and comes back only here. The story is on Day 5.',
         ex=P('این عکسِ بچگیِ منه.', 'in aks-e bachchegi-ye mane.', 'This is a picture of me as a kid.')),
    word(1083, 'مثلِ', 'mesl-e', 'like, the same as', root='From Arabic mesl (likeness). Masalan (for example), which you know, is its cousin: “by way of likeness.”',
         ex=P('مثلِ بابات حرف می‌زنی.', 'mesl-e bābāt harf mizani.', 'You talk like your dad.')),
    word(1084, 'قربونش برم', 'ghorbunesh beram', 'I adore her / him; (over a cute baby) I could eat her up', root='ghorbun (sacrifice) + -esh (her) + beram (that I go): may I go be her sacrifice. It’s your Chapter 4 subjunctive, making a wish. To Mass, in person, it’s ghorbunet beram.',
         w='قربانش بروم', wtr='ghorbānash beravam', ex=P('ببینش! قربونش برم!', 'bebinesh! ghorbunesh beram!', 'Look at her! I could eat her up!')),
    # Day 4: the guest
    word(1085, 'فال', 'fāl', 'a fortune, an omen', root='An omen, a sign. You “take” one: fāl gereftan. Fāl-e Hafez is a page of poems; fāl-e ghahve is the coffee grounds at the bottom of your cup.',
         ex=P('فالت خوب بود!', 'fālet khub bud!', 'Your fāl was a good one!')),
    word(1086, 'نیت', 'niyyat', 'a silent wish; an intention', root='From Arabic. Niyyat kon! is the first step of every fāl: hold one wish in your head, and keep it to yourself.',
         ex=P('اول نیت کن!', 'avval niyyat kon!', 'First make a wish!')),
    word(1087, 'مادرزن', 'mādarzan', 'mother-in-law (your wife’s mother)', root='mādar (mother) + zan (wife, woman). No ezafe: the two words have fused into one. Persian does this with the whole family: pedarzan, khāharzan, barādarzan.',
         ex=P('مادرزنم ایرانیه.', 'mādarzanam irānie.', 'My mother-in-law is Iranian.')),
    word(1088, 'مادرشوهر', 'mādarshohar', 'mother-in-law (your husband’s mother)', root='mādar + shohar (husband). Where English has one mother-in-law, Persian has two, and half of all Iranian television is about this one.',
         ex=P('مادرشوهرت زنگ زد.', 'mādarshoharet zang zad.', 'Your mother-in-law called.')),
]

REVIEW = [
    review('عکس', 'aks', 'picture, photo'),
    review('خاله', 'khāle', 'aunt (mother’s sister)'),
    review('عمو', 'amu', 'uncle (father’s brother)'),
    review('خانواده', 'khānevāde', 'family'),
    review('بچه', 'bachche', 'child'),
    review('دختر', 'dokhtar', 'daughter; girl'),
    review('پسر', 'pesar', 'son; boy'),
    review('دوربین', 'durbin', 'camera; binoculars'),
    review('پنجره', 'panjere', 'window'),
    review('مهمون', 'mehmun', 'guest', w='مهمان', wtr='mehmān'),
    review('مهربون', 'mehrabun', 'kind', w='مهربان', wtr='mehrabān'),
    review('دنیا', 'donyā', 'world'),
    review('مادربزرگ', 'mādarbozorg', 'grandmother'),
]
RID = {r['tr']: r['id'] for r in REVIEW}
NID = {w['tr']: w['id'] for w in NEW}


def ids(*trs):
    return [NID[t] for t in trs]


# ── Days ───────────────────────────────────────────────────
POSSESS_INTRO = ('<b>Two ways to own something.</b> The long way is the <b>ezafe</b>, the little -e from Chapter 3: thing + -e + owner. <b>māmān-e man</b> is “the mom of me.” The short way is an <b>ending</b> on the thing itself: <b>māmānam</b>, my mom.<br><br>'
                 'The first ending, <b>-am</b>, looks just like the one on your verbs. The rest are their own set: <b>-et</b>, <b>-esh</b>, <b>-emun</b>, <b>-etun</b>, <b>-eshun</b>. '
                 'You’ve been using them since Chapter 1: hāl<b>et</b> chetore? (how is <i>your</i> state?), ākhar<b>esh</b> (the end of <i>it</i>), lebās<b>et</b> ghashange.<br><br>'
                 'Which way do people choose? The ending, nearly always. The long way is for a named owner (māmān-e Sām) or for pointing a finger: māmān-e <i>man</i>, not yours.<br><br>'
                 'What changes is only the join, and that depends on how the word ends: a consonant (māmān), a long vowel (bābā), or the final -e (khune).')

NOUNS = lambda: [  # noqa: E731
    noun(('مامان', 'māmān', 'mom'), 'Ends in a consonant: the ending goes straight on. Most words work this way.', '''
مامانم | māmān[am] | مامانم | māmān[am]
مامانت | māmān[et] | مامانت | māmān[at]
مامانش | māmān[esh] | مامانش | māmān[ash]
مامانمون | māmān[emun] | مامانمان | māmān[emān]
مامانتون | māmān[etun] | مامانتان | māmān[etān]
مامانشون | māmān[eshun] | مامانشان | māmān[eshān]''', ('مامانِ', 'māmān[-e]', None, None)),
    noun(('بابا', 'bābā', 'dad'), 'Ends in a long ā: the ending loses its own vowel. Every plural in -ā does the same: aksām (my photos), bachchehāmun (our kids).', '''
بابام | bābā[m] | بابایم | bābā[yam]
بابات | bābā[t] | بابایت | bābā[yat]
باباش | bābā[sh] | بابایش | bābā[yash]
بابامون | bābā[mun] | بابایمان | bābā[yemān]
باباتون | bābā[tun] | بابایتان | bābā[yetān]
باباشون | bābā[shun] | بابایشان | bābā[yeshān]''', ('بابای', 'bābā[-ye]', None, None)),
    noun(('خونه', 'khune', 'house'), 'Ends in the vowel e, written ه: the e melts, and a takes over the whole row. The same thing happens to khāle (khālam, my aunt) and hame (hamash, all of it).', '''
خونه‌م | khun[am] | خانه‌ام | khāne[-am]
خونه‌ت | khun[at] | خانه‌ات | khāne[-at]
خونه‌ش | khun[ash] | خانه‌اش | khāne[-ash]
خونه‌مون | khun[amun] | خانه‌مان | khāne[-mān]
خونه‌تون | khun[atun] | خانه‌تان | khāne[-tān]
خونه‌شون | khun[ashun] | خانه‌شان | khāne[-shān]''', ('خونه‌ی', 'khune[-ye]', 'خانه‌ی', 'khāne[-ye]')),
]


def day1():
    lines, full = scene([
        ('Sam', 'آلبومِ عروسیمونو پیدا کردم!', 'ālbom-e arusimuno peydā kardam!', 'I found our wedding album!'),
        ('Mass', 'وای، یادش بخیر! بذار ببینم.', 'vāy, yādesh bekheyr! bezār bebinam.', 'Oh, those were the days! Let me see.'),
        ('Sam', 'این کیه؟ این آقا، وسط.', 'in kie? in āghā, vasat.', 'Who’s this? This man, in the middle.'),
        ('Mass', 'عموی توئه! یادت رفت؟', 'amu-ye to-e! yādet raft?', 'He’s your uncle! Did you forget?'),
        ('Sam', 'راست می‌گی! پس این خانوم کیه؟', 'rāst migi! pas in khānum kie?', 'You’re right! Then who’s this lady?'),
        ('Mass', 'خاله‌مه! خیلی رقصید!', 'khālame! kheyli raghsid!', 'That’s my aunt! She danced so much!'),
        ('Sam', 'مامانم کجاست؟', 'māmānam kojāst?', 'Where’s my mom?'),
        ('Mass', 'مامانت داره عکس می‌گیره!', 'māmānet dāre aks migire!', 'Your mom’s taking the picture!'),
    ])
    return {
        'number': 1,
        'title': P('این کیه؟', 'in kie?', 'Who’s this?'),
        'subtitle': 'My, your, his, ours: the endings that own things',
        'objective': 'Say who’s who in a photo, put my, your, and his on any noun, read words with no vowels showing, and speak for 30 seconds with no script.',
        'newWordIds': ids('ālbom', 'arusi', 'vasat', 'yādesh bekheyr'),
        'reviewWordIds': [RID['aks'], RID['khāle'], RID['amu'], RID['khānevāde']],
        'steps': [
            {'type': 'warmup', 'title': 'Warm-up: what do you remember?', 'minutes': 2, 'count': 6,
             'instruction': 'New chapter. Old words first.'},
            {'type': 'listen', 'title': 'Listen first', 'minutes': 3, 'audio': full,
             'instruction': 'Sam has found the wedding album. Play it twice before you look. The English is hidden: tap a line to reveal it.',
             'lines': lines},
            {'type': 'words', 'title': 'New words', 'minutes': 3, 'instruction': 'Four words for turning pages and sighing.'},
            {'type': 'possess', 'title': 'Word lab: my, your, his', 'minutes': 8, 'intro': POSSESS_INTRO, 'nouns': NOUNS(),
             'quiz': [
                 mc('“My mom” is…', [('مامانم', 'māmānam'), ('مامانت', 'māmānet'), ('مامانش', 'māmānesh'), ('مامانمون', 'māmānemun')]),
                 mc('“His dad” is…', [('باباش', 'bābāsh'), ('بابات', 'bābāt'), ('باباشون', 'bābāshun'), ('بابام', 'bābām')],
                    explain='After ā, the ending drops its vowel: bābā + -esh → bābāsh.'),
                 mc('“Our house” is…', [('خونه‌مون', 'khunamun'), ('خونه‌تون', 'khunatun'), ('خونه‌م', 'khunam'), ('خونه‌شون', 'khunashun')],
                    explain='khune + -emun: the e gives way, khunamun.'),
                 mc('“Your aunt” (to Mass) is…', [('خاله‌ت', 'khālat'), ('خاله‌م', 'khālam'), ('خاله‌ش', 'khālash'), ('خاله‌تون', 'khālatun')],
                    explain='khāle works like khune: khālat. Khālatun would be polite, or for more than one person.'),
                 mc('“Sam’s mom” is…', [('مامانِ سام', 'māmān-e sām'), ('سام مامان', 'sām māmān'), ('مامانش سام', 'māmānesh sām'), ('سامِ مامان', 'sām-e māmān')],
                    explain='Thing first, owner second, -e between them.'),
                 mc('What does this mean?', ['the house of my friend’s mother', 'my friend’s house and mother', 'my mother’s friend’s house', 'my friend’s mother is home'],
                    item=P('خونه‌ی مامانِ دوستم', 'khune-ye māmān-e dustam', None),
                    explain='An ezafe chain. Each -e means “of,” so read it left to right in the phonetics: house, of mother, of my friend.'),
             ]},
            {'type': 'ear', 'title': 'Ear gym: whose?', 'minutes': 3,
             'instruction': 'The owner is one small sound at the very end of the word, the part English ears throw away. Don’t throw it away: māmānam is my mom, māmānet is yours.',
             'pairs': [pair(('مامانم', 'māmānam', 'my mom'), ('مامانت', 'māmānet', 'your mom'), 'my / your'),
                       pair(('باباش', 'bābāsh', 'his dad'), ('باباشون', 'bābāshun', 'their dad'), 'his / their'),
                       pair(('خونه‌مون', 'khunamun', 'our house'), ('خونه‌تون', 'khunatun', 'your house'), 'our / your')],
             'rounds': 6},
            {'type': 'decode', 'title': 'Reading: the missing vowels', 'minutes': 5,
             'intro': 'You have all the letters. Now the catch: Persian doesn’t print a, e, or o. It prints the consonants and the long vowels, and trusts you to know the word. Iranians don’t sound words out; they recognize them. So work like this. First find any long vowels (ا, و, ی). Then say the consonants. Then ask: which word do I know that sounds like that? Try each card out loud before you tap it.',
             'cards': [
                 card('عکس', '’ · k · s', ('عکس', 'aks', 'picture')),
                 card('پسر', 'p · s · r', ('پسر', 'pesar', 'son; boy')),
                 card('دختر', 'd · kh · t · r', ('دختر', 'dokhtar', 'daughter; girl')),
                 card('بزرگ', 'b · z · r · g', ('بزرگ', 'bozorg', 'big')),
                 card('قشنگ', 'gh · sh · n · g', ('قشنگ', 'ghashang', 'pretty')),
                 card('خانواده', 'kh · ā · n · v · ā · d · e', ('خانواده', 'khānevāde', 'family'), note='Two long vowels showing and a final ه that says e. Only one short vowel is hiding.'),
             ],
             'questions': [read_q('مادر', 'mādar', ['modar', 'mādor', 'mordā'], en='mother'), read_q('پدر', 'pedar', ['podor', 'padir', 'pesar'], en='father'),
                           read_q('کفش', 'kafsh', ['kefesh', 'kofosh', 'kif'], en='shoe'), read_q('آلبوم', 'ālbom', ['albam', 'ālubam', 'lebās'], en='album'),
                           read_q('شهر بزرگ', 'shahr-e bozorg', ['shohar bozorg', 'shir bozorg', 'shahr-e barg'], en='the big city', say='شهرِ بزرگ', explain='sh · h · r could be shahr (city) or shohar (husband), but shohar has a و: شوهر.')],
             'aside': 'English can do this too: y cn rd ths sntnc wtht mny vwls. You read the shape of a word you already know. That’s why every word you learn by ear this winter is also a word you’ll be able to read.'},
            {'type': 'shadow', 'title': 'Shadow the scene', 'minutes': 3,
             'instruction': 'Land on the owner at the end of the word: arusiMUN, yāDET, māmāNAM.',
             'lines': [lines[1], lines[3], lines[5], lines[6]]},
            {'type': 'speak', 'title': 'Now you talk: one photo', 'minutes': 3, 'seconds': 30,
             'instruction': 'Your first speaking with no script. Nobody hears it but you: the recording stays on this page and is gone when you leave. Mistakes are fine. Silence is fine. Just don’t switch to English.',
             'prompt': 'Open the photos on your phone and pick one with family in it. Say who’s who.',
             'ideas': ['Who’s in the middle?', 'Whose mom, dad, or aunt is it?', 'Where were you?', 'Was it fun?'],
             'starters': [opt('این … ـه', 'in … -e', 'this is…'), opt('مامانم', 'māmānam', 'my mom'), opt('اون وسط', 'un vasat', 'there in the middle'), opt('رفتیم', 'raftim', 'we went'), opt('یادش بخیر', 'yādesh bekheyr', 'those were the days')],
             'sample': [P('این عکسِ عروسیمونه.', 'in aks-e arusimune.', 'This is our wedding picture.', v='f'), P('این آقا عمومه.', 'in āghā amume.', 'This man is my uncle.', v='f'),
                        P('این خانوم خاله‌ی معصومه‌ست.', 'in khānum khāle-ye ma’sume-st.', 'This lady is Massoumeh’s aunt.', v='f'), P('همه خوشحالن!', 'hame khoshhālan!', 'Everyone’s happy!', v='f')],
             'check': ['I kept going for most of the 30 seconds.', 'I said “my” at least once with an ending (-am).', 'I didn’t switch to English.']},
            {'type': 'check', 'title': 'Day 1 check', 'minutes': 4, 'questions': [
                listen_q('مامانت داره عکس می‌گیره', 'māmānet dāre aks migire', 'Your mom’s taking the picture.', ['My mom’s taking the picture.', 'Your mom’s in the picture.', 'His mom took the picture.']),
                mc('“My dad” is…', [('بابام', 'bābām'), ('بابات', 'bābāt'), ('باباش', 'bābāsh'), ('بابامون', 'bābāmun')]),
                mc('“Their house” is…', [('خونه‌شون', 'khunashun'), ('خونه‌ش', 'khunash'), ('خونه‌تون', 'khunatun'), ('خونه‌مون', 'khunamun')]),
                mc('Mass turns a page and sighs. She says:', [('یادش بخیر!', 'yādesh bekheyr!'), ('حالشو ندارم!', 'hālesho nadāram!'), ('خب که چی؟', 'khob ke chi?'), ('دیر شد!', 'dir shod!')]),
                mc('What does this mean?', ['Who’s this?', 'Whose is this?', 'What’s this?', 'Where is he?'], item=P('این کیه؟', 'in kie?')),
                type_q('خاله‌م', 'khālam', 'my aunt'),
                read_q('عکس', 'aks', ['kas', 'esk', 'aksi'], en='picture'),
                build_q('This is Sam’s uncle.', [('این', 'in'), ('عموی', 'amu-ye'), ('سامه', 'sāme')]),
            ]},
            {'type': 'notebook', 'title': 'In your notebook', 'minutes': 10, 'print': True, 'tasks': [
                'Make a page called “Whose?” Write the six endings, then three columns from memory: māmān, bābā, khune.',
                'Draw a small family tree. Label each person in phonetics from your point of view: māmānam, bābām, khāle-ye ma’sume…',
                'Write عکس, پسر, دختر, بزرگ, and قشنگ in script. Above each one, pencil in the vowels you had to supply.',
                'Write one true sentence for each owner: my, your, his, our.',
            ]},
            {'type': 'talk', 'title': 'Talk with Mass', 'topic': 'Who’s this?', 'openers': [
                P('این کیه؟', 'in kie?', 'Who’s this?'),
                P('این عکسو کی گرفت؟', 'in akso ki gereft?', 'Who took this picture?'),
                P('اینجا کجاست؟', 'injā kojāst?', 'Where is this?'),
             ], 'practice': [opt('مامانم', 'māmānam'), opt('عموت', 'amut'), opt('خاله‌ش', 'khālash'), opt('وسط', 'vasat'), opt('یادش بخیر', 'yādesh bekheyr')],
             'massNote': 'Sam has learned my, your, and his. Scroll through old photos on your phone together and make him name everyone. Get one wrong on purpose and let him correct you.'},
            {'type': 'teach', 'title': 'Teach the girls: in kie?',
             'game': 'Flip through family photos on a phone, fast. Whoever’s turn it is points and shouts “in kie?” The others race to answer. When one of the girls turns up in the picture, she has to yell “in manam!” Finish by taking a new photo: instead of “cheese,” the word is “bekhand!”',
             'items': [P('این کیه؟', 'in kie?', 'Who’s this?'), P('این منم!', 'in manam!', 'That’s me!'), P('این مامانه!', 'in māmāne!', 'That’s Mom!'),
                       P('این خواهرمه!', 'in khāhareme!', 'That’s my sister!'), P('بخند!', 'bekhand!', 'Smile! (laugh!)')]},
        ],
    }


def day2():
    lines, full = scene([
        ('Mass', 'این انار مالِ کیه؟', 'in anār māl-e kie?', 'Whose pomegranate is this?'),
        ('Sam', 'مالِ منه! نخورش!', 'māl-e mane! nakhoresh!', 'It’s mine! Don’t eat it!'),
        ('Mass', 'شبِ یلدا ده تا انار داشتیم. همه‌شو خوردی؟', 'shab-e yaldā dah tā anār dāshtim. hamasho khordi?', 'On Yalda night we had ten pomegranates. Did you eat them all?'),
        ('Sam', 'نه… بچه‌ها هم داشتن.', 'na… bachchehā ham dāshtan.', 'No… the kids had some too.'),
        ('Mass', 'هندونه چی؟ باید هندونه داشته باشیم.', 'hendune chi? bāyad hendune dāshte bāshim.', 'What about watermelon? We must have watermelon.'),
        ('Sam', 'هندونه نداریم. ولی آجیل داریم.', 'hendune nadārim. vali ājil dārim.', 'We don’t have watermelon. But we have nuts.'),
        ('Mass', 'آجیلِ من؟ کجاست؟', 'ājil-e man? kojāst?', 'My nuts? Where are they?'),
        ('Sam', 'داشتیم… دیگه نداریم.', 'dāshtim… dige nadārim.', 'We had some… We don’t anymore.'),
    ])
    return {
        'number': 2,
        'title': P('مالِ کیه؟', 'māl-e kie?', 'Whose is it?'),
        'subtitle': 'Mine, yours, and dāshtan in every tense',
        'objective': 'Argue about whose food it is, use dāshtan in the present, past, and subjunctive, tell “of” from “and” at speed, and read words that have two readings.',
        'newWordIds': ids('māl-e', 'anār', 'hendune', 'ājil'),
        'reviewWordIds': [RID['bachche']],
        'steps': [
            {'type': 'warmup', 'title': 'Warm-up: what do you remember?', 'minutes': 2, 'count': 6, 'instruction': 'Yesterday’s album, and some old friends.'},
            {'type': 'listen', 'title': 'Listen first', 'minutes': 3, 'audio': full,
             'instruction': 'The refrigerator, a few days after Yalda. Listen twice, then tap lines for the English.', 'lines': lines},
            {'type': 'words', 'title': 'New words', 'minutes': 3, 'instruction': 'One word for owning things, and the three stars of the Yalda table.'},
            {'type': 'verbs', 'title': 'Verb lab: dāshtan, all the way through', 'minutes': 8, 'verbs': ['dashtan'],
             'intro': 'You’ve had <b>dāram</b> since Chapter 2. Today you get the whole verb. The past is regular: <b>dāshtam</b>, I had. The subjunctive is not. Instead of be-, it takes two words: <b>dāshte</b> (“having had”) + the <b>bāsham</b> you learned in Chapter 4. So: <b>bāyad dāshte bāshim</b>, we must have (some); <b>shāyad dāshte bāshe</b>, maybe he has one. For the negative, na- goes on the first word: <b>nadāshte bāsham</b>. '
                      'You’ve heard it already, in one of the nicest things a Persian says to a stranger: <b>ruz-e khubi dāshte bāshin!</b> May you have a good day. It’s a wish, so it’s a subjunctive. <b>Dust dāshtan</b>, to like, does exactly the same thing: open its tab. '
                      'And to own something without a verb, use today’s new word: <b>māl-e mane</b>, it’s mine.',
             'quiz': [conj('dashtan', 'dashtan', 'past', 3), conj('dashtan', 'dashtan', 'subjunctive', 3), conj('dashtan', 'dashtan', 'neg_past', 0), conj('dashtan', 'dashtan', 'subjunctive', 2),
                      conj('dashtan', 'dashtan', 'neg_subjunctive', 1), conj('dashtan', 'dust_dashtan', 'past', 0),
                      mc('“We have to have bread” is…', [('باید نون داشته باشیم', 'bāyad nun dāshte bāshim'), ('باید نون داریم', 'bāyad nun dārim'), ('باید نون داشتیم', 'bāyad nun dāshtim'), ('باید نون بداریم', 'bāyad nun bedārim')],
                         explain='After bāyad, the subjunctive. Dāshtan never takes be-: dāshte bāshim.'),
                      mc('“It’s yours” (to Mass) is…', [('مالِ توئه', 'māl-e to-e'), ('مالِ منه', 'māl-e mane'), ('مالِ ماست', 'māl-e māst'), ('مالِ کیه', 'māl-e kie')])]},
            {'type': 'ear', 'title': 'Ear gym: “of” or “and”?', 'minutes': 3,
             'instruction': 'Family talk runs on two tiny vowels. -e is “of,” and -o is “and.” Miss the difference and Dad’s mother turns into Mom and Dad.',
             'pairs': [pair(('مامانِ بابا', 'māmān-e bābā', 'Dad’s mom'), ('مامان و بابا', 'māmān-o bābā', 'Mom and Dad', 'مامانُ بابا'), '-e / -o'),
                       pair(('پدرِ مادرم', 'pedar-e mādaram', 'my mother’s father'), ('پدر و مادرم', 'pedar-o mādaram', 'my father and mother', 'پدرُ مادرم'), '-e / -o'),
                       pair(('دوستِ همسایه', 'dust-e hamsāye', 'the neighbor’s friend'), ('دوست و همسایه', 'dust-o hamsāye', 'friend and neighbor', 'دوستُ همسایه'), '-e / -o')],
             'rounds': 6},
            {'type': 'decode', 'title': 'Reading: one spelling, two words', 'minutes': 5,
             'intro': 'With the short vowels missing, two different words can look exactly alike. You know both words on every card here. Alone, they’re a coin toss. In a sentence, only one makes sense, so read the neighbors first. Say both readings before you tap.',
             'cards': [
                 card('نه', 'n · h', ('نه، مرسی', 'na, mersi', 'no, thanks'), ('ساعتِ نه', 'sā’at-e noh', 'nine o’clock', 'ساعتِ نُه'), note='na, no, or noh, nine.'),
                 card('کی', 'k · i', ('کی بود؟', 'ki bud?', 'who was it?'), ('کی میای؟', 'key miyāy?', 'when are you coming?', 'کِی میای؟'), note='ki, who, or key, when.'),
                 card('تو', 't · v', ('با تو', 'bā to', 'with you', 'با تُو'), ('تو خونه', 'tu khune', 'in the house', 'توو خونه'), note='to, you, or tu, in.'),
                 card('گرم', 'g · r · m', ('هوا گرمه', 'havā garme', 'it’s warm out'), ('پنجاه گرم', 'panjāh geram', 'fifty grams', 'پنجاه گِرَم'), note='garm, warm, or geram, a gram.'),
             ],
             'questions': [
                 read_q('نه، ساعت نه میام', 'na, sā’at-e noh miyām', ['noh, sā’at-e na miyām', 'na, sā’at-e na miyām', 'noh, sā’at-e noh miyām'], en='No, I’m coming at nine', say='نه، ساعتِ نُه میام'),
                 read_q('تو تو ماشینی؟', 'to tu māshini?', ['tu to māshini?', 'to to māshini?', 'tu tu māshini?'], en='Are you in the car?', say='تُو توو ماشینی؟', explain='You + in: to tu māshini? The first one is the person.'),
                 read_q('کی میای خونه؟', 'key miyāy khune?', ['ki miyāy khune?', 'kay miyā khāne?', 'ki miyād khune?'], en='When are you coming home?', say='کِی میای خونه؟', explain='The verb already says “you,” so it can’t be asking who.'),
                 read_q('کی تو آشپزخونه‌ست؟', 'ki tu āshpazkhunast?', ['key tu āshpazkhunast?', 'ki to āshpazkhunast?', 'key to āshpazkhunast?'], en='Who’s in the kitchen?', say='کی توو آشپزخونه‌ست؟'),
             ],
             'aside': 'Hafez plays this game for a living. In the Yalda poem, به is “to” in one line (be kan’ān) and “better” in another (hālat beh shavad). Same two letters. The line tells you which.'},
            {'type': 'shadow', 'title': 'Shadow the scene', 'minutes': 3,
             'instruction': 'Sam’s last line is a confession. Pause in the middle, look at the floor, and finish it.',
             'lines': [lines[0], lines[1], lines[4], lines[7]]},
            {'type': 'check', 'title': 'Day 2 check', 'minutes': 4, 'questions': [
                listen_q('شبِ یلدا ده تا انار داشتیم', 'shab-e yaldā dah tā anār dāshtim', 'On Yalda night we had ten pomegranates.', ['We have two pomegranates for Yalda night.', 'We must have ten pomegranates for Yalda.', 'On Yalda night we ate ten pomegranates.']),
                conj('dashtan', 'dashtan', 'subjunctive', 0),
                conj('dashtan', 'dashtan', 'past', 5),
                mc('Someone reaches for your last piece of watermelon. You say:', [('مالِ منه!', 'māl-e mane!'), ('مالِ توئه!', 'māl-e to-e!'), ('مالِ کیه؟', 'māl-e kie?'), ('منم!', 'manam!')]),
                mc('What does this mean?', ['My parents have a garden.', 'My mother’s father has a garden.', 'My parents had a garden.', 'My father’s mother has a garden.'], item=P('پدر و مادرم باغ دارن.', 'pedar-o mādaram bāgh dāran.', None, say='پدرُ مادرم باغ دارن.')),
                type_q('مالِ منه', 'māl-e mane', 'it’s mine'),
                read_q('نه، مال تو نیست', 'na, māl-e to nist', ['noh māl-e to nist', 'na, māl-e tu nist', 'na, mal to nist'], en='No, it’s not yours', say='نه، مالِ تُو نیست'),
                build_q('Maybe they have guests.', [('شاید', 'shāyad'), ('مهمون', 'mehmun'), ('داشته باشن', 'dāshte bāshan')]),
            ]},
            {'type': 'notebook', 'title': 'In your notebook', 'minutes': 10, 'print': True, 'tasks': [
                'Write all of dāshtan from memory in three columns: dāram, dāshtam, dāshte bāsham. All six persons.',
                'Go to your kitchen and write six labels in phonetics: … māl-e mane, … māl-e to-e, … māl-e bachchehāst.',
                'Write نه, کی, تو, and گرم in script. Beside each one, write both readings and a short sentence for each.',
                'Write three wishes with dāshte bāshi: ruz-e khubi…, safar-e khubi (a good trip)…, shab-e khubi…',
            ]},
            {'type': 'talk', 'title': 'Talk with Mass', 'topic': 'Whose is it?', 'openers': [
                P('این مالِ کیه؟', 'in māl-e kie?', 'Whose is this?'),
                P('شیر داریم؟', 'shir dārim?', 'Do we have milk?'),
                P('چی باید داشته باشیم؟', 'chi bāyad dāshte bāshim?', 'What do we need to have?'),
             ], 'practice': [opt('مالِ منه', 'māl-e mane'), opt('داشتیم', 'dāshtim'), opt('نداریم', 'nadārim'), opt('باید داشته باشیم', 'bāyad dāshte bāshim'), opt('دیگه نداریم', 'dige nadārim')],
             'massNote': 'Sam has the whole verb dāshtan now. Open the refrigerator together and go through it in Farsi: what you have, what you had, what you need, and who ate the rest.'},
        ],
    }


def day3():
    lines, full = scene([
        ('Mass', 'وای، این عکسو ببین! قربونش برم!', 'vāy, in akso bebin! ghorbunesh beram!', 'Oh, look at this picture! I could eat her up!'),
        ('Sam', 'این کدوم یکیه؟', 'in kodum yekie?', 'Which one is this?'),
        ('Mass', 'دخترِ خودتو نمی‌شناسی؟!', 'dokhtar-e khodeto nemishnāsi?!', 'You don’t know your own daughter?!'),
        ('Sam', 'تو بچگی همه شبیهِ همن!', 'tu bachchegi hame shabih-e haman!', 'As babies, they all look alike!'),
        ('Mass', 'چشماشو ببین. چشمای توئه.', 'cheshmāsho bebin. cheshmā-ye to-e.', 'Look at her eyes. They’re your eyes.'),
        ('Sam', 'ولی موهاش مالِ توئه.', 'vali muhāsh māl-e to-e.', 'But the hair is yours.'),
        ('Mass', 'ببین! مثلِ تو می‌خنده!', 'bebin! mesl-e to mikhande!', 'Look! She laughs like you!'),
        ('Sam', 'بیچاره!', 'bichāre!', 'Poor thing!'),
    ])
    rules = [
        {'name': 'the endings relax', 'text': 'On the page, your is -at and his is -ash. In Tehran they lean toward e: -et, -esh. And -emān, -etān, -eshān do what every ān does: -emun, -etun, -eshun.',
         'examples': [
             (P('مادرمان', 'mādaremān', 'our mother (written)', v='d'), P('مادرمون', 'mādaremun', 'our mother (spoken)', v='d')),
             (P('خانه‌تان', 'khāne-tān', 'your house (written)', v='f'), P('خونه‌تون', 'khunatun', 'your house (spoken)', v='f')),
             (P('برادرشان', 'barādareshān', 'their brother (written)', v='d'), P('برادرشون', 'barādareshun', 'their brother (spoken)', v='d')),
             (P('بابایم', 'bābāyam', 'my dad (written)', v='f'), P('بابام', 'bābām', 'my dad (spoken)', v='f'))]},
        {'name': 'plurals swallow the h', 'text': 'The plural -hā drops its h after most consonants, and the owner hooks straight onto the ā. Chashm-hā-yash, three careful beats on the page, comes out as one: cheshmāsh. (After a vowel the h can stay: muhāsh.)',
         'examples': [
             (P('چشم‌هایش', 'chashmhāyash', 'her eyes (written)', v='d'), P('چشماش', 'cheshmāsh', 'her eyes (spoken)', v='d')),
             (P('عکس‌های ما', 'akshā-ye mā', 'our photos (written)', v='f'), P('عکسای ما', 'aksā-ye mā', 'our photos (spoken)', v='f')),
             (P('دوست‌هایم', 'dusthāyam', 'my friends (written)', v='d'), P('دوستام', 'dustām', 'my friends (spoken)', v='d'))]},
    ]
    return {
        'number': 3,
        'title': P('شبیهِ کیه؟', 'shabih-e kie?', 'Who does she look like?'),
        'subtitle': 'Eyes, hair, and the verb for knowing a person',
        'objective': 'Say who looks like whom, tell mishnāsam from midunam, hear possession the way Mass says it, and read an ezafe nobody wrote down.',
        'newWordIds': ids('cheshm', 'mu', 'bachchegi', 'mesl-e', 'ghorbunesh beram'),
        'reviewWordIds': [RID['dokhtar'], RID['pesar']],
        'steps': [
            {'type': 'warmup', 'title': 'Warm-up: what do you remember?', 'minutes': 2, 'count': 6, 'instruction': 'Retrieval first, always.'},
            {'type': 'listen', 'title': 'Listen first', 'minutes': 3, 'audio': full,
             'instruction': 'A baby picture falls out of the album. Listen twice before reading. One phrase to catch: shabih-e, “looks like.”', 'lines': lines},
            {'type': 'words', 'title': 'New words', 'minutes': 3, 'instruction': 'Five words for staring at baby pictures.'},
            {'type': 'verbs', 'title': 'Verb lab: know and laugh', 'minutes': 7, 'verbs': ['shenakhtan', 'khandidan'],
             'intro': 'English “know” is two verbs in Persian. <b>midunam</b> is knowing a fact: midunam kojāst, I know where it is. <b>mishnāsam</b> is knowing a person or a place: mishnāsamesh, I know her. Mix them up and you’ll sound like you’ve memorized somebody. In the past, <b>shenākhtam</b> is usually “I recognized.” <b>khandidan</b>, to laugh, is regular in every form, so spend your effort on the first one.',
             'quiz': [conj('shenakhtan', 'shenakhtan', 'present', 1), conj('shenakhtan', 'shenakhtan', 'neg_present', 0), conj('shenakhtan', 'shenakhtan', 'past', 0),
                      conj('khandidan', 'khandidan', 'present', 2), conj('khandidan', 'khandidan', 'past', 3), conj('khandidan', 'khandidan', 'imperative', 0),
                      mc('Do you know that man? Ask Mass.', [('اون آقا رو می‌شناسی؟', 'un āghā ro mishnāsi?'), ('اون آقا رو می‌دونی؟', 'un āghā ro miduni?'), ('اون آقا رو شنیدی؟', 'un āghā ro shenidi?'), ('اون آقا رو می‌تونی؟', 'un āghā ro mituni?')],
                         explain='A person, so shenākhtan: mishnāsi?'),
                      mc('“I don’t know where he is” is…', [('نمی‌دونم کجاست', 'nemidunam kojāst'), ('نمی‌شناسم کجاست', 'nemishnāsam kojāst'), ('نشناختم کجاست', 'nashenākhtam kojāst'), ('نمی‌تونم کجاست', 'nemitunam kojāst')],
                         explain='A fact, so dunestan: nemidunam.')]},
            {'type': 'rule', 'title': 'Ear gym: whose, contracted', 'minutes': 4,
             'instruction': 'Books write possession out in full. Mass doesn’t. Train your ear on both.',
             'rules': rules, 'rounds': 6},
            {'type': 'decode', 'title': 'Reading: the ezafe nobody writes', 'minutes': 5,
             'intro': 'The ezafe is a short vowel, so in real Persian it isn’t printed. Until now this app has marked it with a small stroke (ِ). Not here. When two words stand side by side and no verb sits between them, try the -e and see if it means “of.” Two places do give it away: after ā or u you’ll see a ی, and after a final ه you’ll see a small ی or a hamze.',
             'cards': [
                 card('عکس مادر من', 'aks … mādar … man', ('عکسِ مادرِ من', 'aks-e mādar-e man', 'my mother’s picture'), note='Two joints, two invisible -e’s.'),
                 card('دوست خوب من', 'dust … khub … man', ('دوستِ خوبِ من', 'dust-e khub-e man', 'my good friend'), note='The same glue sticks on adjectives.'),
                 card('خونه‌ی ما', 'khune-ye … mā', ('خونه‌ی ما', 'khune-ye mā', 'our house'), note='After a final ه, you can see it.'),
                 card('چشمای قشنگ دخترم', 'cheshmā-ye … ghashang … dokhtaram', ('چشمای قشنگِ دخترم', 'cheshmā-ye ghashang-e dokhtaram', 'my daughter’s pretty eyes'), note='The first joint shows (ی). The second doesn’t.'),
             ],
             'questions': [
                 read_q('عکس عروسی', 'aks-e arusi', ['aks arus', 'aksi arusi', 'aks-o arusi'], en='wedding picture', say='عکسِ عروسی'),
                 read_q('دختر همسایه', 'dokhtar-e hamsāye', ['dokhtar-o hamsāye', 'dokhtar hamishe', 'dokhtaram hamsāye'], en='the neighbor’s daughter', say='دخترِ همسایه', explain='“And” would show: دختر و همسایه.'),
                 read_q('خواهر دوست من', 'khāhar-e dust-e man', ['khāharam dust-e man', 'khāhar-o dust-e man', 'khāhar dustam'], en='my friend’s sister', say='خواهرِ دوستِ من', explain='The silent و again: خواهر is khāhar.'),
                 read_q('موهای مامانم', 'muhā-ye māmānam', ['muhā-ye māmānet', 'muhām māmānam', 'mehmunā-ye māmānam'], en='my mom’s hair'),
             ],
             'aside': 'Newspapers, novels, and street signs all leave the ezafe out, and readers put it back without noticing. A sign that says بانک ملی gets read bānk-e melli. You’ll do it too, for the same reason they do: you’ve heard it said.'},
            {'type': 'shadow', 'title': 'Shadow the scene', 'minutes': 2,
             'instruction': 'Ghorbunesh beram has a melody all its own. It starts high and melts. Copy Mass exactly.',
             'lines': [lines[0], lines[2], lines[4], lines[6]]},
            {'type': 'speak', 'title': 'Now you talk: who looks like who?', 'minutes': 3, 'seconds': 45,
             'instruction': 'No script, 45 seconds. If you run dry, say “bezār fekr konam…” It buys time, and it counts as Persian.',
             'prompt': 'Think of one person in your family. Who do they look like? Whose eyes, whose hair, whose laugh?',
             'ideas': ['Whose eyes are they?', 'Whose hair?', 'Do they laugh like someone?', 'Are they kind? Always tired? In a hurry?'],
             'starters': [opt('شبیهِ …', 'shabih-e …', 'looks like…'), opt('چشماش', 'cheshmāsh', 'her/his eyes'), opt('موهاش', 'muhāsh', 'her/his hair'), opt('مثلِ …', 'mesl-e …', 'like…'), opt('همیشه', 'hamishe', 'always'), opt('ولی', 'vali', 'but')],
             'sample': [P('دخترم شبیهِ منه.', 'dokhtaram shabih-e mane.', 'My daughter looks like me.', v='f'), P('چشماش مثلِ چشمای منه.', 'cheshmāsh mesl-e cheshmā-ye mane.', 'Her eyes are like my eyes.', v='f'),
                        P('ولی موهاش مثلِ موهای معصومه‌ست.', 'vali muhāsh mesl-e muhā-ye ma’sume-st.', 'But her hair is like Massoumeh’s.', v='f'), P('همیشه می‌خنده!', 'hamishe mikhande!', 'She’s always laughing!', v='f')],
             'check': ['I kept going past 30 seconds.', 'I used -esh or -āsh (his, her).', 'I used shabih-e or mesl-e.', 'I got stuck and stayed in Persian anyway.']},
            {'type': 'check', 'title': 'Day 3 check', 'minutes': 4, 'questions': [
                listen_q('مثلِ تو می‌خنده', 'mesl-e to mikhande', 'She laughs like you.', ['She’s laughing at you.', 'You laugh like her.', 'She looks like you.']),
                conj('shenakhtan', 'shenakhtan', 'neg_present', 0),
                conj('khandidan', 'khandidan', 'imperative', 0),
                mc('Mass shows you a picture of a tiny baby. You say:', [('قربونش برم!', 'ghorbunesh beram!'), ('خب که چی؟', 'khob ke chi?'), ('مالِ منه!', 'māl-e mane!'), ('دیر می‌شه!', 'dir mishe!')]),
                mc('“Her eyes” is…', [('چشماش', 'cheshmāsh'), ('چشمات', 'cheshmāt'), ('چشمام', 'cheshmām'), ('چشماشون', 'cheshmāshun')]),
                type_q('بچگی', 'bachchegi', 'childhood'),
                read_q('عکس بچگی من', 'aks-e bachchegi-ye man', ['aks-o bachche-ye man', 'aks-e bachchehā-ye man', 'aksam bachchegi'], en='my childhood picture', say='عکسِ بچگیِ من'),
                build_q('Do you know my uncle?', [('عمومو', 'amumo'), ('می‌شناسی؟', 'mishnāsi?')]),
            ]},
            {'type': 'notebook', 'title': 'In your notebook', 'minutes': 10, 'print': True, 'tasks': [
                'Two columns: midunam and mishnāsam. Write four true sentences in each (nemi- counts).',
                'Describe one person in your family in five sentences of phonetics: eyes, hair, who they’re like, what they always do.',
                'Copy عکس مادر من, دوست خوب من, and چشمای قشنگ دخترم in script. Add the missing ezafes in another color.',
                'Add shenākhtan and khandidan to “Verbs I own,” with both stems.',
            ]},
            {'type': 'talk', 'title': 'Talk with Mass', 'topic': 'Who do they look like?', 'openers': [
                P('شبیهِ کیه؟', 'shabih-e kie?', 'Who does she look like?'),
                P('چشماش مالِ کیه؟', 'cheshmāsh māl-e kie?', 'Whose eyes does she have?'),
                P('تو بچگی چطوری بودی؟', 'tu bachchegi chetori budi?', 'What were you like as a kid?'),
             ], 'practice': [opt('شبیهِ توئه', 'shabih-e to-e'), opt('مثلِ مامانت', 'mesl-e māmānet'), opt('موهاش', 'muhāsh'), opt('می‌شناسم', 'mishnāsam'), opt('قربونش برم', 'ghorbunesh beram')],
             'massNote': 'Sam can now say who looks like whom. Go through the girls and the relatives one at a time: whose eyes, whose hair, whose temper. Disagree with him at least once.'},
        ],
    }


# The two halves of the couplet, scanned. The meter is ramal: long short long long, three times, then long short long.
def day4():
    story, full = scene([
        ('', 'یکشنبه عصره. شیرین، خواهرِ همسایه، مهمونِ سام و معصومه‌ست.', 'yekshanbe asre. shirin, khāhar-e hamsāye, mehmun-e sām-o ma’sume-st.', 'It’s Sunday afternoon. Shirin, the neighbor’s sister, is Sam and Massoumeh’s guest.'),
        ('Shirin', 'چه خونه‌ی قشنگی دارین!', 'che khune-ye ghashangi dārin!', 'What a pretty home you have!'),
        ('Mass', 'مرسی! بفرمایین، چای بخورین.', 'mersi! befarmāyin, chāy bokhorin.', 'Thank you! Please, have some tea.'),
        ('Shirin', 'این خانوم کیه؟', 'in khānum kie?', 'Who’s this lady?'),
        ('Sam', 'مادرزنمه. خیلی مهربونه!', 'mādarzaname. kheyli mehrabune!', 'That’s my mother-in-law. She’s very kind!'),
        ('Mass', 'آفرین!', 'āfarin!', 'Good answer!'),
        ('Shirin', 'این عکس مالِ شبِ یلداست؟', 'in aks māl-e shab-e yaldāst?', 'Is this picture from Yalda night?'),
        ('Mass', 'آره. داریم فال می‌گیریم. ببینین، سام داره نیت می‌کنه!', 'āre. dārim fāl migirim. bebinin, sām dāre niyyat mikone!', 'Yes. We’re drawing fāls. Look, Sam’s making a wish!'),
        ('Shirin', 'پشتِ سرتون پنجره‌ست… تو پنجره‌ی روبرو، این منم!', 'posht-e saretun panjere-st… tu panjere-ye ruberu, in manam!', 'Behind you there’s the window… and in the window across the way, that’s me!'),
        ('Mass', 'شما؟! با دوربین؟!', 'shomā?! bā durbin?!', 'You?! With binoculars?!'),
        ('Shirin', 'منم از شما عکس دارم! سام داره می‌رقصه!', 'manam az shomā aks dāram! sām dāre miraghse!', 'I have pictures of you too! Sam’s dancing!'),
        ('Sam', 'معصومه… حالا دو تا جاسوس داریم!', 'ma’sume… hālā do tā jāsus dārim!', 'Massoumeh… now we have two spies!'),
    ])
    joseph = P('یوسفِ گم‌گشته بازآید به کنعان، غم مخور', 'yusof-e gomgashte bāz āyad be kan’ān, gham makhor', 'Lost Joseph will come home to Canaan. Don’t grieve.', v='f')
    dowr = [P('دورِ گردون گر دو روزی بر مرادِ ما نرفت', 'dowr-e gardun gar do ruzi bar morād-e mā naraft', 'If for a day or two the turning sky didn’t go our way,', v='f'),
            P('دائماً یکسان نباشد حالِ دوران، غم مخور', 'dā’eman yeksān nabāshad hāl-e dowrān, gham makhor', 'the state of the times won’t stay the same forever. Don’t grieve.', v='f')]
    family = [P('این دیگه کیه؟', 'in dige kie?', 'Now who’s this?'), P('شوهرش کو؟', 'shoharesh ku?', 'Where’s her husband?'),
              P('فکر کنم خواهرشه.', 'fekr konam khāhareshe.', 'I think that’s his sister.'), P('اصلاً شبیهِ باباش نیست!', 'aslan shabih-e bābāsh nist!', 'He looks nothing like his dad!'),
              P('می‌شناسیش؟', 'mishnāsish?', 'Do you know him?'), P('نخند!', 'nakhand!', 'Don’t laugh!')]
    return {
        'number': 4,
        'title': P('مهمون', 'mehmun', 'The guest'),
        'subtitle': 'A new story, taking pictures and drawing fāls, and the beat inside Hafez',
        'objective': 'Follow the first episode of a new story, use gereftan for photos and fāls, and clap out the rhythm of a line of Hafez.',
        'newWordIds': ids('fāl', 'niyyat', 'mādarzan', 'mādarshohar'),
        'reviewWordIds': [RID['mehmun'], RID['durbin'], RID['panjere'], RID['mehrabun']],
        'steps': [
            {'type': 'warmup', 'title': 'Warm-up: what do you remember?', 'minutes': 2, 'count': 8, 'instruction': 'Mixed: this week and older words.'},
            {'type': 'story', 'title': 'A new story, episode 1: The guest', 'minutes': 6, 'audio': full,
             'instruction': 'The neighbor’s sister wanted to be friends. So Massoumeh asked her over for tea. Her name is Shirin, which means “sweet.” Listen to the whole episode before reading.',
             'lines': story, 'questions': [
                 mc('Who’s the lady in the first picture?', ['Mass’s mother', 'Sam’s mother', 'Shirin’s mother', 'Mass’s aunt']),
                 mc('What is Sam doing in the Yalda picture?', ['making a wish', 'eating watermelon', 'reading a poem', 'taking the picture']),
                 mc('What’s in the background?', ['Shirin, watching from the window across the way', 'the neighbor with a turkey', 'the girls, dancing', 'Sam’s mother-in-law']),
             ]},
            {'type': 'words', 'title': 'New words', 'minutes': 2, 'instruction': 'Two words for Hafez, and two for the in-laws.'},
            {'type': 'verbs', 'title': 'Verb lab: take a picture, draw a fāl', 'minutes': 5, 'verbs': ['gereftan'],
             'intro': 'In Persian you “get” a picture (<b>aks gereftan</b>) and you “get” a fāl (<b>fāl gereftan</b>). Only the first word is new. The verb is the gereftan you learned in Chapter 3, so mi-, be-, and the endings all go on it: aks <b>mi</b>giram, aks <b>be</b>girim. Persian builds thousands of verbs this way, a noun plus one hardworking verb, and Chapter 9 is all about them. Open the last two tabs.',
             'quiz': [conj('gereftan', 'aks_gereftan', 'present', 0), conj('gereftan', 'aks_gereftan', 'past', 2), conj('gereftan', 'fal_gereftan', 'subjunctive', 3), conj('gereftan', 'aks_gereftan', 'imperative', 0),
                      mc('“Who took this picture?” is…', [('این عکسو کی گرفت؟', 'in akso ki gereft?'), ('این عکسو کی می‌گیره؟', 'in akso ki migire?'), ('این عکسو کی داشت؟', 'in akso ki dāsht?'), ('این عکسو کی بگیره؟', 'in akso ki begire?')])]},
            {'type': 'rhythm', 'title': 'Ear gym: the beat inside Hafez', 'minutes': 4,
             'intro': 'Persian poetry doesn’t count stresses, the way English does. It counts time. Every syllable is long or short, and a poem picks one pattern and never leaves it. A syllable is long if it has a long vowel (ā, i, u) or closes on a consonant (gom, gash). It’s short if it’s a consonant plus a, e, or o (so, be, ma). This is the pattern of your Yalda poem. Play the line, then clap it: a full beat for each big block, a quick tap for each small one.',
             'pattern': feet('DUM da DUM DUM | DUM da DUM DUM | DUM da DUM DUM | DUM da DUM'),
             'lines': [{**joseph, 'feet': feet('YU so FE GOM | GASH te BĀ ZĀ | YAD be KAN ’ĀN | GHAM ma KHOR')},
                       {**dowr[0], 'feet': feet('DOW re GAR DUN | GAR do RU ZI | BAR mo RĀ DE | MĀ na RAFT')},
                       {**dowr[1], 'feet': feet('DĀ ’e MAN YEK | SĀN na BĀ SHAD | HĀ le DOW RĀN | GHAM ma KHOR')}],
             'note': 'Two tricks of the trade. Words run together when the beat wants them to: bāz āyad becomes bā-zā-yad. And the ezafe is the poet’s wild card, short by nature but stretched when he needs a long one: yusof-E gomgashte, morād-E mā. When Persians recite Hafez, this is the tune they’re following.',
             'quiz': [
                 mc('What’s the pattern of a full foot in this poem?', ['long, short, long, long', 'short, long, long, long', 'long, long, short, long', 'long, short, short, long']),
                 mc('In “gham makhor,” which syllable is the quick one?', ['ma', 'gham', 'khor', 'none of them'], explain='GHAM ma KHOR. Consonant plus short a, nothing closing it: short.'),
                 mc('Why is “gar” long?', ['It closes on a consonant', 'It has a long vowel', 'It’s at the start of a line', 'It’s an ezafe'], explain='The a is short, but the r closes the syllable, and that takes up time.'),
             ]},
            {'type': 'verse', 'title': 'Two more lines of the Yalda poem', 'minutes': 4, 'poet': 'Hafez of Shiraz, 14th century · ghazal 255', 'lines': dowr,
             'gloss': [opt('دورِ', 'dowr-e', 'the turning of'), opt('گردون', 'gardun', 'the turning one: the sky'), opt('گر', 'gar', 'if (short for agar)'), opt('دو روزی', 'do ruzi', 'a day or two'),
                       opt('بر', 'bar', 'on, according to'), opt('مرادِ ما', 'morād-e mā', 'our wish'), opt('نرفت', 'naraft', 'didn’t go'), opt('دائماً', 'dā’eman', 'always'),
                       opt('یکسان', 'yeksān', 'the same'), opt('نباشد', 'nabāshad', 'is not (Mass: nabāshe, nist)'), opt('حالِ', 'hāl-e', 'the state of'), opt('دوران', 'dowrān', 'the times'), opt('غم مخور', 'gham makhor', 'don’t grieve')],
             'note': 'On Yalda you read this poem’s opening, where Joseph comes home. A few lines further on, Hafez looks up at the sky. Medieval astronomers put heaven on a wheel, and gardun, “the turning one,” comes from the same root as bargashtan, to turn back, and gardesh, an outing. You know more of this than you’d think: naraft is Mass’s naraft, morād-e mā is today’s “our,” and nabāshad is the written face of nabāshe. The hāl is the one in hālet chetore. He’s asking how the universe is feeling, and answering that it’ll pass.'},
            {'type': 'gossip', 'title': 'Gossip kit: the family edition', 'minutes': 3,
             'intro': 'A short extra for weddings, restaurants, and other people’s photo albums. It all runs on this week’s endings.',
             'phrases': family,
             'proverb': P('تره به تخمش می‌ره، حسنی به باباش', 'tare be tokhmesh mire, hasani be bābāsh', 'The leek takes after its seed, and little Hasan after his dad. (Like father, like son.)'),
             'tip': 'Two possessives in one proverb: tokhmesh, its seed, and bābāsh, his dad. Ku? is a slangy “where is…?” for people and things that ought to be here.'},
            {'type': 'check', 'title': 'Day 4 check', 'minutes': 4, 'questions': [
                conj('gereftan', 'aks_gereftan', 'subjunctive', 3),
                conj('gereftan', 'fal_gereftan', 'past', 0),
                mc('Mass’s mother is your…', [('مادرزن', 'mādarzan'), ('مادرشوهر', 'mādarshohar'), ('مادربزرگ', 'mādarbozorg'), ('خاله', 'khāle')]),
                mc('Whisper: “He looks nothing like his dad!”', [('اصلاً شبیهِ باباش نیست!', 'aslan shabih-e bābāsh nist!'), ('خیلی شبیهِ باباشه!', 'kheyli shabih-e bābāshe!'), ('باباش اینجا نیست!', 'bābāsh injā nist!'), ('باباشو نمی‌شناسم!', 'bābāsho nemishnāsam!')]),
                listen_q('منم از شما عکس دارم', 'manam az shomā aks dāram', 'I have pictures of you too.', ['I took your picture.', 'You have pictures of me too.', 'I don’t have a picture of you.']),
                read_q('شب یلدا فال گرفتیم', 'shab-e yaldā fāl gereftim', ['shab-e yaldā fāl migirim', 'shab yaldā fil gereftam', 'shab-e yaldā fāl begirim'], en='On Yalda night we drew fāls', say='شبِ یلدا فال گرفتیم'),
                build_q('Let’s take a picture!', [('بیا', 'biyā'), ('عکس', 'aks'), ('بگیریم', 'begirim')]),
            ]},
            {'type': 'notebook', 'title': 'In your notebook', 'minutes': 10, 'print': True, 'tasks': [
                'Copy the two new lines of Hafez in script, with phonetics underneath. Under the phonetics, mark the beat: a dash for long, a small u for short.',
                'Read them aloud three times, tapping the table. Then recite the Joseph line from memory over the same beat.',
                'Write the family edition of the gossip kit in phonetics. Star the two you’ll use first.',
                'Retell the episode in four sentences of phonetics: who came, what she saw, what she had, what Sam said.',
            ]},
            {'type': 'talk', 'title': 'Talk with Mass', 'topic': 'How was Yalda?', 'openers': [
                P('شبِ یلدا چطور بود؟', 'shab-e yaldā chetor bud?', 'How was Yalda night?'),
                P('فالِ تو چی بود؟', 'fāl-e to chi bud?', 'What was your fāl?'),
                P('نیتت چی بود؟', 'niyyatet chi bud?', 'What was your wish?'),
             ], 'practice': [opt('فال گرفتیم', 'fāl gereftim'), opt('فالم', 'fālam'), opt('عکس گرفتی؟', 'aks gerefti?'), opt('خوش گذشت', 'khosh gozasht'), opt('یادش بخیر', 'yādesh bekheyr')],
             'massNote': 'Look back at Yalda night with Sam: who got which fāl, what everyone ate, what you’d do differently next year. If you didn’t get to it, draw a fāl tonight. The app has six.'},
        ],
    }


def day5():
    album = [P('عروسی ما', 'arusi-ye mā', 'our wedding', say='عروسیِ ما'), P('این منم، وسط!', 'in manam, vasat!', 'That’s me, in the middle!'),
             P('خونه‌ی مادربزرگم', 'khune-ye mādarbozorgam', 'my grandmother’s house'), P('بابام با موهای بلند!', 'bābām bā muhā-ye boland!', 'My dad, with long hair!', say='بابام با موهای بلند!'),
             P('مامان و خاله‌م', 'māmān-o khālam', 'Mom and my aunt', say='مامانُ خاله‌م'), P('دخترم می‌خنده', 'dokhtaram mikhande', 'my daughter, laughing'),
             P('شب یلدا: انار، آجیل، فال', 'shab-e yaldā: anār, ājil, fāl', 'Yalda night: pomegranate, nuts, a fāl', say='شبِ یلدا: انار، آجیل، فال'), P('یادش بخیر', 'yādesh bekheyr', 'those were the days')]
    fast = '+25%'
    return {
        'number': 5,
        'title': P('خانواده‌ی من', 'khānevāde-ye man', 'My family'),
        'subtitle': 'Review day: an album to read, family talk at full speed, and one minute of your own',
        'objective': 'Read a page of photo captions, catch who belongs to whom at Mass’s speed, and talk about your family for one minute.',
        'newWordIds': [],
        'reviewWordIds': [RID['donyā'], RID['mādarbozorg']],
        'steps': [
            {'type': 'warmup', 'title': 'Warm-up: the whole week', 'minutes': 3, 'count': 10, 'chapterOnly': True, 'instruction': 'Ten words from this chapter, shuffled.'},
            {'type': 'earmix', 'title': 'Ear gym: mixed review', 'minutes': 3, 'instruction': 'Whose is it, and is it “of” or “and”? All six pairs, shuffled together.', 'rounds': 10},
            {'type': 'check', 'title': 'Family talk at Mass’s speed', 'minutes': 4, 'instruction': 'Five lines at a quarter faster than usual, about how fast a family table moves. Listen for the owners. The slow button is there, but try twice without it.', 'questions': [
                listen_q('مامانِ بابام فردا میاد خونه‌مون', 'māmān-e bābām fardā miyād khunamun', 'My dad’s mom is coming to our house tomorrow.', ['My mom and dad are coming to our house tomorrow.', 'My dad’s mom is going home tomorrow.', 'My mom is coming to your house tomorrow.'], rate=fast),
                listen_q('عکسای عروسیشونو دیدی؟', 'aksā-ye arusishuno didi?', 'Did you see their wedding pictures?', ['Did you see our wedding pictures?', 'Did they see your wedding pictures?', 'Do you have their wedding pictures?'], rate=fast),
                listen_q('دخترِ خاله‌م شوهرتو می‌شناسه', 'dokhtar-e khālam shohareto mishnāse', 'My aunt’s daughter knows your husband.', ['Your aunt’s daughter knows my husband.', 'My daughter knows your aunt’s husband.', 'My aunt knows your husband’s daughter.'], rate=fast),
                listen_q('چشماش مثلِ مامانشه، موهاش مثلِ باباش', 'cheshmāsh mesl-e māmāneshe, muhāsh mesl-e bābāsh', 'Her eyes are like her mom’s, her hair like her dad’s.', ['Her eyes are like her dad’s, her hair like her mom’s.', 'Your eyes are like your mom’s, your hair like your dad’s.', 'Her mom and dad have the same eyes.'], rate=fast),
                listen_q('شاید مادرزنت ماشین داشته باشه', 'shāyad mādarzanet māshin dāshte bāshe', 'Maybe your mother-in-law has a car.', ['Your mother-in-law had a car.', 'My mother-in-law has to have a car.', 'Maybe your mother-in-law is in the car.'], rate=fast),
            ]},
            {'type': 'verbgym', 'title': 'Verb gym: family verbs', 'minutes': 6, 'count': 14,
             'verbs': ['dashtan', 'dashtan', 'shenakhtan', 'khandidan', 'gereftan', 'didan', 'budan', 'amadan', 'goftan', 'mundan'],
             'instruction': 'This week’s verbs plus old friends. Dāshtan turns up most, and its subjunctive is in the mix now.'},
            {'type': 'secret', 'title': 'Read the album', 'minutes': 5,
             'instruction': 'A real page from a family album: captions, no vowels, no ezafe marks. Read each one out loud and put back what’s missing. Then tap to check.',
             'items': album},
            {'type': 'roots', 'title': 'Word stories: the ghost g', 'minutes': 4,
             'intro': 'Take a word that ends in -e and add -i, the “-ness” ending, and a g appears from nowhere: bachche, bachchegi. It isn’t nowhere. A thousand and some years ago, in the Persian of the Sasanian kings, these words ended in -ag. Persian wore the g off the end of the word, but wherever an ending protected it, it’s still there.',
             'items': [
                 {'word': P('بچگی', 'bachchegi', 'childhood'), 'parts': [opt('بچه', 'bachche', 'child'), opt('ـگی', '-gi', '-ness')], 'story': 'Childhood. The formal plural keeps the ghost too: bachchegān, children.'},
                 {'word': P('خستگی', 'khastegi', 'tiredness'), 'parts': [opt('خسته', 'khaste', 'tired'), opt('ـگی', '-gi', '-ness')], 'story': 'The neighbor’s condition.'},
                 {'word': P('گشنگی', 'goshnegi', 'hunger'), 'parts': [opt('گشنه', 'goshne', 'hungry'), opt('ـگی', '-gi', '-ness')], 'story': 'Az goshnegi mordam! “I’ve died of hunger!” is how you ask when dinner is.'},
                 {'word': P('زندگی', 'zendegi', 'life'), 'parts': [opt('زنده', 'zende', 'alive'), opt('ـگی', '-gi', '-ness')], 'story': 'Aliveness. You’ve had it since Mango, in zendegi kardan, to live.'},
                 {'word': P('خانوادگی', 'khānevādegi', 'family (as in “a family photo”)'), 'parts': [opt('خانواده', 'khānevāde', 'family'), opt('ـگی', '-gi', 'of the kind')], 'story': 'Aks-e khānevādegi, a family photo. Here the -i makes an adjective, but the ghost turns up all the same.'},
             ]},
            {'type': 'speak', 'title': 'Now you talk: one minute', 'minutes': 4, 'seconds': 60,
             'instruction': 'The big one. One minute about your family, no script, no English. Do it, listen to it, then do it again: the second take is always better.',
             'prompt': 'Introduce your family to Shirin. She knows nobody. Who are they, what do they look like, what do they always do?',
             'ideas': ['Names: who’s who?', 'Where was Mass born?', 'Who’s funny, kind, always late?', 'What did you all do last week?', 'What do you want to do this year?'],
             'starters': [opt('این خانواده‌ی منه', 'in khānevāde-ye mane', 'this is my family'), opt('خانومم', 'khānumam', 'my wife'), opt('دخترام', 'dokhtarām', 'my daughters'), opt('به دنیا اومد', 'be donyā umad', 'was born (came to the world)'), opt('هفته‌ی پیش', 'hafte-ye pish', 'last week'), opt('می‌خوایم', 'mikhāym', 'we want')],
             'sample': [P('من سامم. این خانواده‌ی منه.', 'man sāmam. in khānevāde-ye mane.', 'I’m Sam. This is my family.', v='f'), P('خانومم معصومه‌ست. تو تهران به دنیا اومد.', 'khānumam ma’sume-st. tu tehrān be donyā umad.', 'My wife is Massoumeh. She was born in Tehran.', v='f'),
                        P('دخترام همیشه می‌خندن.', 'dokhtarām hamishe mikhandan.', 'My daughters are always laughing.', v='f'), P('مامانم خوب آشپزی می‌کنه.', 'māmānam khub āshpazi mikone.', 'My mom cooks well.', v='f'),
                        P('یه همسایه هم داریم که همیشه خسته‌س!', 'ye hamsāye ham dārim ke hamishe khastas!', 'And we have a neighbor who’s always tired!', v='f')],
             'check': ['I talked for most of a minute.', 'I used at least three different owners (my, her, our…).', 'I used one past and one present.', 'I did a second take.']},
            {'type': 'check', 'title': 'Chapter 5 check', 'minutes': 5, 'questions': [
                conj('dashtan', 'dashtan', 'subjunctive', 1), conj('dashtan', 'dashtan', 'past', 0), conj('shenakhtan', 'shenakhtan', 'present', 0), conj('khandidan', 'khandidan', 'past', 5), conj('gereftan', 'aks_gereftan', 'subjunctive', 0),
                mc('“Our kids’ photos” is…', [('عکسای بچه‌هامون', 'aksā-ye bachchehāmun'), ('بچه‌های عکسامون', 'bachchehā-ye aksāmun'), ('عکسامون بچه‌ها', 'aksāmun bachchehā'), ('عکسای بچه‌هاتون', 'aksā-ye bachchehātun')], explain='Thing first, then owner: aksā-ye + bachchehā + -mun.'),
                mc('You recognize a face across the room. To Mass:', [('می‌شناسمش!', 'mishnāsamesh!'), ('می‌دونمش!', 'midunamesh!'), ('شبیهشم!', 'shabiheshem!'), ('مالِ منه!', 'māl-e mane!')]),
                listen_q('این عکسِ بچگیِ منه', 'in aks-e bachchegi-ye mane', 'This is a picture of me as a kid.', ['This is a picture of my kid.', 'This is my kid’s picture book.', 'This picture belongs to the kids.']),
                read_q('خونه‌ی مادر دوستم', 'khune-ye mādar-e dustam', ['khune-ye mādaram', 'khune-ye mādar-o dustam', 'khunam mādar-e dust'], en='my friend’s mother’s house', say='خونه‌ی مادرِ دوستم'),
                type_q('یادش بخیر', 'yādesh bekheyr', 'those were the days'),
                build_q('We must have a picture of him.', [('باید', 'bāyad'), ('عکسشو', 'aksesho'), ('داشته باشیم', 'dāshte bāshim')]),
            ]},
            {'type': 'notebook', 'title': 'In your notebook', 'minutes': 12, 'print': True, 'tasks': [
                'Print or sketch one family photo and tape it in. Write captions around it in script, with phonetics under each. Leave out the vowels, like a real one.',
                'From memory: the six endings on māmān, bābā, and khune, then dāshtan in three tenses.',
                'Listen to your one-minute recording and write down the three words you were missing. Ask Mass for them, and log them in the app.',
                'Add the ghost g family to “Word stories.” Find one more: what would you call “weekly,” from hafte?',
            ]},
            {'type': 'talk', 'title': 'Talk with Mass', 'topic': 'Tell me about your family', 'openers': [
                P('از بچگیت بگو!', 'az bachchegit begu!', 'Tell me about your childhood!'),
                P('خونه‌تون چطور بود؟', 'khunatun chetor bud?', 'What was your house like?'),
                P('مامانت چی می‌گفت؟', 'māmānet chi migoft?', 'What did your mom used to say?'),
             ], 'practice': [opt('بچگیت', 'bachchegit'), opt('خونه‌تون', 'khunatun'), opt('داشتین؟', 'dāshtin?'), opt('شبیهِ کی بودی؟', 'shabih-e ki budi?'), opt('یادش بخیر', 'yādesh bekheyr')],
             'massNote': 'Tell Sam one short story from when you were little, at your normal speed: the house, the street, who was there. He’s allowed three questions, all in Farsi. Then he tells you one of his.'},
            {'type': 'teach', 'title': 'Teach the girls: māl-e kie?',
             'game': 'The laundry game. Dump the clean socks on the floor, hold one up, and call “māl-e kie?” The owner has to yell “māl-e mane!” and grab it. Hold up one of yours and wait for “māl-e bābāst!” Anything nobody claims belongs to the dog, whether or not you have one.',
             'items': [P('مالِ کیه؟', 'māl-e kie?', 'Whose is it?'), P('مالِ منه!', 'māl-e mane!', 'It’s mine!'), P('مالِ تو نیست!', 'māl-e to nist!', 'It’s not yours!'),
                       P('مالِ باباست!', 'māl-e bābāst!', 'It’s Dad’s!'), P('مالِ سگه‌ست!', 'māl-e sagast!', 'It’s the dog’s!')]},
            {'type': 'massvoice', 'title': 'Optional: Mass’s voice', 'minutes': 0,
             'instruction': 'If Mass is willing, ask her to record these on her phone at her normal speed. The endings are where her voice and the app’s will differ most.',
             'items': [P('این کیه؟', 'in kie?', 'Who’s this?'), P('یادش بخیر!', 'yādesh bekheyr!', 'Those were the days!'), P('مالِ منه!', 'māl-e mane!', 'It’s mine!'),
                       P('باید داشته باشیم.', 'bāyad dāshte bāshim.', 'We must have some.'), P('شبیهِ باباشه.', 'shabih-e bābāshe.', 'He looks like his dad.'),
                       P('قربونش برم!', 'ghorbunesh beram!', 'I could eat her up!'), P('نمی‌شناسمش.', 'nemishnāsamesh.', 'I don’t know him.'), P('مامانم و خاله‌م', 'māmānam-o khālam', 'my mom and my aunt', say='مامانمُ خاله‌م')]},
        ],
    }


def chapter():
    days = [day1(), day2(), day3(), day4(), day5()]
    labels = [
        P('خانواده‌ی ما', 'khānevāde-ye mā', 'our family (by the photos)'), P('عکسِ عروسیمون', 'aks-e arusimun', 'our wedding picture'), P('یادش بخیر', 'yādesh bekheyr', 'those were the days (old photos)'),
        P('آلبوم', 'ālbom', 'album (bookshelf)'), P('مالِ منه!', 'māl-e mane!', 'it’s mine! (your snack)'), P('مالِ مامانه!', 'māl-e māmāne!', 'it’s Mom’s! (her snack)'),
        P('مالِ همه', 'māl-e hame', 'everyone’s (shared shelf)'), P('مالِ کیه؟', 'māl-e kie?', 'whose is it? (lost-sock basket)'), P('انار', 'anār', 'pomegranate (fruit bowl)'),
        P('هندونه', 'hendune', 'watermelon (refrigerator)'), P('آجیل', 'ājil', 'mixed nuts (the jar)'), P('خونه‌مون', 'khunamun', 'our house (front door)'),
        P('اتاقِ دخترا', 'otāgh-e dokhtarā', 'the girls’ room (their door)'), P('چشمات قشنگه!', 'cheshmāt ghashange!', 'your eyes are pretty! (mirror)'), P('بخند!', 'bekhand!', 'smile! (mirror)'),
    ]
    weekend = [
        {'day': 'Saturday', 'topic': 'One photo each', 'openers': [
            P('این عکسِ کیه؟', 'in aks-e kie?', 'Whose picture is this?'),
            P('چند سالت بود؟', 'chand sālet bud?', 'How old were you?'),
            P('بعدش چی شد؟', 'ba’desh chi shod?', 'What happened next?')],
         'practice': [opt('یادش بخیر', 'yādesh bekheyr'), opt('مامانم', 'māmānam'), opt('خونه‌مون', 'khunamun'), opt('داشتیم', 'dāshtim'), opt('شبیهِ', 'shabih-e')],
         'massNote': 'Each of you picks one old photo and tells its whole story in Farsi. You go first, at your real speed. Sam goes second, with no notes. Don’t rescue him too quickly.'},
        {'day': 'Sunday', 'topic': 'Gossip walk 5: whose is whose?', 'openers': [
            P('اون بچه مالِ کیه؟', 'un bachche māl-e kie?', 'Whose kid is that?'),
            P('فکر کنم خواهرشه.', 'fekr konam khāhareshe.', 'I think that’s her sister.'),
            P('می‌شناسیش؟', 'mishnāsish?', 'Do you know him?')],
         'practice': [opt('شوهرش کو؟', 'shoharesh ku?'), opt('شبیهِ باباشه', 'shabih-e bābāshe'), opt('نخند!', 'nakhand!'), opt('شاید', 'shāyad')],
         'massNote': 'Sit somewhere families go: a café, a diner, a playground. Work out who belongs to whom at the next table, in whispers. Sam has to use a different ending every time.'},
    ]
    return {
        'number': 5,
        'season': 1,
        'week': '2026-12-14',
        'title': P('عکسای خانواده', 'aksā-ye khānevāde', 'Family photos', w='عکس‌های خانواده', wtr='akshā-ye khānevāde'),
        'description': 'Whose mother, whose eyes, whose pomegranate. Possession both ways, dāshtan in every tense, a new story, and your first unscripted minutes of Farsi.',
        'objectives': [
            'Say who’s who in any family photo, and put my, your, his, our, and their on any noun.',
            'Use dāshtan (have) in the present, past, and subjunctive, and say whose something is with māl-e.',
            'Conjugate two new verbs (know a person, laugh) and take pictures and draw fāls with gereftan.',
            'Hear one owner from another at Mass’s speed, tell “of” from “and,” and clap the rhythm of Hafez.',
            'Read words and phrases with no vowels and no ezafe showing.',
            'Talk for a full minute about your family with no script.',
        ],
        'letters': [],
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
            items = items + s.get('cards', [])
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
    write_json('data/chapter-5.json', ch)
    sync_word_list(NEW, chapter=5, theme='Family Photos')
    save_manifest()
