"""The verb bank. Spoken Tehrani forms first, written forms after.

Row format: spoken script | spoken phonetics | written script | written phonetics
Phonetics markup: {prefix} stem [ending]. Spoken forms were written by Claude
and haven't been checked by a native speaker; correct them here if Mass says otherwise.
"""
from content import table, P, SUBJ, voice_scope, form, _rows

CH1_VERB_START_VOICE = 'f'

AMADAN = dict(
    present='''
میام | {mi}yā[m] | می‌آیم | {mi}āy[am]
میای | {mi}yā[y] | می‌آیی | {mi}āy[i]
میاد | {mi}yā[d] | می‌آید | {mi}āy[ad]
میایم | {mi}yā[ym] | می‌آییم | {mi}āy[im]
میاین | {mi}yā[yn] | می‌آیید | {mi}āy[id]
میان | {mi}yā[n] | می‌آیند | {mi}āy[and]''',
    past='''
اومدم | umad[am] | آمدم | āmad[am]
اومدی | umad[i] | آمدی | āmad[i]
اومد | umad | آمد | āmad
اومدیم | umad[im] | آمدیم | āmad[im]
اومدین | umad[in] | آمدید | āmad[id]
اومدن | umad[an] | آمدند | āmad[and]''',
    imp='''
بیا | {bi}yā | بیا | {bi}yā
بیاین | {bi}yā[yn] | بیایید | {bi}yāy[id]
نیا | {na}yā | نیا | {na}yā
نیاین | {na}yā[yn] | نیایید | {na}yāy[id]''',
)
AMADAN_NEG_PAST = '''
نیومدم | {na}yumad[am] | نیامدم | {na}yāmad[am]
نیومدی | {na}yumad[i] | نیامدی | {na}yāmad[i]
نیومد | {na}yumad | نیامد | {na}yāmad
نیومدیم | {na}yumad[im] | نیامدیم | {na}yāmad[im]
نیومدین | {na}yumad[in] | نیامدید | {na}yāmad[id]
نیومدن | {na}yumad[an] | نیامدند | {na}yāmad[and]'''

RAFTAN = dict(
    present='''
می‌رم | {mi}r[am] | می‌روم | {mi}rav[am]
می‌ری | {mi}r[i] | می‌روی | {mi}rav[i]
می‌ره | {mi}r[e] | می‌رود | {mi}rav[ad]
می‌ریم | {mi}r[im] | می‌رویم | {mi}rav[im]
می‌رین | {mi}r[in] | می‌روید | {mi}rav[id]
می‌رن | {mi}r[an] | می‌روند | {mi}rav[and]''',
    past='''
رفتم | raft[am] | رفتم | raft[am]
رفتی | raft[i] | رفتی | raft[i]
رفت | raft | رفت | raft
رفتیم | raft[im] | رفتیم | raft[im]
رفتین | raft[in] | رفتید | raft[id]
رفتن | raft[an] | رفتند | raft[and]''',
    imp='''
برو | {bo}ro | برو | {bo}ro
برین | {bo}r[in] | بروید | {be}rav[id]
نرو | {na}ro | نرو | {na}ro
نرین | {na}r[in] | نروید | {na}rav[id]''',
)

SHODAN = dict(
    present='''
می‌شم | {mi}sh[am] | می‌شوم | {mi}shav[am]
می‌شی | {mi}sh[i] | می‌شوی | {mi}shav[i]
می‌شه | {mi}sh[e] | می‌شود | {mi}shav[ad]
می‌شیم | {mi}sh[im] | می‌شویم | {mi}shav[im]
می‌شین | {mi}sh[in] | می‌شوید | {mi}shav[id]
می‌شن | {mi}sh[an] | می‌شوند | {mi}shav[and]''',
    past='''
شدم | shod[am] | شدم | shod[am]
شدی | shod[i] | شدی | shod[i]
شد | shod | شد | shod
شدیم | shod[im] | شدیم | shod[im]
شدین | shod[in] | شدید | shod[id]
شدن | shod[an] | شدند | shod[and]''',
    imp='''
بشو | {be}sho | بشو | {be}sho
بشین | {be}sh[in] | بشوید | {be}shav[id]
نشو | {na}sho | نشو | {na}sho
نشین | {na}sh[in] | نشوید | {na}shav[id]''',
)
SHODAN_BARE_IMP = '''
شو | sho | شو | sho
شین | sh[in] | شوید | shav[id]
نشو | {na}sho | نشو | {na}sho
نشین | {na}sh[in] | نشوید | {na}shav[id]'''

NESHASTAN = dict(
    present='''
می‌شینم | {mi}shin[am] | می‌نشینم | {mi}neshin[am]
می‌شینی | {mi}shin[i] | می‌نشینی | {mi}neshin[i]
می‌شینه | {mi}shin[e] | می‌نشیند | {mi}neshin[ad]
می‌شینیم | {mi}shin[im] | می‌نشینیم | {mi}neshin[im]
می‌شینین | {mi}shin[in] | می‌نشینید | {mi}neshin[id]
می‌شینن | {mi}shin[an] | می‌نشینند | {mi}neshin[and]''',
    past='''
نشستم | neshast[am] | نشستم | neshast[am]
نشستی | neshast[i] | نشستی | neshast[i]
نشست | neshast | نشست | neshast
نشستیم | neshast[im] | نشستیم | neshast[im]
نشستین | neshast[in] | نشستید | neshast[id]
نشستن | neshast[an] | نشستند | neshast[and]''',
    imp='''
بشین | {be}shin | بنشین | {be}neshin
بشینین | {be}shin[in] | بنشینید | {be}neshin[id]
نشین | {na}shin | ننشین | {na}neshin
نشینین | {na}shin[in] | ننشینید | {na}neshin[id]''',
)

KARDAN = dict(
    present='''
می‌کنم | {mi}kon[am] | می‌کنم | {mi}kon[am]
می‌کنی | {mi}kon[i] | می‌کنی | {mi}kon[i]
می‌کنه | {mi}kon[e] | می‌کند | {mi}kon[ad]
می‌کنیم | {mi}kon[im] | می‌کنیم | {mi}kon[im]
می‌کنین | {mi}kon[in] | می‌کنید | {mi}kon[id]
می‌کنن | {mi}kon[an] | می‌کنند | {mi}kon[and]''',
    past='''
کردم | kard[am] | کردم | kard[am]
کردی | kard[i] | کردی | kard[i]
کرد | kard | کرد | kard
کردیم | kard[im] | کردیم | kard[im]
کردین | kard[in] | کردید | kard[id]
کردن | kard[an] | کردند | kard[and]''',
    imp='''
بکن | {bo}kon | بکن | {bo}kon
بکنین | {bo}kon[in] | بکنید | {bo}kon[id]
نکن | {na}kon | نکن | {na}kon
نکنین | {na}kon[in] | نکنید | {na}kon[id]''',
)
KARDAN_BARE_IMP = '''
کن | kon | کن | kon
کنین | kon[in] | کنید | kon[id]
نکن | {na}kon | نکن | {na}kon
نکنین | {na}kon[in] | نکنید | {na}kon[id]'''

DIDAN = dict(
    present='''
می‌بینم | {mi}bin[am] | می‌بینم | {mi}bin[am]
می‌بینی | {mi}bin[i] | می‌بینی | {mi}bin[i]
می‌بینه | {mi}bin[e] | می‌بیند | {mi}bin[ad]
می‌بینیم | {mi}bin[im] | می‌بینیم | {mi}bin[im]
می‌بینین | {mi}bin[in] | می‌بینید | {mi}bin[id]
می‌بینن | {mi}bin[an] | می‌بینند | {mi}bin[and]''',
    past='''
دیدم | did[am] | دیدم | did[am]
دیدی | did[i] | دیدی | did[i]
دید | did | دید | did
دیدیم | did[im] | دیدیم | did[im]
دیدین | did[in] | دیدید | did[id]
دیدن | did[an] | دیدند | did[and]''',
    imp='''
ببین | {be}bin | ببین | {be}bin
ببینین | {be}bin[in] | ببینید | {be}bin[id]
نبین | {na}bin | نبین | {na}bin
نبینین | {na}bin[in] | نبینید | {na}bin[id]''',
)

