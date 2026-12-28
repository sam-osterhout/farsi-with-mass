"""Build the review unit after Chapter 4 (data/review-4.json) and the reference pages (data/reference.json).

Run from the project root:  python3 tools/build_review4.py   (after the four chapter builders)
Then generate audio:          .venv/bin/python tools/gen_audio.py

The review is "chapter 4.5" in the app. It teaches no new words, so nothing is added to the word list.
Old scenes, gossip phrases and letters are read from the chapter files, so they never drift from the lessons.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import P, ROOT, concat, write_json, save_manifest  # noqa: E402

CH = {n: json.load(open(os.path.join(ROOT, 'data', f'chapter-{n}.json'))) for n in range(1, 5)}
VERBS = json.load(open(os.path.join(ROOT, 'data', 'verbs.json')))['verbs']


def opt(fa, tr, en=None):
    return P(fa, tr, en, audio=False)


def old(ch, day, *types):
    """A step from an earlier chapter."""
    d = next(d for d in CH[ch]['days'] if d['number'] == day)
    return next(s for s in d['steps'] if s['type'] in types)


def scene(lines):
    voice = {'Mass': 'd', 'Sam': 'f', 'Neighbor': 'f'}
    out = []
    for spk, fa, tr, en in lines:
        item = P(fa, tr, en, v=voice.get(spk, 'd'), rate='-12%' if spk == 'Neighbor' else None)
        if spk:
            item['speaker'] = spk
        out.append(item)
    return out, concat([x['audio'] for x in out], gap=0.6)


def mc(prompt, options, explain=None):
    q = {'type': 'mc', 'prompt': prompt, 'options': [opt(*o) if isinstance(o, tuple) else o for o in options], 'answer': 0}
    if explain:
        q['explain'] = explain
    return q


def type_q(fa, tr, en):
    return {'type': 'type', 'item': P(fa, tr, en), 'prompt': 'Type what you hear, in English letters.'}


def replay(ch, day, prompt, options, explain):
    s = old(ch, day, 'listen', 'story')
    return {'type': 'scene', 'audio': s['audio'], 'prompt': prompt, 'options': options, 'answer': 0, 'explain': explain,
            'from': f'Chapter {ch}, Day {day}', 'href': f'#chapter/{ch}/day/{day}/step/1'}


# ── Reference: the alphabet ────────────────────────────────
TAUGHT = {}
for c in CH.values():
    for d in c['days']:
        for s in d['steps']:
            if s['type'] == 'script':
                for l in s['letters']:
                    TAUGHT[l['ch']] = l

# letter, short sound, name as spoken aloud, its own name if two letters share one, a word (script, phonetics, English)
ORDER = [
    ('ا', 'ā, or a short vowel', 'الف', None, ('اسم', 'esm', 'name')),
    ('ب', 'b', 'بِ', None, ('بابا', 'bābā', 'dad')),
    ('پ', 'p', 'پِ', None, ('پنیر', 'panir', 'cheese')),
    ('ت', 't', 'تِ', None, ('ترافیک', 'terāfik', 'traffic')),
    ('ث', 's', 'ثِ', None, ('مثلاً', 'masalan', 'for example')),
    ('ج', 'j', 'جیم', None, ('جمعه', 'jome', 'Friday')),
    ('چ', 'ch', 'چِ', None, ('چای', 'chāy', 'tea')),
    ('ح', 'h', 'حِ', 'he-ye jimi', ('حال', 'hāl', 'state, mood')),
    ('خ', 'kh', 'خِ', None, ('خونه', 'khune', 'home')),
    ('د', 'd', 'دال', None, ('در', 'dar', 'door')),
    ('ذ', 'z', 'ذال', None, ('ذرت', 'zorrat', 'corn')),
    ('ر', 'r', 'رِ', None, ('روز', 'ruz', 'day')),
    ('ز', 'z', 'زِ', None, ('زود', 'zud', 'early; quick')),
    ('ژ', 'zh', 'ژِ', None, ('ژاپن', 'zhāpon', 'Japan')),
    ('س', 's', 'سین', None, ('سلام', 'salām', 'hello')),
    ('ش', 'sh', 'شین', None, ('شب', 'shab', 'night')),
    ('ص', 's', 'صاد', None, ('صبح', 'sobh', 'morning')),
    ('ض', 'z', 'ضاد', None, ('مریض', 'mariz', 'sick')),
    ('ط', 't', 'طا', None, ('چطور', 'chetor', 'how')),
    ('ظ', 'z', 'ظا', None, ('ظهر', 'zohr', 'noon')),
    ('ع', '’, a catch in the throat', 'عین', None, ('عجله', 'ajale', 'hurry')),
    ('غ', 'gh', 'غین', None, ('غذا', 'ghazā', 'food')),
    ('ف', 'f', 'فِ', None, ('فردا', 'fardā', 'tomorrow')),
    ('ق', 'gh', 'قاف', None, ('قرمز', 'ghermez', 'red')),
    ('ک', 'k', 'کاف', None, ('کجا', 'kojā', 'where')),
    ('گ', 'g', 'گاف', None, ('گرون', 'gerun', 'expensive')),
    ('ل', 'l', 'لام', None, ('لباس', 'lebās', 'clothes')),
    ('م', 'm', 'میم', None, ('ماشین', 'māshin', 'car')),
    ('ن', 'n', 'نون', None, ('نون', 'nun', 'bread')),
    ('و', 'v, u, or o', 'واو', None, ('وقت', 'vaght', 'time')),
    ('ه', 'h, or a final e', 'هِ', 'he-ye do-cheshm', ('هفته', 'hafte', 'week')),
    ('ی', 'y or i', 'یِ', None, ('یواش', 'yavāsh', 'quietly, slowly')),
]
SEQ = [o[0] for o in ORDER]

TWINS = [
    {'sound': 'z', 'letters': ['ز', 'ذ', 'ض', 'ظ'], 'note': 'ز is the everyday z, and the one in Persian’s own words. The other three come in words borrowed from Arabic.',
     'words': [('زود', 'zud', 'early; quick'), ('غذا', 'ghazā', 'food'), ('مریض', 'mariz', 'sick'), ('ظهر', 'zohr', 'noon')]},
    {'sound': 's', 'letters': ['س', 'ص', 'ث'], 'note': 'س is the everyday s. ص turns up in common Arabic words like sobh. ث is rare.',
     'words': [('سلام', 'salām', 'hello'), ('صبح', 'sobh', 'morning'), ('مثلاً', 'masalan', 'for example')]},
    {'sound': 't', 'letters': ['ت', 'ط'], 'note': 'ت almost always. ط is the flag on a pole.',
     'words': [('تو', 'to', 'you'), ('چطور', 'chetor', 'how')]},
    {'sound': 'h', 'letters': ['ه', 'ح'], 'note': 'They share a name, so Iranians tell them apart by shape: he-ye do-cheshm (two-eyed he) is ه, and he-ye jimi (jim-shaped he) is ح. Only ه can also be a final e.',
     'words': [('هفته', 'hafte', 'week'), ('حال', 'hāl', 'state, mood')]},
    {'sound': 'gh', 'letters': ['ق', 'غ'], 'note': 'One sound in Tehran, two letters.',
     'words': [('قرمز', 'ghermez', 'red'), ('غذا', 'ghazā', 'food')]},
]
SHAPES = [['ب', 'پ', 'ت', 'ث', 'ن', 'ی'], ['ج', 'چ', 'ح', 'خ'], ['د', 'ذ', 'ر', 'ز', 'ژ', 'و'], ['س', 'ش', 'ص', 'ض'], ['ط', 'ظ', 'ک', 'گ', 'ل', 'ا'], ['ع', 'غ', 'ف', 'ق', 'م', 'ه']]


def alphabet():
    out = []
    for ch, short, say, name, ex in ORDER:
        t = TAUGHT[ch]
        out.append({'ch': ch, 'name': name or t['name'], 'short': short, 'sound': t['sound'], 'forms': t['forms'], 'connects': t['connects'],
                    'tip': t['tip'], 'say': P(say, name or t['name'], v='d', rate='-10%')['audio'], 'word': P(*ex)})
    assert len(out) == 32 and sorted(sum(SHAPES, [])) == sorted(SEQ)
    return {
        'letters': out,
        'recital': concat([l['say'] for l in out], gap=0.35),
        'extras': [{k: TAUGHT[c][k] for k in ('ch', 'name', 'sound', 'forms', 'tip')} for c in ('آ', 'ء', 'ئ')],
        'twins': [{**t, 'words': [P(*w) for w in t['words']]} for t in TWINS],
        'shapes': SHAPES,
    }


# ── Reference: the verbs ───────────────────────────────────
def verb_groups():
    groups = [
        {'name': 'Cut and go', 'note': 'The regular ones. Take -an off the infinitive and you have the past stem. Take off the -id, -est, or -d that’s left and you have the present stem.',
         'verbs': ['kharidan', 'khabidan', 'fahmidan', 'pushidan', 'khordan', 'mundan', 'rundan', 'dunestan', 'tunestan', 'khandidan']},
        {'name': 'One sound swaps', 'note': 'The past stem gives the present away once you know the trade: -sht becomes -r (dāsht, dār; gozāsht, zār; bargasht, bargard), -kht becomes -z or -s (pokht, paz; shenākht, shnās), and -st drops away (khāst, khā). Neshast trades -ast for -in: neshin, or just shin when spoken.',
         'verbs': ['dashtan', 'gozashtan', 'bargashtan', 'pokhtan', 'khastan', 'neshastan', 'shenakhtan']},
        {'name': 'Worn down to almost nothing', 'note': 'The busiest verbs. Centuries of fast talk have left the spoken present stem a consonant or two: r, sh, g, d.',
         'verbs': ['raftan', 'shodan', 'goftan', 'dadan', 'avordan', 'shenidan']},
        {'name': 'Two strangers', 'note': 'Past and present don’t look related. Learn both stems together, as a pair, like go and went.',
         'verbs': ['amadan', 'didan', 'kardan', 'gereftan', 'budan']},
    ]
    used = [v for g in groups for v in g['verbs']]
    assert sorted(used) == sorted(VERBS), set(VERBS) ^ set(used)
    # The present stem as it sounds in speech, where that differs from the written one
    spoken = {'raftan': 'r-', 'shodan': 'sh-', 'neshastan': 'shin-', 'goftan': 'g-', 'dadan': 'd-', 'avordan': 'yār-',
              'shenidan': 'shnav-', 'gozashtan': 'zār-', 'budan': 'just the endings'}
    stems = {v: [VERBS[v]['stems']['past'].split(' (')[0], spoken.get(v, VERBS[v]['stems']['present'].split(' (')[0])] for v in used}
    show = {'shodan': 'shodan', 'kardan': 'kardan'}  # the bare verb, not its first compound
    return {'groups': groups, 'stems': stems, 'variant': show, 'model': 'raftan', 'rules': [
        {'name': 'Present', 'pattern': 'mi- + present stem + ending', 'ex': 'present', 'note': 'I go, I’m going, I’ll go. Two exceptions: dāram, I have, never takes mi-, and budan, to be, is only the endings: khubam, I’m well.'},
        {'name': 'Past', 'pattern': 'past stem + ending', 'ex': 'past', 'note': 'I went. For he or she, the bare stem is the whole word: raft.'},
        {'name': 'Subjunctive', 'pattern': 'be- + present stem + ending', 'ex': 'subjunctive', 'note': 'After mikhām, bāyad, shāyad, and bezār. On its own, “we” means let’s: berim!'},
        {'name': 'Command', 'pattern': 'be- + present stem', 'ex': 'imperative', 'note': 'Go! Add -in to be polite, or for more than one person: borin. Raftan and khordan say bo- instead of be-: boro, bokhor.'},
    ], 'negatives': 'For not: ne- before mi- (nemiram), na- everywhere else (naraftam, naram, naro). In the subjunctive and in commands, na- replaces be-. Compounds with kardan and shodan usually leave be- out: sabr konam, boland sho.'}


# ── The conversations ──────────────────────────────────────
MORNING = [
    ('Mass', 'صبح بخیر! بیدار شو، شنبه‌ست.', 'sobh bekheyr! bidār sho, shanbe-st.', 'Good morning! Wake up, it’s Saturday.'),
    ('Sam', 'شنبه‌ست؟ پس بذار بخوابم!', 'shanbe-st? pas bezār bekhābam!', 'It’s Saturday? Then let me sleep!'),
    ('Mass', 'ساعت نه و نیمه. بلند شو، صبحونه حاضره.', 'sā’at noh-o nime. boland sho, sobhune hāzere.', 'It’s nine thirty. Get up, breakfast is ready.'),
    ('Sam', 'دیشب خوب نخوابیدم. خیلی خسته‌ام.', 'dishab khub nakhābidam. kheyli khaste-am.', 'I didn’t sleep well last night. I’m really tired.'),
    ('Mass', 'چرا؟ مریضی؟', 'cherā? marizi?', 'Why? Are you sick?'),
    ('Sam', 'نه، خوبم. فقط دیر خوابیدم.', 'na, khubam. faghat dir khābidam.', 'No, I’m fine. I just went to sleep late.'),
    ('Mass', 'بیا بشین. چای می‌خوای؟', 'biyā beshin. chāy mikhāy?', 'Come sit. Do you want tea?'),
    ('Sam', 'آره، مرسی. نون و پنیر داریم؟', 'āre, mersi. nun-o panir dārim?', 'Yes, thanks. Do we have bread and cheese?'),
    ('Mass', 'پنیر داریم، ولی نون نداریم. یادم رفت بخرم.', 'panir dārim, vali nun nadārim. yādam raft bekharam.', 'We have cheese, but no bread. I forgot to buy it.'),
    ('Sam', 'باشه، من می‌رم می‌خرم.', 'bāshe, man miram mikharam.', 'Okay, I’ll go buy some.'),
    ('Mass', 'اول چایتو بخور! عجله نکن.', 'avval chāyeto bokhor! ajale nakon.', 'Drink your tea first! Don’t rush.'),
    ('Sam', 'بچه‌ها کجان؟', 'bachchehā kojān?', 'Where are the kids?'),
    ('Mass', 'هنوز خوابن.', 'hanuz khāban.', 'They’re still asleep.'),
    ('Sam', 'خب، امروز چی کار کنیم؟', 'khob, emruz chi kār konim?', 'So, what should we do today?'),
    ('Mass', 'من می‌خوام برم خرید. بعدش باید بریم پیشِ مامانت.', 'man mikhām beram kharid. ba’desh bāyad berim pish-e māmānet.', 'I want to go shopping. After that we have to go to your mom’s.'),
    ('Sam', 'امروز؟ حالشو ندارم…', 'emruz? hālesho nadāram…', 'Today? I don’t feel like it…'),
    ('Mass', 'باید بیای! مامانت داره غذا می‌پزه.', 'bāyad biyāy! māmānet dāre ghazā mipaze.', 'You have to come! Your mom’s cooking.'),
    ('Sam', 'پس بریم! گشنمه!', 'pas berim! goshname!', 'Then let’s go! I’m hungry!'),
]
ROAD = [
    ('Sam', 'همه تو ماشینن؟', 'hame tu māshinan?', 'Is everyone in the car?'),
    ('Mass', 'آره. کمربندتو ببند!', 'āre. kamarbandeto beband!', 'Yes. Put on your seatbelt!'),
    ('Sam', 'باشه، باشه. بریم!', 'bāshe, bāshe. berim!', 'Okay, okay. Let’s go!'),
    ('Mass', 'امروز تو می‌رونی؟', 'emruz to miruni?', 'Are you driving today?'),
    ('Sam', 'آره. دیروز تو روندی.', 'āre. diruz to rundi.', 'Yes. You drove yesterday.'),
    ('Mass', 'ببین! جاده خیلی شلوغه.', 'bebin! jādde kheyli sholughe.', 'Look! The road is really busy.'),
    ('Sam', 'وای، دیر می‌شه. به مامانم بگم؟', 'vāy, dir mishe. be māmānam begam?', 'Oh no, we’ll be late. Should I tell my mom?'),
    ('Mass', 'آره، بهش بگو ساعتِ دو میایم.', 'āre, behesh begu sā’at-e do miyāym.', 'Yes, tell her we’re coming at two.'),
    ('Sam', 'بهش گفتم. می‌گه عجله نکنین.', 'behesh goftam. mige ajale nakonin.', 'I told her. She says don’t rush.'),
    ('Mass', 'خب، این هفته چی کار کردی؟ هیچی نگفتی!', 'khob, in hafte chi kār kardi? hichi nagofti!', 'So, what did you do this week? You didn’t tell me anything!'),
    ('Sam', 'سرم خیلی شلوغ بود. سه‌شنبه چهار تا جلسه داشتم.', 'saram kheyli sholugh bud. seshanbe chāhār tā jalase dāshtam.', 'I was swamped. On Tuesday I had four meetings.'),
    ('Mass', 'چهار تا! خسته نباشی.', 'chāhār tā! khaste nabāshi.', 'Four! You poor thing. (may you not be tired)'),
    ('Sam', 'مرسی. تو چی کار کردی؟', 'mersi. to chi kār kardi?', 'Thanks. What did you do?'),
    ('Mass', 'من پریروز یه لباس خریدم. خیلی ارزون بود!', 'man pariruz ye lebās kharidam. kheyli arzun bud!', 'I bought a dress the day before yesterday. It was really cheap!'),
    ('Sam', 'نشونم بده!', 'neshunam bede!', 'Show me!'),
    ('Mass', 'الان نه! داری می‌رونی!', 'alān na! dāri miruni!', 'Not now! You’re driving!'),
    ('Sam', 'راست می‌گی. وای… بنزین نداریم!', 'rāst migi. vāy… benzin nadārim!', 'You’re right. Oh no… we don’t have gas!'),
    ('Mass', 'نگفتم؟! همیشه یادت می‌ره!', 'nagoftam?! hamishe yādet mire!', 'Didn’t I tell you?! You always forget!'),
]
DINNER = [
    ('Mass', 'اینجا خیلی قشنگه!', 'injā kheyli ghashange!', 'It’s so pretty here!'),
    ('Sam', 'آره. چی می‌خوای بخوری؟', 'āre. chi mikhāy bokhori?', 'Yes. What do you want to eat?'),
    ('Mass', 'نمی‌دونم. بذار فکر کنم… تو چی می‌خوری؟', 'nemidunam. bezār fekr konam… to chi mikhori?', 'I don’t know. Let me think… What are you having?'),
    ('Sam', 'من خیلی گشنمه. شاید دو تا غذا بخورم!', 'man kheyli goshname. shāyad do tā ghazā bokhoram!', 'I’m really hungry. Maybe I’ll eat two dinners!'),
    ('Mass', 'هیس! یواش! اون آقا رو ببین.', 'his! yavāsh! un āghā ro bebin.', 'Shh! Quietly! Look at that man.'),
    ('Sam', 'کدوم آقا؟', 'kodum āghā?', 'Which man?'),
    ('Mass', 'نگاه نکن! پشتِ سرته.', 'negāh nakon! posht-e sarete.', 'Don’t look! He’s behind you.'),
    ('Sam', 'پس چطوری ببینمش؟', 'pas chetori bebinamesh?', 'Then how do I see him?'),
    ('Mass', 'یواش… یواش… دیدی؟', 'yavāsh… yavāsh… didi?', 'Slowly… slowly… Did you see?'),
    ('Sam', 'دیدم! خوابه!', 'didam! khābe!', 'I saw! He’s asleep!'),
    ('Mass', 'آره! خانومش هنوز داره باهاش حرف می‌زنه!', 'āre! khānumesh hanuz dāre bāhāsh harf mizane!', 'Yes! His wife is still talking to him!'),
    ('Sam', 'بیچاره! شاید خیلی کار می‌کنه.', 'bichāre! shāyad kheyli kār mikone.', 'Poor guy! Maybe he works a lot.'),
    ('Mass', 'نه بابا، تنبله! همسایه‌ی ما هم همیشه خسته‌س.', 'na bābā, tanbale! hamsāye-ye mā ham hamishe khastas.', 'Oh come on, he’s lazy! Our neighbor’s always tired too.'),
    ('Sam', 'هیس! خانومش داره نگاه می‌کنه!', 'his! khānumesh dāre negāh mikone!', 'Shh! His wife is looking!'),
    ('Mass', 'وای! شاید فارسی بدونه!', 'vāy! shāyad fārsi bedune!', 'Oh no! Maybe she knows Persian!'),
    ('Sam', 'باید بریم؟', 'bāyad berim?', 'Do we have to go?'),
    ('Mass', 'نه! من هنوز شام نخوردم!', 'na! man hanuz shām nakhordam!', 'No! I haven’t had dinner yet!'),
    ('Sam', 'باشه. پس فقط از هوا حرف بزنیم.', 'bāshe. pas faghat az havā harf bezanim.', 'Okay. Then let’s only talk about the weather.'),
    ('Mass', 'هوا… خیلی خوبه!', 'havā… kheyli khube!', 'The weather… is very nice!'),
]
EPISODE5 = [
    ('', 'جمعه شبه. سام و معصومه تو همون رستورانن.', 'jome shabe. sām-o ma’sume tu hamun resturānan.', 'It’s Friday night. Sam and Massoumeh are in that same restaurant.'),
    ('Mass', 'ببین! همسایه اینجاست!', 'bebin! hamsāye injāst!', 'Look! The neighbor’s here!'),
    ('Sam', 'با اون خانومه؟', 'bā un khānume?', 'With that woman?'),
    ('Mass', 'آره. مادرش هم هست. همه لباسِ رسمی پوشیدن!', 'āre. mādaresh ham hast. hame lebās-e rasmi pushidan!', 'Yes. His mother’s here too. They’re all dressed up!'),
    ('Sam', 'خب که چی؟', 'khob ke chi?', 'So what?'),
    ('Mass', 'هیس! داره میاد اینجا!', 'his! dāre miyād injā!', 'Shh! He’s coming over here!'),
    ('Neighbor', 'سلام! شما همسایه‌ی منین، نه؟', 'salām! shomā hamsāye-ye manin, na?', 'Hello! You’re my neighbors, right?'),
    ('Mass', 'آره! ما… ما هیچی ندیدیم!', 'āre! mā… mā hichi nadidim!', 'Yes! We… we didn’t see anything!'),
    ('Neighbor', 'این خواهرمه. پاییز از تهران اومد.', 'in khāharame. pāyiz az tehrān umad.', 'This is my sister. She came from Tehran in the fall.'),
    ('Mass', 'خواهرتون؟!', 'khāharetun?!', 'Your sister?!'),
    ('Sam', 'پس بوقلمون برای اون بود!', 'pas bughalamun barāye un bud!', 'So the turkey was for her!'),
    ('Neighbor', 'آره! خواهرم همیشه شما رو از پنجره می‌بینه. می‌خواد با شما دوست بشه.', 'āre! khāharam hamishe shomā ro az panjere mibine. mikhād bā shomā dust beshe.', 'Yes! My sister always sees you from the window. She wants to be friends with you.'),
    ('Sam', 'معصومه… پس کی جاسوسه؟', 'ma’sume… pas ki jāsuse?', 'Massoumeh… so who’s the spy?'),
    ('Mass', 'هیچی نگو. غذاتو بخور!', 'hichi nagu. ghazāto bokhor!', 'Not a word. Eat your food!'),
]

FOUR = [
    ('raftan', [('هر روز می‌رم پارک.', 'har ruz miram pārk.', 'I go to the park every day.'), ('دیروز رفتم پارک.', 'diruz raftam pārk.', 'Yesterday I went to the park.'),
                ('می‌خوام برم پارک.', 'mikhām beram pārk.', 'I want to go to the park.'), ('برو پارک!', 'boro pārk!', 'Go to the park!')]),
    ('kharidan', [('هر هفته نون می‌خرم.', 'har hafte nun mikharam.', 'I buy bread every week.'), ('دیروز نون خریدم.', 'diruz nun kharidam.', 'Yesterday I bought bread.'),
                  ('باید نون بخرم.', 'bāyad nun bekharam.', 'I have to buy bread.'), ('نون بخر!', 'nun bekhar!', 'Buy bread!')]),
    ('pokhtan', [('امروز شام می‌پزم.', 'emruz shām mipazam.', 'I’m cooking dinner today.'), ('دیشب شام پختم.', 'dishab shām pokhtam.', 'Last night I cooked dinner.'),
                 ('شاید شام بپزم.', 'shāyad shām bepazam.', 'Maybe I’ll cook dinner.'), ('شام بپز!', 'shām bepaz!', 'Cook dinner!')]),
    ('khabidan', [('همیشه دیر می‌خوابم.', 'hamishe dir mikhābam.', 'I always go to sleep late.'), ('دیشب دیر خوابیدم.', 'dishab dir khābidam.', 'Last night I went to sleep late.'),
                  ('بذار بخوابم!', 'bezār bekhābam!', 'Let me sleep!'), ('بخواب!', 'bekhāb!', 'Go to sleep!')]),
    ('amadan', [('الان میام.', 'alān miyām.', 'I’m coming now.'), ('دیروز اومدم.', 'diruz umadam.', 'I came yesterday.'),
                ('باید زود بیام.', 'bāyad zud biyām.', 'I have to come early.'), ('زود بیا!', 'zud biyā!', 'Come quickly!')]),
]

SNAP = [
    P('سلام معصومه! من سامم.', 'salām ma’sume! man sāmam.', 'Hi Massoumeh! I’m Sam.', v='f'),
    P('هر روز یه کم فارسی حرف می‌زنم.', 'har ruz ye kam fārsi harf mizanam.', 'I speak a little Persian every day.', v='f'),
    P('دیروز رفتم سرِ کار. خیلی خسته شدم.', 'diruz raftam sar-e kār. kheyli khaste shodam.', 'Yesterday I went to work. I got really tired.', v='f'),
    P('امشب می‌خوام با تو شام بخورم.', 'emshab mikhām bā to shām bokhoram.', 'Tonight I want to eat dinner with you.', v='f'),
    P('بعدش باید بریم همسایه رو ببینیم!', 'ba’desh bāyad berim hamsāye ro bebinim!', 'After that we have to go see the neighbor!', v='f'),
]


def sort_q(words):
    """Tap words into dictionary order. The builder checks that they really are in order."""
    key = lambda w: [SEQ.index(c) for c in w[0].replace('آ', 'ا')]  # noqa: E731
    assert [key(w) for w in words] == sorted(key(w) for w in words), words
    return {'type': 'build', 'prompt': 'Dictionary order: tap the words from first to last.', 'en': 'dictionary order', 'tiles': [opt(*w) for w in words],
            'explain': 'Go by the first letter; if it’s the same, by the second.'}


def spell_q(right, wrong, tr, en, explain):
    return {'type': 'mc', 'prompt': f'How do you spell {tr} ({en})?', 'options': [opt(x, tr) for x in [right] + wrong], 'answer': 0, 'explain': explain}


def alpha(title, letters, intro, questions, minutes=5):
    return {'type': 'alpha', 'title': title, 'minutes': minutes, 'instruction': intro, 'letters': letters, 'questions': questions}


def talk(topic, openers, practice, note):
    return {'type': 'talk', 'title': 'Talk with Mass', 'topic': topic, 'openers': [P(*o) for o in openers], 'practice': [opt(*p) for p in practice], 'massNote': note}


def roleplay(title, lines):
    return {'type': 'roleplay', 'title': title, 'minutes': 5, 'lines': lines,
            'instruction': 'Now you’re in it. Mass speaks, then it’s your turn: say your line out loud from the English, then check yourself. Nobody’s listening, so be bad at it. Then switch and play Mass.'}


def day1():
    lines, full = scene(MORNING)
    return {
        'number': 1, 'title': P('شنبه صبح', 'shanbe sobh', 'Saturday morning'),
        'subtitle': 'A checkup, a recording, and the first long conversation',
        'objective': 'Find out what stuck and what didn’t, then follow an 18-line conversation from start to finish.',
        'steps': [
            {'type': 'checkup', 'title': 'Checkup: what stuck?', 'minutes': 7, 'per': 6,
             'instruction': 'Six questions each on words, verbs, letters, and listening, drawn from all four chapters. Don’t look anything up. You’ll get a score for each, and you’ll take it again on Day 5.'},
            {'type': 'snapshot', 'title': 'Record yourself: before', 'minutes': 3, 'slot': 'before', 'lines': SNAP,
             'instruction': 'Listen once, then record all five lines in one go. Don’t practice. This is the “before” picture. It’s saved only in this browser, so use the same laptop or phone on Day 5.'},
            {'type': 'listen', 'title': 'Conversation 1: Saturday morning', 'minutes': 5, 'audio': full, 'lines': lines,
             'instruction': 'The longest scene yet, made from words you know. Listen to all of it twice before you read anything. You won’t catch every word, and you don’t have to.',
             'questions': [mc('Why is Sam tired?', ['He went to sleep late', 'He’s sick', 'He was at work', 'The kids woke him up']),
                           mc('What’s missing from breakfast?', ['bread', 'cheese', 'tea', 'milk']),
                           mc('What finally changes Sam’s mind about going?', ['His mom is cooking', 'The kids want to go', 'Mass gets upset', 'It’s snowing'])]},
            roleplay('You’re Sam: Saturday morning', lines),
            alpha('The alphabet in order, 1 to 8', SEQ[0:8], 'You learned the letters by shape. This week you learn them in the order Iranians do, the order of every dictionary and phone list. Say each name out loud.',
                  [sort_q([('آب', 'āb', 'water'), ('برف', 'barf', 'snow'), ('پارک', 'pārk', 'park'), ('تو', 'to', 'you')]),
                   spell_q('حال', ['هال'], 'hāl', 'state, mood', 'hāl takes ح, he-ye jimi. With ه it’s a different word: hāl, a hallway.')]),
            {'type': 'notebook', 'title': 'In your notebook', 'minutes': 10, 'print': True, 'tasks': [
                'Title a fresh page “The big review” and write down your four checkup scores.',
                'Write the first eight letters in order, from memory: alone, then in their start, middle, and end shapes.',
                'Pick three of Sam’s lines from Saturday morning. Write them in phonetics, then in script.',
            ]},
            talk('Saturday at our house', [('امروز چی کار کنیم؟', 'emruz chi kār konim?', 'What should we do today?'), ('دیشب خوب خوابیدی؟', 'dishab khub khābidi?', 'Did you sleep well last night?')],
                 [('حالشو ندارم', 'hālesho nadāram'), ('یادم رفت', 'yādam raft'), ('بذار بخوابم', 'bezār bekhābam'), ('گشنمه', 'goshname')],
                 'Sam is reviewing everything from the last four chapters this week. Have an ordinary morning conversation in Farsi, and don’t slow down until he asks: “yavāsh!”'),
        ],
    }


def day2():
    lines, full = scene(ROAD)
    return {
        'number': 2, 'title': P('گوش بده', 'gush bede', 'Listen'),
        'subtitle': 'Old scenes with no text, every sound pair, dictation, and the drive',
        'objective': 'Follow scenes you’ve met before by ear alone, and catch fast sounds without seeing them.',
        'steps': [
            {'type': 'warmup', 'title': 'Warm-up: all four chapters', 'minutes': 2, 'count': 8, 'reviewAll': True, 'instruction': 'Words from Chapters 1 to 4, in no order at all.'},
            {'type': 'check', 'title': 'By ear alone', 'minutes': 5, 'instruction': 'Five old scenes, with no words to lean on. Play each one as often as you like, then answer.', 'questions': [
                replay(1, 3, 'How is Mass doing?', ['Tired, and not in the mood', 'Sick', 'Hungry', 'In a hurry'], 'khaste-am… hosele nadāram: I’m tired, I’m not in the mood.'),
                replay(2, 2, 'What’s Mass’s complaint?', ['Sam is never home', 'Sam forgot dinner', 'Sam didn’t call', 'Sam is always tired'], 'to hichvaght khune nisti! You’re never home!'),
                replay(2, 3, 'What time does school get out?', ['3:15', '3:00', '2:45', '3:30'], 'na, se-o rob’: no, quarter past three.'),
                replay(3, 3, 'Why won’t Sam stay home?', ['He has a meeting', 'He feels fine', 'He has no medicine', 'It’s cold in the house'], 'sā’at-e dah jalase dāram: I have a meeting at ten.'),
                replay(4, 2, 'What’s the joke at the end?', ['They haven’t left the house yet', 'They’re out of gas', 'Sam forgot the kids', 'The road is closed'], 'hanuz tu khune-im! We’re still in the house!'),
            ]},
            {'type': 'earmix', 'title': 'Every sound pair so far', 'minutes': 4, 'rounds': 14, 'instruction': 'All the pairs from four chapters, shuffled, in both voices. Pairs you’ve missed come up more often.'},
            {'type': 'check', 'title': 'Dictation', 'minutes': 4, 'instruction': 'Short lines at full speed. Type what you hear in English letters; spelling is graded kindly.', 'questions': [
                type_q('دیر شد', 'dir shod', 'It got late'), type_q('نمی‌دونم', 'nemidunam', 'I don’t know'), type_q('کجا رفتی؟', 'kojā rafti?', 'Where did you go?'),
                type_q('یادم رفت', 'yādam raft', 'I forgot'), type_q('بذار ببینم', 'bezār bebinam', 'Let me see'), type_q('نباید بفهمه', 'nabāyad befahme', 'He mustn’t find out'),
            ]},
            {'type': 'listen', 'title': 'Conversation 2: in the car', 'minutes': 5, 'audio': full, 'lines': lines,
             'instruction': 'Same Saturday, an hour later. Past, present, and plans all mixed together, the way people really talk. Twice through before reading.',
             'questions': [mc('Who drove yesterday?', ['Mass', 'Sam', 'Sam’s mom', 'Nobody']),
                           mc('What was Sam’s Tuesday like?', ['Four meetings', 'He was sick', 'He went shopping', 'He stayed home']),
                           mc('What does Sam discover at the end?', ['They need gas', 'They forgot the kids', 'It’s the wrong road', 'The dress was expensive'])]},
            roleplay('You’re Sam: in the car', lines),
            alpha('The alphabet in order, 9 to 16', SEQ[8:16], 'Three of these eight sound the same to you from now on: ذ and ز are both z, and you’ll meet two more tomorrow.',
                  [sort_q([('جمعه', 'jome', 'Friday'), ('چای', 'chāy', 'tea'), ('حال', 'hāl', 'state, mood'), ('خونه', 'khune', 'home')]),
                   sort_q([('روز', 'ruz', 'day'), ('زود', 'zud', 'early'), ('سیب', 'sib', 'apple'), ('شب', 'shab', 'night')])]),
            {'type': 'notebook', 'title': 'In your notebook', 'minutes': 10, 'print': True, 'tasks': [
                'Play Conversation 2 one line at a time and write the first six lines in phonetics, by ear. Then check.',
                'Write letters 9 to 16 in order from memory. Circle the ones that never join forward.',
                'List the sound pairs you missed today. Say each pair ten times.',
            ]},
            talk('What did you do this week?', [('این هفته چی کار کردی؟', 'in hafte chi kār kardi?', 'What did you do this week?'), ('نشونم بده!', 'neshunam bede!', 'Show me!')],
                 [('پریروز', 'pariruz'), ('جلسه داشتم', 'jalase dāshtam'), ('خریدم', 'kharidam'), ('بعدش', 'ba’desh'), ('خوش گذشت', 'khosh gozasht')],
                 'Tell Sam about your week at your normal speed, in three or four sentences. Then ask him to tell it back to you.'),
        ],
    }


def day3():
    return {
        'number': 3, 'title': P('فعل‌ها', 'fe’lhā', 'The verbs'),
        'subtitle': 'Twenty-six verbs on one page, then switching between tenses at speed',
        'objective': 'Turn any sentence you know from now to yesterday, to “I want to,” and to an order.',
        'steps': [
            {'type': 'warmup', 'title': 'Warm-up: all four chapters', 'minutes': 2, 'count': 8, 'reviewAll': True, 'instruction': 'Words from Chapters 1 to 4.'},
            {'type': 'verbsheet', 'title': 'The verb sheet', 'minutes': 4,
             'instruction': 'You know 26 verbs, and six endings run all of them. What changes is the stem, so learn each verb as a pair: past stem, present stem. The whole sheet has its own page, and you can print it.'},
            {'type': 'fourways', 'title': 'One sentence, four ways', 'minutes': 5,
             'instruction': 'Each chapter gave you a piece of this. Read down each card out loud: now, then, want or must, command. Listen for the one part that changes.',
             'frames': [{'verb': VERBS[v]['inf']['tr'], 'rows': [P(*r) for r in rows]} for v, rows in FOUR]},
            {'type': 'shift', 'title': 'Switch!', 'minutes': 5, 'count': 12, 'instruction': 'You get one form. Change it to the one asked for. Say it before you tap, and go fast. Verbs you’ve missed come up more often.'},
            {'type': 'verbgym', 'title': 'Verb gym: all 26', 'minutes': 4, 'count': 10, 'instruction': 'Every verb, every tense, any person.'},
            alpha('The alphabet in order, 17 to 24', SEQ[16:24], 'The Arabic neighborhood: ص ض ط ظ ع غ mostly live in borrowed words. That’s why Persian ended up with three s’s, two t’s, and four z’s.',
                  [spell_q('صبح', ['سبح', 'ثبح'], 'sobh', 'morning', 'sobh takes ص (and ends in ح).'), spell_q('ظهر', ['زهر', 'ضهر'], 'zohr', 'noon', 'zohr takes ظ. With ز, زهر is zahr: poison.'),
                   spell_q('مریض', ['مریز', 'مریظ'], 'mariz', 'sick', 'mariz ends in ض, like hāzer.'), spell_q('غذا', ['قذا', 'غزا'], 'ghazā', 'food', 'ghazā takes غ and ذ.')]),
            {'type': 'notebook', 'title': 'In your notebook', 'minutes': 10, 'print': True, 'tasks': [
                'Make your own verb sheet: 26 lines, with the infinitive, past stem, and present stem in phonetics. Do it from memory first, then fix it against the printed one.',
                'Take one sentence from your own day and write it four ways.',
                'Write letters 17 to 24 in order from memory.',
            ]},
            talk('Yesterday, today, tomorrow', [('دیروز چی کار کردی؟', 'diruz chi kār kardi?', 'What did you do yesterday?'), ('فردا می‌خوای چی کار کنی؟', 'fardā mikhāy chi kār koni?', 'What do you want to do tomorrow?')],
                 [('رفتم', 'raftam'), ('می‌رم', 'miram'), ('می‌خوام برم', 'mikhām beram'), ('باید', 'bāyad'), ('شاید', 'shāyad')],
                 'Ask Sam the same question three ways: about yesterday, today, and tomorrow. When he gets a verb wrong, just say it back the right way and keep going.'),
        ],
    }


def day4():
    ep, full = scene(EPISODE5)
    eps = [old(n, 4, 'story') for n in range(1, 5)]
    recap = ['The neighbor leaves late every day. Sam thinks he’s tired. Mass thinks he’s lazy.',
             'Thanksgiving. The man who never has guests carries in a huge turkey. Who’s it for?',
             'The guests were his mother and a pretty young woman. They laughed the whole time.',
             'He goes out with the young woman, and she drives. Maybe to our restaurant.']
    titles = ['The neighbor', 'The turkey', 'Did you hear?', 'The spy']
    read = [{k: v for k, v in l.items()} for d in (1, 2) for l in old(1, d, 'listen')['lines']]
    return {
        'number': 4, 'title': P('همسایه', 'hamsāye', 'The neighbor'),
        'subtitle': 'The whole saga, the final episode, and reading what you could once only hear',
        'objective': 'Follow a whole story across five episodes, and read your first scenes in Persian script.',
        'steps': [
            {'type': 'warmup', 'title': 'Warm-up: all four chapters', 'minutes': 2, 'count': 6, 'reviewAll': True, 'instruction': 'Words from Chapters 1 to 4.'},
            {'type': 'saga', 'title': 'The story so far', 'minutes': 5, 'audio': concat([e['audio'] for e in eps], gap=1.5),
             'instruction': 'Four weeks of neighbor gossip in about three minutes. Play it straight through with your eyes closed, then use the episodes to fill any gaps.',
             'episodes': [{'n': i + 1, 'title': titles[i], 'recap': recap[i], 'audio': e['audio'], 'href': f'#chapter/{i + 1}/day/4/step/1'} for i, e in enumerate(eps)]},
            {'type': 'story', 'title': 'Episode 5: The sister', 'minutes': 6, 'audio': full, 'lines': ep,
             'instruction': 'The last episode. Everyone is finally in the same room. Listen to all of it before you read.',
             'questions': [mc('Who is the young woman?', ['the neighbor’s sister', 'his wife', 'his coworker', 'a guest from work']),
                           mc('Who was the turkey for?', ['the sister', 'the mother', 'Sam and Mass', 'nobody']),
                           mc('Who has been watching from the window?', ['the sister, as well as Mass', 'only Mass', 'the mother', 'the neighbor'])]},
            {'type': 'secret', 'title': 'Read what you could only hear', 'minutes': 5, 'items': read,
             'instruction': 'These are the first two scenes of the course, in order. In Chapter 1 the script was decoration. Read each line out loud, then tap to check.'},
            {'type': 'bingo', 'title': 'Gossip bingo: the mission', 'minutes': 2,
             'instruction': 'All 32 gossip phrases, split between two cards: one for you, one for Mass. Go somewhere public this weekend. Use a phrase in a real whisper, and tick it off. Four in a row wins.'},
            alpha('The alphabet in order, 25 to 32', SEQ[24:32], 'The last eight. Notice the order at the very end: vāv, he, ye. ه comes after و, which catches everyone the first time.',
                  [sort_q([('کار', 'kār', 'work'), ('کجا', 'kojā', 'where'), ('کفش', 'kafsh', 'shoe'), ('کوه', 'kuh', 'mountain')]),
                   sort_q([('لباس', 'lebās', 'clothes'), ('ماشین', 'māshin', 'car'), ('نون', 'nun', 'bread'), ('هفته', 'hafte', 'week')])]),
            {'type': 'notebook', 'title': 'In your notebook', 'minutes': 10, 'print': True, 'tasks': [
                'Retell the neighbor saga in five sentences of phonetics, one per episode. Use avval, ba’desh, yeho, and ākharesh.',
                'Copy four lines of the very first scene in script. Read them aloud without the phonetics.',
                'Write letters 25 to 32 in order from memory.',
            ]},
            talk('Tell me about the neighbor', [('شنیدی؟', 'shenidi?', 'Did you hear?'), ('می‌دونی چی شد؟', 'miduni chi shod?', 'Do you know what happened?')],
                 [('خواهرش بود', 'khāharesh bud'), ('خودم دیدم', 'khodam didam'), ('دروغ می‌گه', 'dorugh mige'), ('آخرش', 'ākharesh')],
                 'Sam has a five-episode story to tell you, about a neighbor, a turkey, and a spy. Let him tell it in Farsi, and interrupt with questions: ki? kojā? cherā?'),
        ],
    }


def day5():
    lines, full = scene(DINNER)
    games = [
        ('Bābā mige', 'Simon Says, from Chapter 1. Two minutes, everyone on their feet. Only move if you hear “Bābā mige.” The last one standing gives the next orders.',
         [('بابا می‌گه بشین!', 'bābā mige beshin!', 'Dad says sit!'), ('بابا می‌گه بلند شو!', 'bābā mige boland sho!', 'Dad says get up!'), ('بیا!', 'biyā!', 'Come! (a trap: nobody said Bābā mige)')]),
        ('Sā’at chande, āghā gorge?', 'What’s the time, Mr. Wolf, from Chapter 2. Play it down the hallway. Count the steps out loud in Persian.',
         [('ساعت چنده، آقا گرگه؟', 'sā’at chande, āghā gorge?', 'What time is it, Mr. Wolf?'), ('ساعتِ چهاره.', 'sā’at-e chāhāre.', 'It’s four o’clock.'), ('وقتِ شامه!', 'vaght-e shāme!', 'It’s dinner time!')]),
        ('Raftam bāzār', 'The memory game from Chapter 3, at the dinner table. Each person repeats the list and adds one thing. English is fine for words nobody knows.',
         [('رفتم بازار، یه سیب خریدم.', 'raftam bāzār, ye sib kharidam.', 'I went to the market and bought an apple.'), ('نوبتِ توئه!', 'nowbat-e to-e!', 'It’s your turn!')]),
        ('Pārk yā khune?', 'From Chapter 4. Offer two choices, as silly as you like. They have to answer with a whole sentence that starts with mikhām.',
         [('پارک یا خونه؟', 'pārk yā khune?', 'The park or home?'), ('می‌خوام برم پارک!', 'mikhām beram pārk!', 'I want to go to the park!'), ('بریم!', 'berim!', 'Let’s go!')]),
    ]
    return {
        'number': 5, 'title': P('سرِ شام', 'sar-e shām', 'At dinner'),
        'subtitle': 'Gossip over dinner, the whole alphabet, and the second checkup',
        'objective': 'Hold up your half of a long, fast, whispered conversation, and see how far the week took you.',
        'steps': [
            {'type': 'listen', 'title': 'Conversation 3: gossip at dinner', 'minutes': 5, 'audio': full, 'lines': lines,
             'instruction': 'Saturday night, a nice restaurant, and a man at the next table. This is the dream, in 19 lines. Twice through before reading. One small new piece: bāhāsh, “with him,” is bā (with) + -ash.',
             'questions': [mc('What’s funny about the man at the next table?', ['He’s asleep, and his wife is still talking', 'He’s eating two dinners', 'He looks like the neighbor', 'He’s wearing two jackets']),
                           mc('What are they suddenly afraid of?', ['The wife may know Persian', 'The neighbor is there', 'They forgot their money', 'The food is bad']),
                           mc('What do they decide to do?', ['Talk about the weather', 'Go home', 'Switch tables', 'Say hello'])]},
            roleplay('You’re Sam: gossip at dinner', lines),
            alpha('All 32, in order', SEQ, 'No cards this time. Play the recital and say it along with her, twice. Then the questions come from the whole alphabet.',
                  [sort_q([('آب', 'āb', 'water'), ('خونه', 'khune', 'home'), ('صبح', 'sobh', 'morning'), ('قرمز', 'ghermez', 'red'), ('یواش', 'yavāsh', 'quietly')]),
                   sort_q([('مادر', 'mādar', 'mother'), ('ماشین', 'māshin', 'car'), ('مریض', 'mariz', 'sick'), ('من', 'man', 'I')])], 5),
            {'type': 'checkup', 'title': 'Checkup, again', 'minutes': 7, 'per': 6, 'compare': True,
             'instruction': 'The same test as Day 1 with new questions. Then see the two scores side by side.'},
            {'type': 'snapshot', 'title': 'Record yourself: after', 'minutes': 3, 'slot': 'after', 'lines': SNAP,
             'instruction': 'The same five lines as Day 1. Listen, record, then play the two back to back.'},
            {'type': 'games', 'title': 'Family game night', 'minutes': 0, 'instruction': 'One game from each chapter, about five minutes each. Play them in this order: it starts loud and ends at the table. Let the girls run whichever one they know best.',
             'games': [{'name': n, 'how': h, 'items': [P(*i) for i in items]} for n, h, items in games]},
            {'type': 'notebook', 'title': 'In your notebook', 'minutes': 10, 'print': True, 'tasks': [
                'Write the whole alphabet in order, from memory. Time yourself.',
                'Write your new checkup scores beside the old ones. Under them, list the five things you most want to fix.',
                'Write a six-line conversation between you and Mass in phonetics. Use a past, a present, a mikhām, and a piece of gossip.',
            ]},
            talk('Dinner, all in Farsi', [('چی می‌خوای بخوری؟', 'chi mikhāy bokhori?', 'What do you want to eat?'), ('اون آقا رو ببین!', 'un āghā ro bebin!', 'Look at that man!')],
                 [('یواش!', 'yavāsh!'), ('دیدی؟', 'didi?'), ('بیچاره!', 'bichāre!'), ('شاید فارسی بدونه!', 'shāyad fārsi bedune!'), ('خب که چی؟', 'khob ke chi?')],
                 'Try for ten minutes of dinner with no English. When Sam gets stuck, he’s allowed to point, act it out, or say “yādam raft.”'),
        ],
    }


def unit():
    return {
        'number': 4.5, 'review': True, 'label': 'Review 1', 'season': 1,
        'title': P('مرورِ بزرگ', 'morur-e bozorg', 'The big review'),
        'description': 'Five days to pull Chapters 1 to 4 together: long conversations, the whole alphabet in order, all 26 verbs, and the end of the neighbor story. No new words.',
        'objectives': [
            'Follow three long conversations, and play your half of each.',
            'Say and write the alphabet in order, and put words in dictionary order.',
            'Move any of 26 verbs between present, past, subjunctive, and command without stopping.',
            'Follow old scenes by ear alone, and read your first two in script.',
            'Use all 32 gossip phrases out in the world.',
        ],
        'letters': [], 'words': [], 'labels': [],
        'days': [day1(), day2(), day3(), day4(), day5()],
        'weekendCards': [
            {'day': 'Saturday', 'topic': 'The gossip mission', 'openers': [P('بریم بیرون!', 'berim birun!', 'Let’s go out!'), P('اون خانومو ببین.', 'un khānum-o bebin.', 'Look at that woman.')],
             'practice': [opt('یواش!', 'yavāsh!'), opt('نگاه نکن!', 'negāh nakon!'), opt('بعداً می‌گم', 'ba’dan migam'), opt('به کسی نگو!', 'be kasi nagu!')],
             'massNote': 'You and Sam each have a gossip bingo card with 16 phrases. Go somewhere with people to watch. A phrase only counts if it’s whispered about something real.'},
            {'day': 'Sunday', 'topic': 'Family game night', 'openers': [P('بیاین بازی کنیم!', 'biyāyn bāzi konim!', 'Come on, let’s play!'), P('نوبتِ کیه؟', 'nowbat-e kie?', 'Whose turn is it?')],
             'practice': [opt('بابا می‌گه', 'bābā mige'), opt('نوبتِ توئه', 'nowbat-e to-e'), opt('دوباره!', 'dobāre!')],
             'massNote': 'Four quick games in Farsi with the girls. You’re the judge, and your word is final.'},
        ],
    }


def check_letters(u):
    norm = lambda s: ''.join(c for c in s if '؀' <= c <= 'ۿ' and c not in 'ًٌٍَُِّْٰٔ‌،؛؟ـ')  # noqa: E731
    bad = [i['fa'] for d in u['days'] for s in d['steps'] if s['type'] == 'secret' for i in s['items'] if set(norm(i['fa'])) - set(TAUGHT)]
    if bad:
        raise SystemExit(f'Letters not yet taught: {bad}')


if __name__ == '__main__':
    ref = {'alphabet': alphabet(), 'verbs': verb_groups()}
    u = unit()
    check_letters(u)
    write_json('data/reference.json', ref)
    write_json('data/review-4.json', u)
    save_manifest()
