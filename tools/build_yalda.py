"""Build the Yalda night page (data/yalda.json): a one-page kit, not a chapter.

Run from the project root:  python3 tools/build_yalda.py
Then generate audio:          .venv/bin/python tools/gen_audio.py

The verses were checked against Ganjoor (ganjoor.net/hafez/ghazal/sh<number>).
Hafez is read with written (not spoken) pronunciation, as anyone reciting him would.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import P, concat, write_json, save_manifest  # noqa: E402


def g(fa, tr, en):
    """A gloss word: no audio of its own."""
    return P(fa, tr, en, audio=False)


def fal(number, name, lines, gloss, answer):
    items = [P(fa, tr, en, v='f') for fa, tr, en in lines]
    return {'number': number, 'name': name, 'lines': items, 'audio': concat([i['audio'] for i in items], gap=0.4),
            'gloss': gloss, 'answer': answer}


FALS = [
    fal(255, 'Lost Joseph', [
        ('یوسفِ گم‌گشته بازآید به کنعان، غم مخور', 'yusof-e gomgashte bāz āyad be kan’ān, gham makhor', 'Lost Joseph will come home to Canaan. Don’t grieve.'),
        ('کلبه‌ی احزان شود روزی گلستان، غم مخور', 'kolbe-ye ahzān shavad ruzi golestān, gham makhor', 'The hut of sorrows will one day be a rose garden. Don’t grieve.'),
        ('ای دلِ غمدیده، حالت بِه شود، دل بد مکن', 'ey del-e ghamdide, hālat beh shavad, del bad makon', 'O grieving heart, you’ll be well again. Don’t lose hope.'),
        ('وین سرِ شوریده باز آید به سامان، غم مخور', 'vin sar-e shuride bāz āyad be sāmān, gham makhor', 'And this frantic head will find its calm. Don’t grieve.'),
    ], [
        g('یوسف', 'yusof', 'Joseph'), g('گم‌گشته', 'gomgashte', 'lost'), g('باز آید', 'bāz āyad', 'comes back (Mass: barmigarde)'),
        g('به', 'be', 'to'), g('کنعان', 'kan’ān', 'Canaan'), g('غم', 'gham', 'grief'), g('مخور', 'makhor', 'don’t eat! (Mass: nakhor)'),
        g('کلبه‌ی احزان', 'kolbe-ye ahzān', 'hut of sorrows'), g('شود', 'shavad', 'becomes (Mass: mishe)'), g('روزی', 'ruzi', 'one day'),
        g('گلستان', 'golestān', 'rose garden'), g('ای دل', 'ey del', 'O heart'), g('غمدیده', 'ghamdide', 'that has seen grief'),
        g('حالت', 'hālat', 'your state (Mass: hālet)'), g('به', 'beh', 'better, well'), g('دل بد مکن', 'del bad makon', 'don’t lose hope (“don’t make your heart bad”)'),
        g('وین', 'vin', 'and this'), g('سر', 'sar', 'head'), g('شوریده', 'shuride', 'frantic, wild'), g('به سامان', 'be sāmān', 'into order'),
    ], 'What’s missing comes back, and the sad house blooms. The kindest fāl in the book.'),
    fal(183, 'Rescue before dawn', [
        ('دوش وقتِ سحر از غصه نجاتم دادند', 'dush vaght-e sahar az ghosse nejātam dādand', 'Last night, just before dawn, they set me free from sorrow,'),
        ('واندر آن ظلمتِ شب آبِ حیاتم دادند', 'vandar ān zolmat-e shab āb-e hayātam dādand', 'and in that darkness of night they gave me the water of life.'),
    ], [
        g('دوش', 'dush', 'last night (Mass: dishab)'), g('وقتِ سحر', 'vaght-e sahar', 'the time before dawn'), g('از', 'az', 'from'),
        g('غصه', 'ghosse', 'sorrow'), g('نجاتم', 'nejātam', 'rescue, to me'), g('دادند', 'dādand', 'they gave (Mass: dādan)'),
        g('واندر', 'vandar', 'and in'), g('آن', 'ān', 'that (Mass: un)'), g('ظلمتِ شب', 'zolmat-e shab', 'the dark of night'),
        g('آبِ حیاتم', 'āb-e hayātam', 'the water of life, to me'),
    ], 'Yes, after a wait. The help comes at the darkest hour.'),
    fal(115, 'The tree of friendship', [
        ('درختِ دوستی بنشان که کامِ دل به بار آرد', 'derakht-e dusti benshān ke kām-e del be bār ārad', 'Plant the tree of friendship: its fruit is the heart’s desire.'),
        ('نهالِ دشمنی برکن که رنجِ بی‌شمار آرد', 'nahāl-e doshmani bar kan ke ranj-e bishomār ārad', 'Pull up the sapling of enmity: it brings pains past counting.'),
    ], [
        g('درختِ دوستی', 'derakht-e dusti', 'tree of friendship'), g('بنشان', 'benshān', 'plant! (“make it sit,” from neshastan)'), g('که', 'ke', 'because, for'),
        g('کامِ دل', 'kām-e del', 'the heart’s desire'), g('به بار آرد', 'be bār ārad', 'brings to fruit (Mass: miyāre)'), g('نهالِ دشمنی', 'nahāl-e doshmani', 'sapling of enmity'),
        g('برکن', 'bar kan', 'pull up!'), g('رنج', 'ranj', 'pain, trouble'), g('بی‌شمار', 'bishomār', 'countless'), g('آرد', 'ārad', 'brings'),
    ], 'Advice, not a forecast. Make the call. Drop the grudge.'),
    fal(179, 'It won’t last', [
        ('رسید مژده که ایامِ غم نخواهد ماند', 'resid mozhde ke ayyām-e gham nakhāhad mānd', 'Good news has come: the days of grief won’t last.'),
        ('چنان نماند، چنین نیز هم نخواهد ماند', 'chonān namānd, chonin niz ham nakhāhad mānd', 'That didn’t last, and this won’t last either.'),
    ], [
        g('رسید', 'resid', 'arrived'), g('مژده', 'mozhde', 'good news'), g('که', 'ke', 'that'), g('ایامِ غم', 'ayyām-e gham', 'days of grief'),
        g('نخواهد ماند', 'nakhāhad mānd', 'will not stay (Mass: nemimune)'), g('چنان', 'chonān', 'like that'), g('نماند', 'namānd', 'didn’t stay (Mass: namund)'),
        g('چنین', 'chonin', 'like this'), g('نیز هم', 'niz ham', 'also, too'),
    ], 'Whatever is hard is already on its way out the door.'),
    fal(374, 'Split the sky', [
        ('بیا تا گل برافشانیم و می در ساغر اندازیم', 'biyā tā gol bar afshānim o mey dar sāghar andāzim', 'Come, let’s scatter flowers and pour wine in the cup,'),
        ('فلک را سقف بشکافیم و طرحی نو دراندازیم', 'falak rā saghf beshkāfim o tarhi now dar andāzim', 'split open the roof of the sky, and draw up a new design.'),
    ], [
        g('بیا', 'biyā', 'come!'), g('تا', 'tā', 'so that'), g('گل', 'gol', 'flower'), g('برافشانیم', 'bar afshānim', 'let’s scatter'), g('می', 'mey', 'wine'),
        g('در ساغر', 'dar sāghar', 'in the cup'), g('اندازیم', 'andāzim', 'let’s pour (“let’s throw”)'), g('فلک را', 'falak rā', 'the sky (+ object marker)'),
        g('سقف', 'saghf', 'roof'), g('بشکافیم', 'beshkāfim', 'let’s split'), g('طرحی', 'tarhi', 'a design'), g('نو', 'now', 'new, as in Nowruz'), g('دراندازیم', 'dar andāzim', 'let’s lay out'),
    ], 'Start the new thing, and start it big. All four verbs are your Chapter 4 “let’s.”'),
    fal(166, 'The long night ends', [
        ('روزِ هجران و شبِ فُرقتِ یار آخر شد', 'ruz-e hejrān o shab-e forghat-e yār ākhar shod', 'The day of parting and the night away from the one I love are over.'),
        ('زدم این فال و گذشت اختر و کار آخر شد', 'zadam in fāl o gozasht akhtar o kār ākhar shod', 'I drew this fāl, the bad star passed, and it was done.'),
    ], [
        g('روزِ هجران', 'ruz-e hejrān', 'day of parting'), g('شبِ فُرقت', 'shab-e forghat', 'night of separation'), g('یار', 'yār', 'beloved, friend'),
        g('آخر شد', 'ākhar shod', 'ended'), g('زدم', 'zadam', 'I struck, I drew'), g('این فال', 'in fāl', 'this fāl'), g('گذشت', 'gozasht', 'passed'),
        g('اختر', 'akhtar', 'star'), g('کار', 'kār', 'the matter'),
    ], 'Hafez wrote this one about drawing a fāl. The wait is over.'),
]

TABLE = [
    P('یلدا مبارک!', 'yaldā mobārak!', 'Happy Yalda!'),
    P('امشب بلندترین شبِ ساله.', 'emshab bolandtarin shab-e sāle.', 'Tonight is the longest night of the year.'),
    P('انار می‌خوای؟', 'anār mikhāy?', 'Do you want pomegranate?'),
    P('هندونه بیار!', 'hendune biyār!', 'Bring the watermelon!', w='هندوانه بیار!', wtr='hendevāne biyār!'),
    P('امشب نخوابیم!', 'emshab nakhābim!', 'Let’s not sleep tonight!'),
]
ASKING = [
    P('یه فال بگیریم!', 'ye fāl begirim!', 'Let’s draw a fāl!'),
    P('نیت کن!', 'niyyat kon!', 'Make your wish! (silently)'),
    P('نوبتِ توئه.', 'nowbat-e to-e.', 'It’s your turn.'),
    P('تو بخون!', 'to bekhun!', 'You read it!'),
    P('یعنی چی؟', 'ya’ni chi?', 'What does it mean?'),
    P('فالت خوبه!', 'fālet khube!', 'Your fāl is a good one!'),
]
RIDDLES = [
    {'lines': [P('قرمزه، گرده، تاج داره.', 'ghermeze, gerde, tāj dāre.', 'It’s red, it’s round, it has a crown.')],
     'answer': P('انار', 'anār', 'a pomegranate')},
    {'lines': [P('بیرونش سبزه، توش قرمزه.', 'birunesh sabze, tush ghermeze.', 'Outside it’s green, inside it’s red.')],
     'answer': P('هندونه', 'hendune', 'a watermelon')},
    {'lines': [P('سیاهه، بلنده، فردا تموم می‌شه.', 'siyāhe, bolande, fardā tamum mishe.', 'It’s black, it’s long, and tomorrow it’s over.')],
     'answer': P('شبِ یلدا', 'shab-e yaldā', 'Yalda night')},
]

YALDA = {
    'date': '2026-12-21',
    'show': {'from': '2026-12-14', 'to': '2026-12-22'},  # when the Home page card appears
    'title': P('شبِ یلدا', 'shab-e yaldā', 'Yalda night'),
    'when': 'Monday night, December 21',
    'intro': 'The last night of autumn and the longest of the year. Iranians stay up late together with red fruit, nuts, and Hafez, and see the dark out. Yaldā is an old Syriac word for birth: from tomorrow, the sun comes back.',
    'prep': [
        'Before Monday: listen to the poem in part 1 three times, then read it aloud along with the voice.',
        'In your notebook: copy its first two lines in script, with the phonetics underneath.',
        'Shopping: anār (pomegranates), hendune (watermelon), and ājil (mixed nuts and dried fruit).',
        'Print the table page and the six fāl cards. Cut the cards out, fold them, and put them in a bowl.',
    ],
    'poemNote': 'Look at gham makhor: “don’t eat grief.” It’s khordan, to eat, with ma-, the old way to say don’t, where Mass would say na-. Makon is nakon in the same old clothes. Golestān is gol (flower) + -estān, the “place of” ending from Chapter 3. And the Joseph here is the one with the brothers and the well.',
    'steps': [
        'Niyyat kon: hold one wish in your head. Don’t say it aloud.',
        'Draw a card from the bowl, or press the button below.',
        'Read it aloud, slowly. The others listen.',
        'Ya’ni chi? Everyone argues about what it means for you.',
    ],
    'limit': 'Custom says not to ask Hafez more than three times in one night. He gets annoyed.',
    'fals': FALS,
    'table': TABLE,
    'asking': ASKING,
    'riddleIntro': 'Riddles are an old Yalda custom. The Persian word is chistān, from chist, “what is it?” Read each one slowly, act it out, and end with “chiye?” (what is it?). The girls can answer in either language. Then say “hālā to begu!” and let them make one up.',
    'riddleAsk': [P('چیه؟', 'chiye?', 'What is it?'), P('حالا تو بگو!', 'hālā to begu!', 'Now you say one!')],
    'riddles': RIDDLES,
    'talk': {
        'topic': 'The longest night', 'openers': [
            P('امشب چی بخوریم؟', 'emshab chi bokhorim?', 'What should we eat tonight?'),
            P('پارسال یلدا چی کار کردیم؟', 'pārsāl yaldā chi kār kardim?', 'What did we do last year for Yalda?'),
            P('اول کی نیت کنه؟', 'avval ki niyyat kone?', 'Who should make a wish first?'),
        ],
        'practice': [g('یلدا مبارک', 'yaldā mobārak', ''), g('یه فال بگیریم', 'ye fāl begirim', ''), g('نوبتِ توئه', 'nowbat-e to-e', ''), g('غم مخور', 'gham makhor', '')],
        'massNote': 'Tell Sam and the girls about one Yalda you remember, in simple Farsi: who was there, what you ate, who read the Hafez. The poems on the printed page are in English letters, so either of you can read them aloud.',
    },
}

if __name__ == '__main__':
    write_json('data/yalda.json', YALDA)
    save_manifest()