KHORDAN = dict(
    present='''
می‌خورم | {mi}khor[am] | می‌خورم | {mi}khor[am]
می‌خوری | {mi}khor[i] | می‌خوری | {mi}khor[i]
می‌خوره | {mi}khor[e] | می‌خورد | {mi}khor[ad]
می‌خوریم | {mi}khor[im] | می‌خوریم | {mi}khor[im]
می‌خورین | {mi}khor[in] | می‌خورید | {mi}khor[id]
می‌خورن | {mi}khor[an] | می‌خورند | {mi}khor[and]''',
    past='''
خوردم | khord[am] | خوردم | khord[am]
خوردی | khord[i] | خوردی | khord[i]
خورد | khord | خورد | khord
خوردیم | khord[im] | خوردیم | khord[im]
خوردین | khord[in] | خوردید | khord[id]
خوردن | khord[an] | خوردند | khord[and]''',
    imp='''
بخور | {bo}khor | بخور | {bo}khor
بخورین | {bo}khor[in] | بخورید | {bo}khor[id]
نخور | {na}khor | نخور | {na}khor
نخورین | {na}khor[in] | نخورید | {na}khor[id]''',
)


# ── Chapter 3: the past in depth ──────────────────────────

def regular(past_fa, past_tr, pres_fa, pres_tr, imp_prefix='be', pres_w=None, pres_wtr=None):
    """A verb whose spoken and written forms differ only in the 3rd-person endings.
    past_fa/past_tr: past stem (خرید, kharid). pres_fa/pres_tr: present stem (خر, khar).
    pres_w/pres_wtr: written present stem when it differs from the spoken one."""
    pw, pwt = pres_w or pres_fa, pres_wtr or pres_tr
    ends = [('م', 'am', 'م', 'am'), ('ی', 'i', 'ی', 'i'), ('ه', 'e', 'د', 'ad'),
            ('یم', 'im', 'یم', 'im'), ('ین', 'in', 'ید', 'id'), ('ن', 'an', 'ند', 'and')]
    present = '\n'.join(f'می‌{pres_fa}{s} | {{mi}}{pres_tr}[{st}] | می‌{pw}{w} | {{mi}}{pwt}[{wt}]' for s, st, w, wt in ends)
    past = '\n'.join([
        f'{past_fa}م | {past_tr}[am] | {past_fa}م | {past_tr}[am]',
        f'{past_fa}ی | {past_tr}[i] | {past_fa}ی | {past_tr}[i]',
        f'{past_fa} | {past_tr} | {past_fa} | {past_tr}',
        f'{past_fa}یم | {past_tr}[im] | {past_fa}یم | {past_tr}[im]',
        f'{past_fa}ین | {past_tr}[in] | {past_fa}ید | {past_tr}[id]',
        f'{past_fa}ن | {past_tr}[an] | {past_fa}ند | {past_tr}[and]',
    ])
    b = {'be': 'ب', 'bo': 'ب'}[imp_prefix]
    imp = '\n'.join([
        f'{b}{pres_fa} | {{{imp_prefix}}}{pres_tr} | {b}{pw} | {{{imp_prefix}}}{pwt}',
        f'{b}{pres_fa}ین | {{{imp_prefix}}}{pres_tr}[in] | {b}{pw}ید | {{{imp_prefix}}}{pwt}[id]',
        f'ن{pres_fa} | {{na}}{pres_tr} | ن{pw} | {{na}}{pwt}',
        f'ن{pres_fa}ین | {{na}}{pres_tr}[in] | ن{pw}ید | {{na}}{pwt}[id]',
    ])
    return dict(present=present, past=past, imp=imp)


KHARIDAN = regular('خرید', 'kharid', 'خر', 'khar')
KHABIDAN = regular('خوابید', 'khābid', 'خواب', 'khāb')
POKHTAN = regular('پخت', 'pokht', 'پز', 'paz')
GEREFTAN = regular('گرفت', 'gereft', 'گیر', 'gir')
FAHMIDAN = regular('فهمید', 'fahmid', 'فهم', 'fahm')
SHENIDAN = regular('شنید', 'shenid', 'شنو', 'shnav', pres_w='شنو', pres_wtr='shenav')
SHENIDAN['imp'] = '''
بشنو | {be}shno | بشنو | {be}shenav
بشنوین | {be}shnav[in] | بشنوید | {be}shenav[id]
نشنو | {na}shno | نشنو | {na}shenav
نشنوین | {na}shnav[in] | نشنوید | {na}shenav[id]'''

BARGASHTAN = dict(
    present='''
برمی‌گردم | {bar}{mi}gard[am] | برمی‌گردم | {bar}{mi}gard[am]
برمی‌گردی | {bar}{mi}gard[i] | برمی‌گردی | {bar}{mi}gard[i]
برمی‌گرده | {bar}{mi}gard[e] | برمی‌گردد | {bar}{mi}gard[ad]
برمی‌گردیم | {bar}{mi}gard[im] | برمی‌گردیم | {bar}{mi}gard[im]
برمی‌گردین | {bar}{mi}gard[in] | برمی‌گردید | {bar}{mi}gard[id]
برمی‌گردن | {bar}{mi}gard[an] | برمی‌گردند | {bar}{mi}gard[and]''',
    past='''
برگشتم | {bar}gasht[am] | برگشتم | {bar}gasht[am]
برگشتی | {bar}gasht[i] | برگشتی | {bar}gasht[i]
برگشت | {bar}gasht | برگشت | {bar}gasht
برگشتیم | {bar}gasht[im] | برگشتیم | {bar}gasht[im]
برگشتین | {bar}gasht[in] | برگشتید | {bar}gasht[id]
برگشتن | {bar}gasht[an] | برگشتند | {bar}gasht[and]''',
    imp='''
برگرد | {bar}gard | برگرد | {bar}gard
برگردین | {bar}gard[in] | برگردید | {bar}gard[id]
برنگرد | {bar}{na}gard | برنگرد | {bar}{na}gard
برنگردین | {bar}{na}gard[in] | برنگردید | {bar}{na}gard[id]''',
)
BARGASHTAN_NEG_PRESENT = '''
برنمی‌گردم | {bar}{nemi}gard[am] | برنمی‌گردم | {bar}{nemi}gard[am]
برنمی‌گردی | {bar}{nemi}gard[i] | برنمی‌گردی | {bar}{nemi}gard[i]
برنمی‌گرده | {bar}{nemi}gard[e] | برنمی‌گردد | {bar}{nemi}gard[ad]
برنمی‌گردیم | {bar}{nemi}gard[im] | برنمی‌گردیم | {bar}{nemi}gard[im]
برنمی‌گردین | {bar}{nemi}gard[in] | برنمی‌گردید | {bar}{nemi}gard[id]
برنمی‌گردن | {bar}{nemi}gard[an] | برنمی‌گردند | {bar}{nemi}gard[and]'''
BARGASHTAN_NEG_PAST = '''
برنگشتم | {bar}{na}gasht[am] | برنگشتم | {bar}{na}gasht[am]
برنگشتی | {bar}{na}gasht[i] | برنگشتی | {bar}{na}gasht[i]
برنگشت | {bar}{na}gasht | برنگشت | {bar}{na}gasht
برنگشتیم | {bar}{na}gasht[im] | برنگشتیم | {bar}{na}gasht[im]
برنگشتین | {bar}{na}gasht[in] | برنگشتید | {bar}{na}gasht[id]
برنگشتن | {bar}{na}gasht[an] | برنگشتند | {bar}{na}gasht[and]'''

AVORDAN = dict(
    present='''
میارم | {mi}yār[am] | می‌آورم | {mi}āvar[am]
میاری | {mi}yār[i] | می‌آوری | {mi}āvar[i]
میاره | {mi}yār[e] | می‌آورد | {mi}āvar[ad]
میاریم | {mi}yār[im] | می‌آوریم | {mi}āvar[im]
میارین | {mi}yār[in] | می‌آورید | {mi}āvar[id]
میارن | {mi}yār[an] | می‌آورند | {mi}āvar[and]''',
    past='''
آوردم | āvord[am] | آوردم | āvard[am]
آوردی | āvord[i] | آوردی | āvard[i]
آورد | āvord | آورد | āvard
آوردیم | āvord[im] | آوردیم | āvard[im]
آوردین | āvord[in] | آوردید | āvard[id]
آوردن | āvord[an] | آوردند | āvard[and]''',
    imp='''
بیار | {bi}yār | بیاور | {bi}yāvar
بیارین | {bi}yār[in] | بیاورید | {bi}yāvar[id]
نیار | {na}yār | نیاور | {na}yāvar
نیارین | {na}yār[in] | نیاورید | {na}yāvar[id]''',
)
AVORDAN_NEG_PAST = '''
نیاوردم | {na}yāvord[am] | نیاوردم | {na}yāvard[am]
نیاوردی | {na}yāvord[i] | نیاوردی | {na}yāvard[i]
نیاورد | {na}yāvord | نیاورد | {na}yāvard
نیاوردیم | {na}yāvord[im] | نیاوردیم | {na}yāvard[im]
نیاوردین | {na}yāvord[in] | نیاوردید | {na}yāvard[id]
نیاوردن | {na}yāvord[an] | نیاوردند | {na}yāvard[and]'''


