# Farsi course

A course for Sam to learn spoken Persian (Farsi) well enough to hold real conversations with his wife, Massoumeh (Mass), and to read and write by summer 2027. This file sets the rules for every chapter and for the app that runs them. Read it before writing content or code.

## The learner

- A writer by trade. Loves verbs, structure, the sound of words, and where words come from (hamsar = ham "same" + sar "head"). Give him the whole system, not just the piece the lesson needs.
- Has finished 20 vocabulary sets in Mango Languages. Every word he's seen is in `farsi_word_list.csv` (about 775 words).
- **Can't read Persian script yet.** He learned the alphabet in early 2026 and forgot it. Never put Persian in front of him without phonetics (see Language rules).
- His ear for Farsi is weak. Listening has to be trained on purpose, not just exposed.
- Loves quizzes. Loves writing by hand. Wants the course to live in his paper notebook and in the kitchen as well as in the app.
- Studies 20 minutes a day on his laptop (sometimes up to 45). Uses his iPhone for flashcards and listening.
- Talks with Mass in Farsi every day. She was born in Tehran and speaks kitchen-table Farsi with slang. She can't read script either. She takes part only in conversations and does no preparation.
- Wants to teach his American daughters to speak (not read yet). Their ages aren't recorded here; ask before tuning activities to an age.
- Dream: whisper-gossip with Mass in public, in Farsi. A thread of "gossip kit" phrases runs through the course.

## Language rules

- **Spoken Tehrani Persian comes first.** Teach the form people actually say (می‌ریم, خونه, می‌خوام) as the main form. Show the written/formal form next to it when it differs, labeled as written.
- **Phonetics on every Persian word and sentence, always.** That includes quiz prompts, answer options, verb tables, chips, cards, and stories. The only exceptions are reading tests, where hiding the phonetics is the test (read-it questions, secret messages).
- **Phonetics fade by letter, not by chapter.** The app knows which letters Sam has learned. Words made only of learned letters get a "you can read this" mark, and an optional setting hides their phonetics behind a tap. Never remove phonetics wholesale.
- **Precise phonetic style** (Sam chose this over Mango style): `ā` for the long a (bidār, khune), `a` for the short a, `i`, `u`, `e`, `o`, `ey`, `ow`, `kh`, `gh` (for both ق and غ), `sh`, `ch`, `zh`, `'` for a glottal stop. Lowercase, no stress marks. Use hyphens only for clarity (khaste-am, nun-o panir). `data/words.json` has a `tr` field converted from Mango spelling by `tools/convert_pron.py`; hand corrections go in its `OVERRIDES`.
- **English support fades slowly:** English translation on everything through Chapter 16; from Chapter 17, English on request. Instructions stay in English until Sam asks otherwise.
- **No typing in Persian script.** Sam has no Persian keyboard. "Type what you hear" answers are typed in English letters and checked loosely.
- **No unscripted speaking prompts until Chapter 5.** Until then, speaking is shadowing (repeat after the voice, record, compare) and conversation cards.

## Vocabulary rules

- `farsi_word_list.csv` is the master list (the copy at `~/Desktop/Farsi/farsi_word_list.csv` is kept in sync). Every chapter adds its new words to it, along with words Mass teaches in conversation, which Sam logs in the app.
- Columns: `id, mango_set, theme, english, persian_written, mango_pronunciation, persian_spoken, spoken_pronunciation, note, also_in_sets, chapter, source` (source is mango, course, or mass).
- Each chapter introduces 15–20 new words. Other Persian in a chapter should use known words; when a scene needs an unknown word, give it phonetics and meaning like everything else. Look up review words by their Persian spelling, not by remembered ids.
- Never present words in a fixed order. Shuffle drills, and use words inside sentences rather than lists.
- Every lesson opens with a retrieval warm-up of older words that feeds the spaced-repetition schedule.
- The spoken forms (in the list and in `tools/verbs.py`) were written by Claude and haven't been checked by a native speaker. If Sam reports that Mass says something differently, update the source and rebuild.

## Course shape

`data/course.json` is the map: 30 chapters in four seasons (house; out in the world; spring; summer), from the week of Nov 16, 2026 to early July 2027, with milestones. The dates were reworked on Dec 28, 2026: Review 1 is the week of Dec 28, Chapter 5 starts Jan 4, and Nowruz (now Chapter 15) must stay in the week of Mar 15. There are no spare weeks before it; if one is missed, move Errands (Chapter 10) to after Nowruz. Keep it current when chapters change. Every chapter runs six tracks:

- **Talk.** One household scene per day (audio first, English hidden until tapped), a conversation card for Mass each day, and two weekend cards. Topics: schedules, work, this week and last week, plans and travel, food and the kitchen, family and in-laws, feelings and arguments, gossip in public.
- **Verb lab.** Full tables for every verb taught: present, past, subjunctive (from Chapter 4), and command, all six persons (man, to, u, mā, shomā, unā), with a negative toggle and written forms on request. Compounds share a table with tabs (boland shodan / bidār shodan / shodan), so Sam sees that only the light verb changes. Each verb has a short "story" for a writer: stems, quirks, etymology. Tenses are added to the tables as the course reaches them.
- **Ear gym.** Minimal pairs in both voices, then test rounds; spoken-vs-written rule cards (ān→un, -ad→-e); shadowing with recording; mixed review on day 5.
- **Reading & writing.** 10 letters a week in shape families (Chapter 1: ا آ ب پ ت ث ن ی د ر و; then ذ ز ژ ج چ ح خ س ش م; then ص ض ط ظ ع غ ف ق ک گ; then ل ه and the extras), so the alphabet is done by mid-December. Letter examples may use only letters already taught. Then decoding, real texts, and writing.
- **Word stories & verse.** Root families (bin-, ham-, -gāh, -stān…) and one line of poetry per chapter, glossed word by word.
- **Home.** Teach the girls (games, routines, speaking only), kitchen labels to print and tape up, the gossip kit.

Each day also has **In your notebook**: 10 minutes of paper tasks, with a printable tracing sheet for that day.

## Building content