def budan(adj_fa, adj_tr, vowel_final=False):
    """'To be' with an adjective. The present hides inside the endings."""
    a, t = adj_fa, adj_tr
    if vowel_final:
        present = f'''
{a}‌ام | {t}-[am] | {a}‌ام | {t}-[am]
{a}‌ای | {t}-[i] | {a}‌ای | {t}-[i]
{a}‌س | {t[:-1]}a[s] | {a} است | {t} [ast]
{a}‌ایم | {t}-[im] | {a}‌ایم | {t}-[im]
{a}‌این | {t}-[in] | {a}‌اید | {t}-[id]
{a}‌ان | {t}-[an] | {a}‌اند | {t}-[and]'''
    else:
        present = f'''
{a}م | {t}[am] | {a}م | {t}[am]
{a}ی | {t}[i] | {a}ی | {t}[i]
{a}ه | {t}[e] | {a} است | {t} [ast]
{a}یم | {t}[im] | {a}یم | {t}[im]
{a}ین | {t}[in] | {a}ید | {t}[id]
{a}ن | {t}[an] | {a}ند | {t}[and]'''
    neg_present = f'''
{a} نیستم | {t} nist[am] | {a} نیستم | {t} nist[am]
{a} نیستی | {t} nist[i] | {a} نیستی | {t} nist[i]
{a} نیست | {t} nist | {a} نیست | {t} nist
{a} نیستیم | {t} nist[im] | {a} نیستیم | {t} nist[im]
{a} نیستین | {t} nist[in] | {a} نیستید | {t} nist[id]
{a} نیستن | {t} nist[an] | {a} نیستند | {t} nist[and]'''
    past = f'''
{a} بودم | {t} bud[am] | {a} بودم | {t} bud[am]
{a} بودی | {t} bud[i] | {a} بودی | {t} bud[i]
{a} بود | {t} bud | {a} بود | {t} bud
{a} بودیم | {t} bud[im] | {a} بودیم | {t} bud[im]
{a} بودین | {t} bud[in] | {a} بودید | {t} bud[id]
{a} بودن | {t} bud[an] | {a} بودند | {t} bud[and]'''
    neg_past = f'''
{a} نبودم | {t} {{na}}bud[am] | {a} نبودم | {t} {{na}}bud[am]
{a} نبودی | {t} {{na}}bud[i] | {a} نبودی | {t} {{na}}bud[i]
{a} نبود | {t} {{na}}bud | {a} نبود | {t} {{na}}bud
{a} نبودیم | {t} {{na}}bud[im] | {a} نبودیم | {t} {{na}}bud[im]
{a} نبودین | {t} {{na}}bud[in] | {a} نبودید | {t} {{na}}bud[id]
{a} نبودن | {t} {{na}}bud[an] | {a} نبودند | {t} {{na}}bud[and]'''
    imp = f'''
{a} باش | {t} bāsh | {a} باش | {t} bāsh
{a} باشین | {t} bāsh[in] | {a} باشید | {t} bāsh[id]
{a} نباش | {t} {{na}}bāsh | {a} نباش | {t} {{na}}bāsh
{a} نباشین | {t} {{na}}bāsh[in] | {a} نباشید | {t} {{na}}bāsh[id]'''
    return dict(present=present, past=past, imp=imp), neg_present, neg_past


# ── Chapter 2: the present in depth ────────────────────────
DASHTAN = dict(
    present='''
دارم | dār[am] | دارم | dār[am]
داری | dār[i] | داری | dār[i]
داره | dār[e] | دارد | dār[ad]
داریم | dār[im] | داریم | dār[im]
دارین | dār[in] | دارید | dār[id]
دارن | dār[an] | دارند | dār[and]''',
    past='''
داشتم | dāsht[am] | داشتم | dāsht[am]
داشتی | dāsht[i] | داشتی | dāsht[i]
داشت | dāsht | داشت | dāsht
داشتیم | dāsht[im] | داشتیم | dāsht[im]
داشتین | dāsht[in] | داشتید | dāsht[id]
داشتن | dāsht[an] | داشتند | dāsht[and]''',
)
DASHTAN_NEG = '''
ندارم | {na}dār[am] | ندارم | {na}dār[am]
نداری | {na}dār[i] | نداری | {na}dār[i]
نداره | {na}dār[e] | ندارد | {na}dār[ad]
نداریم | {na}dār[im] | نداریم | {na}dār[im]
ندارین | {na}dār[in] | ندارید | {na}dār[id]
ندارن | {na}dār[an] | ندارند | {na}dār[and]'''

KHASTAN = dict(
    present='''
می‌خوام | {mi}khā[m] | می‌خواهم | {mi}khāh[am]
می‌خوای | {mi}khā[y] | می‌خواهی | {mi}khāh[i]
می‌خواد | {mi}khā[d] | می‌خواهد | {mi}khāh[ad]
می‌خوایم | {mi}khā[ym] | می‌خواهیم | {mi}khāh[im]
می‌خواین | {mi}khā[yn] | می‌خواهید | {mi}khāh[id]
می‌خوان | {mi}khā[n] | می‌خواهند | {mi}khāh[and]''',
    past='''
خواستم | khāst[am] | خواستم | khāst[am]
خواستی | khāst[i] | خواستی | khāst[i]
خواست | khāst | خواست | khāst
خواستیم | khāst[im] | خواستیم | khāst[im]
خواستین | khāst[in] | خواستید | khāst[id]
خواستن | khāst[an] | خواستند | khāst[and]''',
)

DUNESTAN = dict(
    present='''
می‌دونم | {mi}dun[am] | می‌دانم | {mi}dān[am]
می‌دونی | {mi}dun[i] | می‌دانی | {mi}dān[i]
می‌دونه | {mi}dun[e] | می‌داند | {mi}dān[ad]
می‌دونیم | {mi}dun[im] | می‌دانیم | {mi}dān[im]
می‌دونین | {mi}dun[in] | می‌دانید | {mi}dān[id]
می‌دونن | {mi}dun[an] | می‌دانند | {mi}dān[and]''',
    past='''
دونستم | dunest[am] | دانستم | dānest[am]
دونستی | dunest[i] | دانستی | dānest[i]
دونست | dunest | دانست | dānest
دونستیم | dunest[im] | دانستیم | dānest[im]
دونستین | dunest[in] | دانستید | dānest[id]
دونستن | dunest[an] | دانستند | dānest[and]''',
)

TUNESTAN = dict(
    present='''
می‌تونم | {mi}tun[am] | می‌توانم | {mi}tavān[am]
می‌تونی | {mi}tun[i] | می‌توانی | {mi}tavān[i]
می‌تونه | {mi}tun[e] | می‌تواند | {mi}tavān[ad]
می‌تونیم | {mi}tun[im] | می‌توانیم | {mi}tavān[im]
می‌تونین | {mi}tun[in] | می‌توانید | {mi}tavān[id]
می‌تونن | {mi}tun[an] | می‌توانند | {mi}tavān[and]''',
    past='''
تونستم | tunest[am] | توانستم | tavānest[am]
تونستی | tunest[i] | توانستی | tavānest[i]
تونست | tunest | توانست | tavānest
تونستیم | tunest[im] | توانستیم | tavānest[im]
تونستین | tunest[in] | توانستید | tavānest[id]
تونستن | tunest[an] | توانستند | tavānest[and]''',
)

GOFTAN = dict(
    present='''
می‌گم | {mi}g[am] | می‌گویم | {mi}guy[am]
می‌گی | {mi}g[i] | می‌گویی | {mi}guy[i]
می‌گه | {mi}g[e] | می‌گوید | {mi}guy[ad]
می‌گیم | {mi}g[im] | می‌گوییم | {mi}guy[im]
می‌گین | {mi}g[in] | می‌گویید | {mi}guy[id]
می‌گن | {mi}g[an] | می‌گویند | {mi}guy[and]''',
    past='''
گفتم | goft[am] | گفتم | goft[am]
گفتی | goft[i] | گفتی | goft[i]
گفت | goft | گفت | goft
گفتیم | goft[im] | گفتیم | goft[im]
گفتین | goft[in] | گفتید | goft[id]
گفتن | goft[an] | گفتند | goft[and]''',
    imp='''
بگو | {be}gu | بگو | {be}gu
بگین | {be}g[in] | بگویید | {be}guy[id]
نگو | {na}gu | نگو | {na}gu
نگین | {na}g[in] | نگویید | {na}guy[id]''',
)

DADAN = dict(
    present='''
می‌دم | {mi}d[am] | می‌دهم | {mi}dah[am]
می‌دی | {mi}d[i] | می‌دهی | {mi}dah[i]
می‌ده | {mi}d[e] | می‌دهد | {mi}dah[ad]
می‌دیم | {mi}d[im] | می‌دهیم | {mi}dah[im]
می‌دین | {mi}d[in] | می‌دهید | {mi}dah[id]
می‌دن | {mi}d[an] | می‌دهند | {mi}dah[and]''',
    past='''
دادم | dād[am] | دادم | dād[am]
دادی | dād[i] | دادی | dād[i]
داد | dād | داد | dād
دادیم | dād[im] | دادیم | dād[im]
دادین | dād[in] | دادید | dād[id]
دادن | dād[an] | دادند | dād[and]''',
    imp='''
بده | {be}de | بده | {be}deh
بدین | {be}d[in] | بدهید | {be}dah[id]
نده | {na}de | نده | {na}deh
ندین | {na}d[in] | ندهید | {na}dah[id]''',
)


TUNESTAN_EN = {
    'present': [f'{s} can' for s in SUBJ],
    'neg_present': [f'{s} can’t' for s in SUBJ],
    'past': [f'{s} {"was" if i in (0, 2) else "were"} able to' for i, s in enumerate(SUBJ)],
    'neg_past': [f'{s} couldn’t' for s in SUBJ],
}


def chapter2_verbs():
    return {
        'dashtan': {
            'inf': P('داشتن', 'dāshtan', 'to have'),
            'stems': {'past': 'dāsht-', 'present': 'dār-'},
            'irregular': True,
            'story': 'Have. The one everyday verb that refuses mi- in the present: dāram, never midāram. It also runs the “right now” tense: dāram miram, literally “I have going,” means I’m on my way (Day 4). With dust (friend) in front it’s how Persian likes and loves: dust dāram, I like it; dustet dāram, I love you, literally “I have you as a friend.” The subjunctive, dāshte bāsham, is built from two words; that’s Chapter 5.',
            'noImp': 'No everyday command. To say “keep it,” Persian switches verbs: negah dār (hold).',
            'variants': [
                {'id': 'dashtan', 'label': P('داشتن', 'dāshtan', 'to have'), **table(DASHTAN, ('have', 'has', 'had'), neg_present_spec=DASHTAN_NEG)},
                {'id': 'dust_dashtan', 'label': P('دوست داشتن', 'dust dāshtan', 'to like, to love'), **table(DASHTAN, ('like', 'likes', 'liked'), prefix=('دوست', 'dust'), neg_present_spec=DASHTAN_NEG)},
            ],
        },
        'khastan': {
            'inf': P('خواستن', 'khāstan', 'to want'),
            'stems': {'past': 'khāst-', 'present': 'khā- (written khāh-)'},
            'irregular': True,
            'story': 'Want. Spelled with a silent vāv: خواستن is khāstan. A thousand years ago it was said khvāstan, and the spelling never let go; the same ghost vāv sits in khāb (sleep) and khāhar (sister). Speech squeezes the present hard: written mikhāham, Mass says mikhām. In Chapter 4 it learns to pull another verb behind it: mikhām beram, I want to go.',
            'noImp': 'Commands of khāstan exist but are rare. You won’t need them.',
            'variants': [
                {'id': 'khastan', 'label': P('خواستن', 'khāstan', 'to want'), **table(KHASTAN, ('want', 'wants', 'wanted'))},
            ],
        },
        'dunestan': {
            'inf': P('دونستن', 'dunestan', 'to know', w='دانستن', wtr='dānestan'),
            'stems': {'past': 'dunest- (written dānest-)', 'present': 'dun- (written dān-)'},
            'irregular': False,
            'story': 'Know (a fact). The ān→un rule again: written midānam, Mass says midunam. The family: dānesh (knowledge), dānā (wise), and dāneshgāh, the place of knowledge, a university (Day 4). Knowing a person is a different verb, shenākhtan. Nemidunam (I don’t know) may be the most useful word in this chapter.',
            'noImp': 'Bedun ke… (know that…) exists in speeches and love songs, but you won’t need a command for “know.”',
            'variants': [
                {'id': 'dunestan', 'label': P('دونستن', 'dunestan', 'to know'), **table(DUNESTAN, ('know', 'knows', 'knew'))},
            ],
        },
        'tunestan': {
            'inf': P('تونستن', 'tunestan', 'to be able, can', w='توانستن', wtr='tavānestan'),
            'stems': {'past': 'tunest- (written tavānest-)', 'present': 'tun- (written tavān-)'},
            'irregular': False,
            'story': 'Can. Written mitavānam shrinks to mitunam. The root tavān means power: tavānā is powerful. The past tunestam means “I managed to,” not “I could if I wanted.” On its own, nemitunam is a full sentence: I can’t.',
            'noImp': 'No command form. You can’t order someone to be able.',
            'variants': [
                {'id': 'tunestan', 'label': P('تونستن', 'tunestan', 'can'), **table(TUNESTAN, ('can', 'can', 'could'), en_forms=TUNESTAN_EN)},
            ],
        },
        'goftan': {
            'inf': P('گفتن', 'goftan', 'to say, to tell'),
            'stems': {'past': 'goft-', 'present': 'g- (written gu-)'},
            'irregular': True,
            'story': 'Say, tell. Past goft-, present gu-, which Tehrani speech crushes to g-: written miguyam, Mass says migam. You already know mige from “Bābā mige.” Begu! (tell me!) is the gossip’s second favorite word, after didi?!',
            'variants': [
                {'id': 'goftan', 'label': P('گفتن', 'goftan', 'to say'), **table(GOFTAN, ('say', 'says', 'said'))},
            ],
        },
        'dadan': {
            'inf': P('دادن', 'dādan', 'to give'),
            'stems': {'past': 'dād-', 'present': 'd- (written dah-)'},
            'irregular': True,
            'story': 'Give. Past dād-, present dah-, which speech softens to d-: written midaham, Mass says midam. Like kardan, it builds verbs from nouns: gush (ear) + dādan = listen, “give ear.” A look-alike word, dād, means a shout: dād nazan! is “don’t yell!”',
            'variants': [
                {'id': 'dadan', 'label': P('دادن', 'dādan', 'to give'), **table(DADAN, ('give', 'gives', 'gave'))},
                {'id': 'gush_dadan', 'label': P('گوش دادن', 'gush dādan', 'to listen'), **table(DADAN, ('listen', 'listens', 'listened'), prefix=('گوش', 'gush'))},
            ],
        },
    }


def build_verbs():
    # The bank gets its own voice scope so its audio is the same whichever chapter builder runs it.
    # Chapter 1's verbs start on the voice where they fell when build_ch1 first made their audio,
    # and still move build_ch1's alternation on, so Chapter 1's audio names never change.
    with voice_scope(start=CH1_VERB_START_VOICE, advance_outer=True):
        verbs = chapter1_verbs()
    with voice_scope():
        verbs.update(chapter2_verbs())
    with voice_scope():
        verbs.update(chapter3_verbs())
    with voice_scope():
        verbs.update(chapter4_verbs())
    # Chapter 4 adds the subjunctive to every table, in its own scope after everything else,
    # so no form that already exists gets a new voice or a new audio name.
    with voice_scope():
        add_subjunctives({k: v for k, v in verbs.items() if k not in LATE_SUBJ})
    # Chapter 5: new verbs, new gereftan compounds, and the subjunctive of dāshtan
    with voice_scope():
        add_chapter5(verbs)
    return verbs