- Chapter content lives in `data/chapter-N.json`, generated by a Python builder per chapter (`tools/build_ch1.py` … `tools/build_ch5.py`; copy `build_ch5.py` for new chapters. The alphabet is complete, so `KNOWN_LETTERS` no longer changes and `letters` stays empty). Don't hand-edit the JSON. Each builder also writes `data/verbs.json`, appends its new words to `farsi_word_list.csv` (`sync_word_list`; then copy the CSV to `~/Desktop/Farsi/`), and refuses to build if any reading material uses a letter not yet taught or a drill points at a verb form that doesn't exist. After changing `tools/verbs.py`, rebuild every chapter so they all share the new `verbs.json`.
- New words take the next free id (Chapter 2 used 1019–1037, Chapter 3 1038–1055, Chapter 4 1056–1071, Chapter 5 1072–1088). Words Sam logs from Mass are numbered from 100001 by the app, so they never collide with these. Check a planned word against the CSV first: many everyday words are already there from Mango, and those are review words.
- `tools/content.py` holds the helpers: `P(fa, tr, en, w=, wtr=)` makes a Persian item with audio; `table()` builds verb tables from row specs.
- `tools/verbs.py` is the verb bank, written as rows of `spoken script | spoken phonetics | written script | written phonetics`, with phonetics markup `{prefix}stem[ending]`. The builder writes `data/verbs.json`.
- Step types the app renders: warmup, listen, story, words, verbs, ear, rule, earmix, script, secret, shadow, check, verbgym, notebook, talk, teach, gossip, verse, roots, massvoice. Question types: mc, listen, read, type, build, conj (conj is generated from the verb bank).
- Step types that start in Chapter 5: `possess` (my/your/his tables, one tab per kind of noun ending), `decode` (reading with no vowels or ezafe marks; a card can hold two readings), `rhythm` (a verse as long and short beats, written with `feet()`), and `speak` (unscripted: prompt, countdown, takes kept in memory only, a sample answer behind a tap). In reading material, put the bare script in `fa` and give the voice the marked spelling through `say`.
- Building also writes `data/audio-manifest.json`.
- Voices alternate d/f in build order, and the voice is part of each audio hash, so build order must stay stable. The verb bank is built inside `voice_scope()` (one scope per chapter's verbs, added in `build_verbs`), and chapter builders call `reset_voices()` after `build_verbs()`. Add new verbs in a new scope at the end; never reorder existing verbs or content, or old audio gets new names. Delete `tools/__pycache__` if an edit seems to be ignored.
- Verbs with no everyday command (dāshtan, tunestan…) leave out `imp` and set `noImp` to a one-line note. `table(..., en_forms=)` overrides English that doesn't conjugate regularly (can / could).
- The subjunctive (`subjunctive`, `neg_subjunctive`) is added to every variant by `add_subjunctives()` in its own voice scope at the end of `build_verbs()`, mostly by swapping mi- for be-/bo- (`SUBJ_FROM_PRESENT`). A new verb needs an entry there, or explicit rows in `SUBJ_SPECS` if it's irregular. Compounds of kardan and shodan drop the be- (sabr konam). The app shows the column and drills it only once Chapter 4 exists. A variant with `from: N`, or a verb with `subjFrom: N` (dāshtan: dāshte bāsham, Chapter 5), stays out of the verb tables and random drills of earlier chapters (`taughtVariants()` in `app.js`); the verb sheet shows everything.

- The Yalda page is a one-off kit, not a chapter: `tools/build_yalda.py` writes `data/yalda.json`. Its Home page card appears only between the `show` dates; the December 21 milestone on the course map always links to it. The app deals its six fāls at random because neither Sam nor Mass can read the Divan. Its new words (anār, hendune, ājil, fāl, niyyat) joined the word list with Chapter 5, which also teaches two more lines of the same poem (ghazal 255).
- The story so far: the tired neighbor's story ended in Review 1 (the young woman was his sister, visiting from Tehran). From Chapter 5 she is Shirin, a friend of Sam and Mass who also watches from her window with binoculars.
- The review units are one-offs between chapters. `tools/build_review4.py` writes `data/review-4.json` (loaded as chapter `4.5`, labeled "Review 1") and `data/reference.json` (the alphabet page and verb sheet). Run it after the chapter builders. It teaches no new words and reads old scenes from the chapter files. Every verb in the bank must be in one of its `verb_groups()`, or it refuses to build, so add new verbs there too. The printed verb sheet (`#verbs/print`) must fit one letter page: about 979px at 739px wide. It was 888px with 28 verbs, so measure it again when you add more.
- Ids in the app can contain a dot (chapter 4.5): look elements up with `byId()`, not `$('#…')`.
- Review-only step types: checkup, snapshot, roleplay, alpha, verbsheet, fourways, shift, saga, bingo, games; question type: scene. Role-play is scripted (he says a given line), so it doesn't break the no-unscripted-speaking rule.
- The app counts misses on verbs, letters, and sound pairs (`farsi_misses`; a right answer takes one off), and the drills favor them. Words use the spaced-repetition schedule instead.

## Audio

- Generate every clip with `.venv/bin/python tools/gen_audio.py`, which reads the manifest, makes only missing files, normalizes to -16 LUFS, and stitches scene files. It uses Microsoft's Persian neural voices through `edge-tts`: `fa-IR-DilaraNeural` (d) and `fa-IR-FaridNeural` (f). Mass's lines use Dilara and Sam's use Farid; everything else alternates. Ear-training pairs record both voices.
- Filenames are content hashes (`audio/tts/<hash>.mp3`), so rebuilding is idempotent and regeneration is safe.
- In a cloud session, run it as `SSL_CERT_FILE=/root/.ccr/ca-bundle.crt .venv/bin/python tools/gen_audio.py` (it routes through `HTTPS_PROXY` and needs speech.platform.bing.com allowed; the `farsi-with-mass` cloud environment allows it).
- Feed the voices the spoken spelling. Listen for mispronunciations and note them here.

## The app

- One static web app (`index.html`, `app.js`, `style.css`), no build step, serving every chapter from the data files. Routes: `#dashboard`, `#map`, `#chapter/N`, `#chapter/N/day/D`, `#flashcards`, `#wordlog`, `#print/N/D` (tracing sheet), `#labels/N` (kitchen labels), `#yalda` and `#yalda/print` (Yalda night), `#alphabet` and `#verbs` (reference pages, each with `/print`), `#bingo/print`.
- All Persian is drawn through `fa()` / `faChip()` in `app.js`, which attach phonetics and audio. Don't render Persian any other way.
- Works on a laptop and on an iPhone. Progress, spaced-repetition state, and settings live in localStorage (prefix `farsi_`); the before-and-after recordings live in IndexedDB and never leave the browser. Hosted on GitHub Pages at https://sam-osterhout.github.io/farsi-with-mass/.
- Design: Persian blue, turquoise, coral, and sand; Vazirmatn for Persian; Crimson Pro and DM Sans for English.

## Files

- `farsi_word_list.csv`: master vocabulary list
- `data/`: words, verbs, course map, chapters, audio manifest
- `tools/`: builders, audio generator, phonetics converter
- `CLAUDE.md`: this file
- `mango-screenshots/` (not in git): the source for the word list. Some lists were cut off, so a few Mango words may be missing.