def chapter1_verbs():
    bud_khub, np_khub, npast_khub = budan('خوب', 'khub')
    bud_khosh, np_khosh, npast_khosh = budan('خوشحال', 'khoshhāl')
    bud_khaste, np_khaste, npast_khaste = budan('خسته', 'khaste', vowel_final=True)

    verbs = {
        'amadan': {
            'inf': P('اومدن', 'umadan', 'to come', w='آمدن', wtr='āmadan'),
            'stems': {'past': 'umad- (written āmad-)', 'present': 'ā- / yā-'},
            'irregular': True,
            'story': 'Come. The two stems barely resemble each other: past umad-, present ā-, which sounds like yā- after mi- or bi-. Persian shouts “umadam!” (literally “I came!”) to mean “Coming!”, as if it has already arrived. “Khosh umadi” (welcome) is literally “you came well.”',
            'variants': [
                {'id': 'amadan', 'label': P('اومدن', 'umadan', 'to come'), **table(AMADAN, ('come', 'comes', 'came'), neg_past_spec=AMADAN_NEG_PAST)},
            ],
        },
        'raftan': {
            'inf': P('رفتن', 'raftan', 'to go'),
            'stems': {'past': 'raft-', 'present': 'rav- (spoken: just r-)'},
            'irregular': True,
            'story': 'Go. In the present, the stem rav- shrinks to a single r: miram, I go. In the command, be- becomes bo- because the o in ro pulls the vowel toward itself: boro. Persian likes its vowels to rhyme. The stem makes nouns too: piyāde-ro, the “foot-goer,” is a sidewalk.',
            'variants': [
                {'id': 'raftan', 'label': P('رفتن', 'raftan', 'to go'), **table(RAFTAN, ('go', 'goes', 'went'))},
            ],
        },
        'shodan': {
            'inf': P('شدن', 'shodan', 'to become'),
            'stems': {'past': 'shod-', 'present': 'shav- (spoken: just sh-)'},
            'irregular': True,
            'story': 'Become. The busiest verb in the house: it turns an adjective into an event. Boland (tall) + shodan gives “get up,” literally “become tall.” Bidār (awake) + shodan gives “wake up.” Only shodan changes; the adjective stays put. One collision to watch: nashin can mean “don’t become” (to a group) and also “don’t sit.” Context decides.',
            'variants': [
                {'id': 'boland_shodan', 'label': P('بلند شدن', 'boland shodan', 'to get up'), **table(SHODAN, ('get up', 'gets up', 'got up'), prefix=('بلند', 'boland'), imp_spec=SHODAN_BARE_IMP)},
                {'id': 'bidar_shodan', 'label': P('بیدار شدن', 'bidār shodan', 'to wake up'), **table(SHODAN, ('wake up', 'wakes up', 'woke up'), prefix=('بیدار', 'bidār'), imp_spec=SHODAN_BARE_IMP)},
                {'id': 'shodan', 'label': P('شدن', 'shodan', 'to become'), **table(SHODAN, ('become', 'becomes', 'became'))},
            ],
        },
        'neshastan': {
            'inf': P('نشستن', 'neshastan', 'to sit'),
            'stems': {'past': 'neshast-', 'present': 'neshin- (spoken: shin-)'},
            'irregular': True,
            'story': 'Sit. Spoken Tehrani swallows the first syllable of the present stem: mineshinam becomes mishinam. The stem also makes people: shahr-neshin (city-sitter) is a city dweller, and ruz-neshin, the “day-sitter,” is a person stuck at home.',
            'variants': [
                {'id': 'neshastan', 'label': P('نشستن', 'neshastan', 'to sit'), **table(NESHASTAN, ('sit', 'sits', 'sat'))},
            ],
        },
        'budan': {
            'inf': P('بودن', 'budan', 'to be'),
            'stems': {'past': 'bud-', 'present': 'hidden in the endings (-am, -i, -e…), or bāsh- for commands'},
            'irregular': True,
            'story': 'Be. A cousin of English “be,” from the same ancient root. In the present it hides: the endings do the work, so khubam means “I’m fine.” It shows itself in the past (budam, I was) and borrows its own word for “not” (nistam, I’m not). To someone who has been working, Persians say “khaste nabāshi”: may you not be tired.',
            'variants': [
                {'id': 'budan_khub', 'label': P('خوب بودن', 'khub budan', 'to be fine / good'), **table(bud_khub, ('be fine', 'is fine', 'was fine'), neg_present_spec=np_khub, neg_past_spec=npast_khub, be='fine')},
                {'id': 'budan_khoshhal', 'label': P('خوشحال بودن', 'khoshhāl budan', 'to be happy'), **table(bud_khosh, ('be happy', 'is happy', 'was happy'), neg_present_spec=np_khosh, neg_past_spec=npast_khosh, be='happy')},
                {'id': 'budan_khaste', 'label': P('خسته بودن', 'khaste budan', 'to be tired'), **table(bud_khaste, ('be tired', 'is tired', 'was tired'), neg_present_spec=np_khaste, neg_past_spec=npast_khaste, be='tired')},
            ],
        },
        'kardan': {
            'inf': P('کردن', 'kardan', 'to do, to make'),
            'stems': {'past': 'kard-', 'present': 'kon-'},
            'irregular': True,
            'story': 'Do, make. Same ancient root as the Sanskrit karma. Persian builds verbs from it like Lego: sabr (patience) + kardan is “wait,” ajale (haste) + kardan is “hurry,” negāh (a look) + kardan is “look.” In these compounds the command usually drops bo-: sabr kon, not sabr bokon.',
            'variants': [
                {'id': 'sabr_kardan', 'label': P('صبر کردن', 'sabr kardan', 'to wait'), **table(KARDAN, ('wait', 'waits', 'waited'), prefix=('صبر', 'sabr'), imp_spec=KARDAN_BARE_IMP)},
                {'id': 'ajale_kardan', 'label': P('عجله کردن', 'ajale kardan', 'to hurry'), **table(KARDAN, ('hurry', 'hurries', 'hurried'), prefix=('عجله', 'ajale'), imp_spec=KARDAN_BARE_IMP)},
                {'id': 'negah_kardan', 'label': P('نگاه کردن', 'negāh kardan', 'to look'), **table(KARDAN, ('look', 'looks', 'looked'), prefix=('نگاه', 'negāh'), imp_spec=KARDAN_BARE_IMP)},
                {'id': 'kardan', 'label': P('کردن', 'kardan', 'to do'), **table(KARDAN, ('do', 'does', 'did'))},
            ],
        },
        'didan': {
            'inf': P('دیدن', 'didan', 'to see'),
            'stems': {'past': 'did-', 'present': 'bin-'},
            'irregular': True,
            'story': 'See. Past did-, present bin-, and that bin is everywhere: durbin (far-seer) is a camera, khoshbin (good-seer) an optimist, badbin (bad-seer) a pessimist. And “didi?!” (did you see?!) is the gossip’s favorite word.',
            'variants': [
                {'id': 'didan', 'label': P('دیدن', 'didan', 'to see'), **table(DIDAN, ('see', 'sees', 'saw'))},
            ],
        },
        'khordan': {
            'inf': P('خوردن', 'khordan', 'to eat'),
            'stems': {'past': 'khord-', 'present': 'khor-'},
            'irregular': False,
            'story': 'Eat. Persians also eat water and tea: āb khordan, chāy khordan. Here the command keeps its bo-, because breakfast and tea are things being eaten, not part of the verb: sobhune bokhor!',
            'variants': [
                {'id': 'khordan', 'label': P('خوردن', 'khordan', 'to eat'), **table(KHORDAN, ('eat', 'eats', 'ate'))},
                {'id': 'sobhune_khordan', 'label': P('صبحونه خوردن', 'sobhune khordan', 'to eat breakfast'), **table(KHORDAN, ('eat breakfast', 'eats breakfast', 'ate breakfast'), prefix=('صبحونه', 'sobhune'))},
                {'id': 'chay_khordan', 'label': P('چای خوردن', 'chāy khordan', 'to drink tea'), **table(KHORDAN, ('drink tea', 'drinks tea', 'drank tea'), prefix=('چای', 'chāy'))},
            ],
        },
    }
    return verbs


def chapter3_verbs():
    return {
        'kharidan': {
            'inf': P('خریدن', 'kharidan', 'to buy'),
            'stems': {'past': 'kharid-', 'present': 'khar-'},
            'irregular': False,
            'story': 'Buy. A regular verb: cut -an off the infinitive and you have the past stem, kharid. Cut -id and you have the present stem, khar. The past stem is also a noun: kharid is shopping (kharid raftan, to go shopping), and kharidār is a buyer.',
            'variants': [
                {'id': 'kharidan', 'label': P('خریدن', 'kharidan', 'to buy'), **table(KHARIDAN, ('buy', 'buys', 'bought'))},
            ],
        },
        'bargashtan': {
            'inf': P('برگشتن', 'bargashtan', 'to come back, to return'),
            'stems': {'past': 'bargasht-', 'present': 'bargard-'},
            'irregular': True,
            'story': 'Come back. Bar (back, up) + gashtan (to turn): to turn back. The bar stays in front of everything: the mi- and the negative go after it, inside the verb (barmigardam, barnagashtam). Gasht means a stroll or a patrol, and gardesh is an outing. The command drops be-: bargard! (come back!)',
            'variants': [
                {'id': 'bargashtan', 'label': P('برگشتن', 'bargashtan', 'to come back'), **table(BARGASHTAN, ('come back', 'comes back', 'came back'), neg_present_spec=BARGASHTAN_NEG_PRESENT, neg_past_spec=BARGASHTAN_NEG_PAST)},
            ],
        },
        'pokhtan': {
            'inf': P('پختن', 'pokhtan', 'to cook'),
            'stems': {'past': 'pokht-', 'present': 'paz-'},
            'irregular': True,
            'story': 'Cook. Past pokht-, present paz-. The present stem gives you the kitchen: āsh (soup) + paz (cook) is āshpaz, a cook, “a soup-cooker,” and āshpazkhune is “the soup-cooker’s house,” the kitchen. Pokhte (cooked) also means mature, a person who has been through the fire.',
            'variants': [
                {'id': 'pokhtan', 'label': P('پختن', 'pokhtan', 'to cook'), **table(POKHTAN, ('cook', 'cooks', 'cooked'))},
            ],
        },
        'avordan': {
            'inf': P('آوردن', 'āvordan', 'to bring', w='آوردن', wtr='āvardan'),
            'stems': {'past': 'āvord- (written āvard-)', 'present': 'yār- after mi- and bi- (written āvar-)'},
            'irregular': True,
            'story': 'Bring. Ā (toward) + the old root bar (carry): to carry here. Bordan, its twin, is to carry away. Spoken Tehrani squeezes the present hard: written miāvaram becomes miyāram, and the command bi-āvar becomes biyār! (bring it!), which you’ll hear all day in the kitchen. The script stays the same in the past; only the vowel changes: written āvardam, spoken āvordam.',
            'variants': [
                {'id': 'avordan', 'label': P('آوردن', 'āvordan', 'to bring'), **table(AVORDAN, ('bring', 'brings', 'brought'), neg_past_spec=AVORDAN_NEG_PAST)},
            ],
        },
        'khabidan': {
            'inf': P('خوابیدن', 'khābidan', 'to sleep'),
            'stems': {'past': 'khābid-', 'present': 'khāb-'},
            'irregular': False,
            'story': 'Sleep. Regular, with the silent و of khāstan: write khwāb, say khāb. Khāb is both sleep and a dream, so khāb didam (I saw a sleep) means “I had a dream.” The bedroom is otāgh-e khāb, the sleep room, and a sleepyhead is khābālu, “full of sleep.”',
            'variants': [
                {'id': 'khabidan', 'label': P('خوابیدن', 'khābidan', 'to sleep'), **table(KHABIDAN, ('sleep', 'sleeps', 'slept'))},
            ],
        },
        'gereftan': {
            'inf': P('گرفتن', 'gereftan', 'to get, to take'),
            'stems': {'past': 'gereft-', 'present': 'gir-'},
            'irregular': True,
            'story': 'Get, take, catch. The third great Lego verb, after kardan and dādan. Dush gereftan (to take a shower) is everyday; in Chapter 9 you’ll meet a dozen more. Sickness grabs you in Persian: sarmā khordam (I ate cold) is “I caught a cold,” but delam gereft (my heart got caught) is “I got sad.”',
            'variants': [
                {'id': 'gereftan', 'label': P('گرفتن', 'gereftan', 'to get'), **table(GEREFTAN, ('get', 'gets', 'got'))},
                {'id': 'dush_gereftan', 'label': P('دوش گرفتن', 'dush gereftan', 'to take a shower'), **table(GEREFTAN, ('shower', 'showers', 'showered'), prefix=('دوش', 'dush'))},
            ],
        },
        'shenidan': {
            'inf': P('شنیدن', 'shenidan', 'to hear'),
            'stems': {'past': 'shenid-', 'present': 'shenav- (spoken: shnav-)'},
            'irregular': True,
            'story': 'Hear. Shenidi? (did you hear?) opens half of all gossip. Speech swallows the first vowel of the present stem: written mishenavam, spoken mishnavam. To ask someone to listen, Persians usually say gush kon or gush bede rather than the command of this verb.',
            'variants': [
                {'id': 'shenidan', 'label': P('شنیدن', 'shenidan', 'to hear'), **table(SHENIDAN, ('hear', 'hears', 'heard'))},
            ],
        },
        'fahmidan': {
            'inf': P('فهمیدن', 'fahmidan', 'to understand, to find out'),
            'stems': {'past': 'fahmid-', 'present': 'fahm-'},
            'irregular': False,
            'story': 'Understand, and also find out. Fahmidi? is both “did you get it?” and “did you hear the news?” Nafahmidam (I didn’t understand) is your best friend in conversation with Mass. Careful with the bare negative command: nafahm also means “an idiot,” literally “one who doesn’t understand.”',
            'variants': [
                {'id': 'fahmidan', 'label': P('فهمیدن', 'fahmidan', 'to understand'), **table(FAHMIDAN, ('understand', 'understands', 'understood'))},
            ],
        },
    }


# ── Chapter 4: drive, stay, put/let, wear ─────────────────

RUNDAN = dict(
    present='''
می‌رونم | {mi}run[am] | می‌رانم | {mi}rān[am]
می‌رونی | {mi}run[i] | می‌رانی | {mi}rān[i]
می‌رونه | {mi}run[e] | می‌راند | {mi}rān[ad]
می‌رونیم | {mi}run[im] | می‌رانیم | {mi}rān[im]
می‌رونین | {mi}run[in] | می‌رانید | {mi}rān[id]
می‌رونن | {mi}run[an] | می‌رانند | {mi}rān[and]''',
    past='''
روندم | rund[am] | راندم | rānd[am]
روندی | rund[i] | راندی | rānd[i]
روند | rund | راند | rānd
روندیم | rund[im] | راندیم | rānd[im]
روندین | rund[in] | راندید | rānd[id]
روندن | rund[an] | راندند | rānd[and]''',
    imp='''
برون | {be}run | بران | {be}rān
برونین | {be}run[in] | برانید | {be}rān[id]
نرون | {na}run | نران | {na}rān
نرونین | {na}run[in] | نرانید | {na}rān[id]''',
)

MUNDAN = dict(
    present='''
می‌مونم | {mi}mun[am] | می‌مانم | {mi}mān[am]
می‌مونی | {mi}mun[i] | می‌مانی | {mi}mān[i]
می‌مونه | {mi}mun[e] | می‌ماند | {mi}mān[ad]
می‌مونیم | {mi}mun[im] | می‌مانیم | {mi}mān[im]
می‌مونین | {mi}mun[in] | می‌مانید | {mi}mān[id]
می‌مونن | {mi}mun[an] | می‌مانند | {mi}mān[and]''',
    past='''
موندم | mund[am] | ماندم | mānd[am]
موندی | mund[i] | ماندی | mānd[i]
موند | mund | ماند | mānd
موندیم | mund[im] | ماندیم | mānd[im]
موندین | mund[in] | ماندید | mānd[id]
موندن | mund[an] | ماندند | mānd[and]''',
    imp='''
بمون | {be}mun | بمان | {be}mān
بمونین | {be}mun[in] | بمانید | {be}mān[id]
نمون | {na}mun | نمان | {na}mān
نمونین | {na}mun[in] | نمانید | {na}mān[id]''',
)

GOZASHTAN = dict(
    present='''
می‌ذارم | {mi}zār[am] | می‌گذارم | {mi}gozār[am]
می‌ذاری | {mi}zār[i] | می‌گذاری | {mi}gozār[i]
می‌ذاره | {mi}zār[e] | می‌گذارد | {mi}gozār[ad]
می‌ذاریم | {mi}zār[im] | می‌گذاریم | {mi}gozār[im]
می‌ذارین | {mi}zār[in] | می‌گذارید | {mi}gozār[id]
می‌ذارن | {mi}zār[an] | می‌گذارند | {mi}gozār[and]''',
    past='''
گذاشتم | gozāsht[am] | گذاشتم | gozāsht[am]
گذاشتی | gozāsht[i] | گذاشتی | gozāsht[i]
گذاشت | gozāsht | گذاشت | gozāsht
گذاشتیم | gozāsht[im] | گذاشتیم | gozāsht[im]
گذاشتین | gozāsht[in] | گذاشتید | gozāsht[id]
گذاشتن | gozāsht[an] | گذاشتند | gozāsht[and]''',
    imp='''
بذار | {be}zār | بگذار | {be}gozār
بذارین | {be}zār[in] | بگذارید | {be}gozār[id]
نذار | {na}zār | نگذار | {na}gozār
نذارین | {na}zār[in] | نگذارید | {na}gozār[id]''',
)

PUSHIDAN = regular('پوشید', 'pushid', 'پوش', 'push')


def chapter4_verbs():
    return {
        'rundan': {
            'inf': P('روندن', 'rundan', 'to drive', w='راندن', wtr='rāndan'),
            'stems': {'past': 'rund- (written rānd-)', 'present': 'run- (written rān-)'},
            'irregular': False,
            'story': 'Drive. The ān → un rule one more time: written rāndan, spoken rundan. The old meaning is to drive something before you, a herd or a horse; now it’s the car. Ki mirune? is “who’s driving?”, and a driver is a rānande, “one who drives.”',
            'variants': [
                {'id': 'rundan', 'label': P('روندن', 'rundan', 'to drive'), **table(RUNDAN, ('drive', 'drives', 'drove'))},
            ],
        },
        'mundan': {
            'inf': P('موندن', 'mundan', 'to stay', w='ماندن', wtr='māndan'),
            'stems': {'past': 'mund- (written mānd-)', 'present': 'mun- (written mān-)'},
            'irregular': False,
            'story': 'Stay, remain. Written māndan, spoken mundan. Bemun! (stay!) is what you say to a guest who stands up to leave, two or three times, as tarof requires. Khaste mundam (I stayed tired) is “I’m worn out,” and jā mundam (I stayed in place) is “I got left behind.”',
            'variants': [
                {'id': 'mundan', 'label': P('موندن', 'mundan', 'to stay'), **table(MUNDAN, ('stay', 'stays', 'stayed'))},
            ],
        },
        'gozashtan': {
            'inf': P('گذاشتن', 'gozāshtan', 'to put; to let'),
            'stems': {'past': 'gozāsht-', 'present': 'zār- (written gozār-)'},
            'irregular': True,
            'story': 'Put, and let. Spoken Tehrani drops the go- of the present stem: written bogozār becomes bezār. That one word does two jobs: bezār ru miz! (put it on the table!) and bezār bebinam (let me see). Don’t mix it up with gozashtan, to pass, from khosh gozasht: that one is spelled with ذ and ش, this one with ذ, ا, and ش. Persian keeps them apart by one letter.',
            'variants': [
                {'id': 'gozashtan', 'label': P('گذاشتن', 'gozāshtan', 'to put, to let'), **table(GOZASHTAN, ('put', 'puts', 'put'))},
            ],
        },
        'pushidan': {
            'inf': P('پوشیدن', 'pushidan', 'to wear, to put on'),
            'stems': {'past': 'pushid-', 'present': 'push-'},
            'irregular': False,
            'story': 'Wear, put on. Regular. Push also means cover: pushe is a folder, “a covering,” and pushāk is clothing. Chi bepusham? (what should I wear?) is this week’s most useful question.',
            'variants': [
                {'id': 'pushidan', 'label': P('پوشیدن', 'pushidan', 'to wear'), **table(PUSHIDAN, ('wear', 'wears', 'wore'))},
            ],
        },
    }


# ── Chapter 5: know (a person), laugh, take a picture ─────
SHENAKHTAN = regular('شناخت', 'shenākht', 'شناس', 'shnās', pres_wtr='shenās')
del SHENAKHTAN['imp']
KHANDIDAN = regular('خندید', 'khandid', 'خند', 'khand')


def chapter5_verbs():
    return {
        'shenakhtan': {
            'inf': P('شناختن', 'shenākhtan', 'to know (a person), to recognize'),
            'stems': {'past': 'shenākht-', 'present': 'shnās- (written shenās-)'},
            'irregular': True,
            'story': 'Know a person, or a place, or a song when you hear it. English uses one verb where Persian, like French and German, uses two: midunam is knowing a fact, mishnāsam is knowing someone. In the past it usually means “recognized”: nashenākhtamesh, I didn’t recognize him. The present stem makes experts: zamin-shenās, an earth-knower, is a geologist, and ravān-shenās, a soul-knower, is a psychologist.',
            'noImp': 'No everyday command. You can’t order someone to know a person.',
            'variants': [
                {'id': 'shenakhtan', 'label': P('شناختن', 'shenākhtan', 'to know (a person)'), **table(SHENAKHTAN, ('know (a person)', 'knows (a person)', 'knew (a person)'))},
            ],
        },
        'khandidan': {
            'inf': P('خندیدن', 'khandidan', 'to laugh'),
            'stems': {'past': 'khandid-', 'present': 'khand-'},
            'irregular': False,
            'story': 'Laugh. Regular from end to end. The noun is khande, a laugh, and labkhand (lab, lip + khand) is a smile: a laugh that stops at the lips. Bekhand! is what you say when you’re holding the camera, and nakhand! is what you whisper when you’re gossiping.',
            'variants': [
                {'id': 'khandidan', 'label': P('خندیدن', 'khandidan', 'to laugh'), **table(KHANDIDAN, ('laugh', 'laughs', 'laughed'))},
            ],
        },
    }


def add_chapter5(verbs):
    new = chapter5_verbs()
    # Two more compounds for a verb from Chapter 3. `from` keeps them out of earlier drills.
    more = [
        {'id': 'aks_gereftan', 'from': 5, 'label': P('عکس گرفتن', 'aks gereftan', 'to take a picture'), **table(GEREFTAN, ('take a picture', 'takes a picture', 'took a picture'), prefix=('عکس', 'aks'))},
        {'id': 'fal_gereftan', 'from': 5, 'label': P('فال گرفتن', 'fāl gereftan', 'to draw a fāl'), **table(GEREFTAN, ('draw a fāl', 'draws a fāl', 'drew a fāl'), prefix=('فال', 'fāl'))},
    ]
    add_subjunctives({'dashtan': verbs['dashtan'], **new, 'gereftan': {'variants': more}})
    verbs['dashtan']['subjFrom'] = 5  # the app doesn't drill it before Chapter 5
    verbs['gereftan']['variants'] += more
    verbs.update(new)


# ── Chapter 4: the subjunctive, for every verb ────────────
# Present subjunctive = be- (bo-, bi-) + present stem + the present endings, no mi-.
# Most verbs get it by swapping mi- for be-; a few need their own rows.

AMADAN_SUBJ = '''
بیام | {bi}yā[m] | بیایم | {bi}yāy[am]
بیای | {bi}yā[y] | بیایی | {bi}yāy[i]
بیاد | {bi}yā[d] | بیاید | {bi}yāy[ad]
بیایم | {bi}yā[ym] | بیاییم | {bi}yāy[im]
بیاین | {bi}yā[yn] | بیایید | {bi}yāy[id]
بیان | {bi}yā[n] | بیایند | {bi}yāy[and]'''
AMADAN_NEG_SUBJ = '''
نیام | {na}yā[m] | نیایم | {na}yāy[am]
نیای | {na}yā[y] | نیایی | {na}yāy[i]
نیاد | {na}yā[d] | نیاید | {na}yāy[ad]
نیایم | {na}yā[ym] | نیاییم | {na}yāy[im]
نیاین | {na}yā[yn] | نیایید | {na}yāy[id]
نیان | {na}yā[n] | نیایند | {na}yāy[and]'''
AVORDAN_SUBJ = '''
بیارم | {bi}yār[am] | بیاورم | {bi}yāvar[am]
بیاری | {bi}yār[i] | بیاوری | {bi}yāvar[i]
بیاره | {bi}yār[e] | بیاورد | {bi}yāvar[ad]
بیاریم | {bi}yār[im] | بیاوریم | {bi}yāvar[im]
بیارین | {bi}yār[in] | بیاورید | {bi}yāvar[id]
بیارن | {bi}yār[an] | بیاورند | {bi}yāvar[and]'''
AVORDAN_NEG_SUBJ = '''
نیارم | {na}yār[am] | نیاورم | {na}yāvar[am]
نیاری | {na}yār[i] | نیاوری | {na}yāvar[i]
نیاره | {na}yār[e] | نیاورد | {na}yāvar[ad]
نیاریم | {na}yār[im] | نیاوریم | {na}yāvar[im]
نیارین | {na}yār[in] | نیاورید | {na}yāvar[id]
نیارن | {na}yār[an] | نیاورند | {na}yāvar[and]'''
BARGASHTAN_SUBJ = '''
برگردم | {bar}gard[am] | برگردم | {bar}gard[am]
برگردی | {bar}gard[i] | برگردی | {bar}gard[i]
برگرده | {bar}gard[e] | برگردد | {bar}gard[ad]
برگردیم | {bar}gard[im] | برگردیم | {bar}gard[im]
برگردین | {bar}gard[in] | برگردید | {bar}gard[id]
برگردن | {bar}gard[an] | برگردند | {bar}gard[and]'''
BARGASHTAN_NEG_SUBJ = '''
برنگردم | {bar}{na}gard[am] | برنگردم | {bar}{na}gard[am]
برنگردی | {bar}{na}gard[i] | برنگردی | {bar}{na}gard[i]
برنگرده | {bar}{na}gard[e] | برنگردد | {bar}{na}gard[ad]
برنگردیم | {bar}{na}gard[im] | برنگردیم | {bar}{na}gard[im]
برنگردین | {bar}{na}gard[in] | برنگردید | {bar}{na}gard[id]
برنگردن | {bar}{na}gard[an] | برنگردند | {bar}{na}gard[and]'''
BUDAN_SUBJ = '''
باشم | bāsh[am] | باشم | bāsh[am]
باشی | bāsh[i] | باشی | bāsh[i]
باشه | bāsh[e] | باشد | bāsh[ad]
باشیم | bāsh[im] | باشیم | bāsh[im]
باشین | bāsh[in] | باشید | bāsh[id]
باشن | bāsh[an] | باشند | bāsh[and]'''
BUDAN_NEG_SUBJ = '''
نباشم | {na}bāsh[am] | نباشم | {na}bāsh[am]
نباشی | {na}bāsh[i] | نباشی | {na}bāsh[i]
نباشه | {na}bāsh[e] | نباشد | {na}bāsh[ad]
نباشیم | {na}bāsh[im] | نباشیم | {na}bāsh[im]
نباشین | {na}bāsh[in] | نباشید | {na}bāsh[id]
نباشن | {na}bāsh[an] | نباشند | {na}bāsh[and]'''

DASHTAN_SUBJ = '''
داشته باشم | dāshte bāsh[am] | داشته باشم | dāshte bāsh[am]
داشته باشی | dāshte bāsh[i] | داشته باشی | dāshte bāsh[i]
داشته باشه | dāshte bāsh[e] | داشته باشد | dāshte bāsh[ad]
داشته باشیم | dāshte bāsh[im] | داشته باشیم | dāshte bāsh[im]
داشته باشین | dāshte bāsh[in] | داشته باشید | dāshte bāsh[id]
داشته باشن | dāshte bāsh[an] | داشته باشند | dāshte bāsh[and]'''
DASHTAN_NEG_SUBJ = '''
نداشته باشم | {na}dāshte bāsh[am] | نداشته باشم | {na}dāshte bāsh[am]
نداشته باشی | {na}dāshte bāsh[i] | نداشته باشی | {na}dāshte bāsh[i]
نداشته باشه | {na}dāshte bāsh[e] | نداشته باشد | {na}dāshte bāsh[ad]
نداشته باشیم | {na}dāshte bāsh[im] | نداشته باشیم | {na}dāshte bāsh[im]
نداشته باشین | {na}dāshte bāsh[in] | نداشته باشید | {na}dāshte bāsh[id]
نداشته باشن | {na}dāshte bāsh[an] | نداشته باشند | {na}dāshte bāsh[and]'''


def _from_present(present, pre):
    """Swap the mi- of a present spec for a subjunctive prefix ('be', 'bo') or for nothing (pre=None),
    and also build the negative (na-)."""
    pos, neg = [], []
    for fa, trm, w, wtrm in _rows(present):
        def cut(script):
            assert script.startswith('می‌'), script
            return script[len('می‌'):]

        def tr_cut(marked):
            assert marked.startswith('{mi}'), marked
            return marked[len('{mi}'):]
        b = 'ب' if pre else ''
        btr = '{%s}' % pre if pre else ''
        pos.append(f'{b}{cut(fa)} | {btr}{tr_cut(trm)} | {b}{cut(w)} | {btr}{tr_cut(wtrm)}')
        neg.append(f'ن{cut(fa)} | {{na}}{tr_cut(trm)} | ن{cut(w)} | {{na}}{tr_cut(wtrm)}')
    return '\n'.join(pos), '\n'.join(neg)


SUBJ_SPECS = {
    'amadan': (AMADAN_SUBJ, AMADAN_NEG_SUBJ),
    'avordan': (AVORDAN_SUBJ, AVORDAN_NEG_SUBJ),
    'bargashtan': (BARGASHTAN_SUBJ, BARGASHTAN_NEG_SUBJ),
    'budan': (BUDAN_SUBJ, BUDAN_NEG_SUBJ),
    'dashtan': (DASHTAN_SUBJ, DASHTAN_NEG_SUBJ),
}
SUBJ_FROM_PRESENT = {
    'raftan': (RAFTAN, 'be'), 'shodan': (SHODAN, 'be'), 'neshastan': (NESHASTAN, 'be'), 'kardan': (KARDAN, 'bo'),
    'didan': (DIDAN, 'be'), 'khordan': (KHORDAN, 'bo'), 'khastan': (KHASTAN, 'be'), 'dunestan': (DUNESTAN, 'be'),
    'tunestan': (TUNESTAN, 'be'), 'goftan': (GOFTAN, 'be'), 'dadan': (DADAN, 'be'), 'kharidan': (KHARIDAN, 'be'),
    'pokhtan': (POKHTAN, 'be'), 'khabidan': (KHABIDAN, 'be'), 'gereftan': (GEREFTAN, 'be'), 'shenidan': (SHENIDAN, 'be'),
    'fahmidan': (FAHMIDAN, 'be'), 'rundan': (RUNDAN, 'be'), 'mundan': (MUNDAN, 'be'), 'gozashtan': (GOZASHTAN, 'be'),
    'pushidan': (PUSHIDAN, 'be'), 'shenakhtan': (SHENAKHTAN, 'be'), 'khandidan': (KHANDIDAN, 'be'),
}
# In compounds of kardan and shodan, the subjunctive drops be-: sabr konam, bidār sham.
BARE_IN_COMPOUNDS = {'kardan', 'shodan'}
LATE_SUBJ = {'dashtan'}  # taught in Chapter 5, so built after the rest
EN_BASE = {'tunestan': 'be able to'}


def _prefix_of(variant):
    """(fa, tr, written fa, written tr) of a compound's first word, read back off its first form."""
    f = variant['present'][0]
    if f['trp'][0][0] != 'w':
        return None
    ptr = f['trp'][0][1].strip()
    n = len(ptr.split())
    pfa = ' '.join(f['fa'].split(' ')[:n])
    pw = ' '.join(f.get('w', f['fa']).split(' ')[:n])
    pwtr = ' '.join((f.get('wtr') or f['tr']).split(' ')[:n])
    return (pfa, ptr, pw, pwtr)


def add_subjunctives(verbs):
    for vid, v in verbs.items():
        for var in v['variants']:
            prefix = _prefix_of(var)
            if vid == 'budan':  # the adjective is written into budan's rows: خسته بودم
                adj = var['past'][0]
                prefix = (adj['fa'].split(' ')[0], adj['tr'].split(' ')[0])
            if vid in SUBJ_SPECS:
                pos, neg = SUBJ_SPECS[vid]
            else:
                spec, pre = SUBJ_FROM_PRESENT[vid]
                pos, neg = _from_present(spec['present'], None if (prefix and vid in BARE_IN_COMPOUNDS) else pre)
            en0 = var['present'][0]['en']
            be = en0[len('I am '):] if en0.startswith('I am ') else None
            base = EN_BASE.get(vid) or (None if be else en0[len('I '):])
            if be:
                en_pos = [f'(that) {s} be {be}' for s in SUBJ]
                en_neg = [f'(that) {s} not be {be}' for s in SUBJ]
            else:
                en_pos = [f'(that) {s} {base}' for s in SUBJ]
                en_neg = [f'(that) {s} don’t {base}' if i != 2 else f'(that) {s} not {base}' for i, s in enumerate(SUBJ)]
            var['subjunctive'] = [form(fa, trm, w or None, wtrm or None, en_pos[i], prefix) for i, (fa, trm, w, wtrm) in enumerate(_rows(pos))]
            var['neg_subjunctive'] = [form(fa, trm, w or None, wtrm or None, en_neg[i], prefix) for i, (fa, trm, w, wtrm) in enumerate(_rows(neg))]
