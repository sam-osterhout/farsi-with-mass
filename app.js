/* ══════════════════════════════════════════════
   FARSI WITH MASS — Application
   Rule one: Persian never appears without its phonetics.
   ══════════════════════════════════════════════ */

(function () {
  'use strict';

  // ─── Icons ──────────────────────────────────
  const svg = (p, fill) => '<svg viewBox="0 0 24 24" fill="' + (fill ? 'currentColor' : 'none') + '" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' + p + '</svg>';
  const ICONS = {
    home: svg('<path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/>'),
    book: svg('<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>'),
    cards: svg('<rect x="2" y="4" width="20" height="14" rx="2"/><line x1="8" y1="22" x2="16" y2="22"/>'),
    map: svg('<polygon points="1 6 1 22 8 18 16 22 23 18 23 2 16 6 8 2 1 6"/><line x1="8" y1="2" x2="8" y2="18"/><line x1="16" y1="6" x2="16" y2="22"/>'),
    edit: svg('<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>'),
    play: svg('<polygon points="6 4 20 12 6 20 6 4"/>', true),
    slow: svg('<circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15 14"/>'),
    mic: svg('<rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10a7 7 0 0 0 14 0"/><line x1="12" y1="17" x2="12" y2="22"/>'),
    stop: svg('<rect x="6" y="6" width="12" height="12" rx="1"/>', true),
    check: svg('<polyline points="20 6 9 17 4 12"/>'),
    x: svg('<line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>'),
    left: svg('<polyline points="15 18 9 12 15 6"/>'),
    right: svg('<polyline points="9 18 15 12 9 6"/>'),
    trash: svg('<polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>'),
    plus: svg('<line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/>'),
    print: svg('<polyline points="6 9 6 2 18 2 18 9"/><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="8"/>'),
    pen: svg('<path d="M12 19l7-7 3 3-7 7-3-3z"/><path d="M18 13l-1.5-7.5L2 2l3.5 14.5L13 18l5-5z"/><path d="M2 2l7.586 7.586"/><circle cx="11" cy="11" r="2"/>'),
    eye: svg('<path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/>'),
    shuffle: svg('<polyline points="16 3 21 3 21 8"/><line x1="4" y1="20" x2="21" y2="3"/><polyline points="21 16 21 21 16 21"/><line x1="15" y1="15" x2="21" y2="21"/><line x1="4" y1="4" x2="9" y2="9"/>'),
  };

  const ALPHABET = 'ا آ ب پ ت ث ج چ ح خ د ذ ر ز ژ س ش ص ض ط ظ ع غ ف ق ک گ ل م ن و ه ی'.split(' ');
  const LETTER_COUNT = 32; // آ counts with ا

  // ─── State ──────────────────────────────────
  const state = {
    words: [], chapters: {}, verbs: null, course: null, yalda: null, ref: null, fal: { deck: [], current: null },
    srs: {}, wordLog: [], progress: {}, settings: {}, misses: {}, checkups: {}, bingo: null,
    view: 'dashboard', ch: null, day: null, printCh: null, printDay: null,
    flash: { filter: 'due', mode: 'fa2en', index: 0, flipped: false, deck: [] },
  };
  const QZ = {};      // question key -> runtime record
  const GROUPS = {};  // step key -> { keys: [], ch, day, step }
  const ROUNDS = {};  // step key -> ear/rule round state
  const VUI = {};     // verb table UI state
  const RECS = {};    // shadow recordings: key -> object URL
  const GEN = {};     // cached generated content per step key

  // ─── Storage ────────────────────────────────
  const PREFIX = 'farsi_';
  function save(key, value) { try { localStorage.setItem(PREFIX + key, JSON.stringify(value)); } catch (e) { /* storage unavailable */ } }
  function load(key, fallback) {
    try { const raw = localStorage.getItem(PREFIX + key); return raw ? JSON.parse(raw) : fallback; } catch (e) { return fallback; }
  }

  // ─── Utilities ──────────────────────────────
  function esc(str) {
    if (str === null || str === undefined) return '';
    return String(str).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#039;');
  }
  function shuffle(arr) {
    const a = arr.slice();
    for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
    return a;
  }
  const pick = (arr) => arr[Math.floor(Math.random() * arr.length)];
  const $ = (sel, root) => (root || document).querySelector(sel);
  const byId = (id) => document.getElementById(id); // ids may hold a dot (the review is chapter 4.5)
  const $$ = (sel, root) => Array.from((root || document).querySelectorAll(sel));

  function toast(msg) {
    let el = $('.toast');
    if (!el) { el = document.createElement('div'); el.className = 'toast'; document.body.appendChild(el); }
    el.textContent = msg;
    el.classList.add('show');
    clearTimeout(toast.t);
    toast.t = setTimeout(() => el.classList.remove('show'), 2200);
  }

  // ─── Progress ───────────────────────────────
  const sk = (ch, day, i) => ch + '_' + day + '_' + i;
  function isDone(ch, day, i) { return !!state.progress[sk(ch, day, i)]; }
  function markDone(ch, day, i) {
    const key = sk(ch, day, i);
    if (state.progress[key]) return;
    state.progress[key] = true;
    save('progress', state.progress);
    const el = $('#step_' + i);
    if (el && state.view === 'day') {
      el.classList.add('step-done');
      const num = $('.step-number', el);
      if (num) num.innerHTML = ICONS.check;
      const btn = $('.mark-done', el);
      if (btn) btn.outerHTML = '<div class="done-note">' + ICONS.check + ' Done</div>';
    }
    const step = getDay(ch, day).steps[i];
    if (step.type === 'script') toast('Letters learned: ' + step.letters.map((l) => l.ch).join(' '));
  }
  // A review unit sits between chapters (4.5 follows 4) and has its own label.
  const chLabel = (n) => (state.chapters[n] && state.chapters[n].label) || 'Chapter ' + n;
  function getDay(ch, day) { return state.chapters[ch].days.find((d) => d.number === day); }
  function dayProgress(ch, day) {
    const d = getDay(ch, day);
    const steps = d.steps.filter((s) => s.type !== 'massvoice');
    let done = 0;
    d.steps.forEach((s, i) => { if (s.type !== 'massvoice' && isDone(ch, day, i)) done++; });
    return { done, total: steps.length };
  }
  function chapterProgress(ch) {
    let done = 0, total = 0;
    state.chapters[ch].days.forEach((d) => { const p = dayProgress(ch, d.number); done += p.done; total += p.total; });
    return { done, total };
  }

  // ─── Letters learned ───────────────────────
  function learnedLetters() {
    const set = new Set();
    Object.keys(state.chapters).forEach((c) => {
      state.chapters[c].days.forEach((d) => {
        d.steps.forEach((s, i) => {
          if (s.type === 'script' && isDone(+c, d.number, i)) s.letters.forEach((l) => { set.add(l.ch); if (l.ch === 'ا') set.add('آ'); });
        });
      });
    });
    return set;
  }
  function normalizeScript(text) {
    return (text || '').replace(/[ً-ٰٟ‌‍\s.,!?؟،؛:…«»"'()\-–—]/g, '')
      .replace(/ي/g, 'ی').replace(/ك/g, 'ک').replace(/[أإ]/g, 'ا').replace(/ة/g, 'ه').replace(/ـ/g, '');
  }
  let LEARNED = new Set();
  function canRead(fa) {
    if (!LEARNED.size || !fa) return false;
    const chars = normalizeScript(fa);
    if (!chars) return false;
    for (const c of chars) if (!LEARNED.has(c)) return false;
    return true;
  }

  // ─── SRS (SM-2 inspired) ────────────────────
  function srsCard(id) {
    if (!state.srs[id]) state.srs[id] = { ease: 2.5, interval: 0, reps: 0, due: Date.now(), last: null };
    return state.srs[id];
  }
  function review(id, quality) {
    const c = srsCard(id), DAY = 86400000;
    if (quality < 2) { c.reps = 0; c.interval = quality === 0 ? 0 : 1; }
    else { c.reps++; c.interval = c.reps === 1 ? 1 : c.reps === 2 ? 3 : Math.round(c.interval * c.ease); }
    c.ease = Math.max(1.3, c.ease + (0.1 - (3 - quality) * (0.08 + (3 - quality) * 0.02)));
    c.due = Date.now() + c.interval * DAY;
    c.last = Date.now();
    save('srs', state.srs);
  }
  const isDue = (id) => !state.srs[id] || Date.now() >= state.srs[id].due;
  const seen = (id) => !!state.srs[id] && state.srs[id].last;

  // ─── Audio ──────────────────────────────────
  let current = null;
  function play(path, rate) {
    if (current) { current.pause(); current = null; }
    if (!path) return;
    current = new Audio(path);
    current.playbackRate = rate || 1;
    if ('preservesPitch' in current) current.preservesPitch = true;
    current.play().catch(() => {});
  }
  function audioBtn(path, size, rate) {
    if (!path) return '';
    return '<button class="audio-btn' + (size ? ' audio-btn-' + size : '') + '" data-audio="' + esc(path) + '"' + (rate ? ' data-rate="' + rate + '"' : '') + ' title="Play" aria-label="Play">' + ICONS.play + '</button>';
  }
  function slowBtn(path) {
    if (!path) return '';
    return '<button class="audio-btn audio-btn-slow" data-audio="' + esc(path) + '" data-rate="0.7" title="Play slowly" aria-label="Play slowly">' + ICONS.slow + '</button>';
  }

  // ─── Persian display ───────────────────────
  // The single place Persian is drawn: script, phonetics, meaning, audio.
  function fa(item, opts) {
    opts = opts || {};
    if (!item) return '';
    const readable = canRead(item.fa);
    const fade = readable && state.settings.fadeTr && !opts.keepTr;
    const size = opts.size || 'md';
    let h = '<div class="fa fa-' + size + (readable ? ' readable' : '') + (opts.cls ? ' ' + opts.cls : '') + '">';
    h += '<div class="fa-line">';
    if (!opts.noAudio && item.audio) h += audioBtn(item.audio, size === 'lg' ? 'lg' : size === 'sm' ? 'sm' : '');
    h += '<span class="fa-script" lang="fa" dir="rtl">' + esc(item.fa) + '</span>';
    if (readable) h += '<span class="read-badge" title="Every letter here is one you’ve learned">' + ICONS.check + '</span>';
    h += '</div>';
    h += '<div class="fa-tr' + (fade ? ' faded' : '') + '"' + (fade ? ' data-act="reveal"' : '') + '>' + trHtml(item) + '</div>';
    if (item.en && !opts.noEn) {
      h += opts.hideEn ? '<div class="fa-en hidden-en" data-act="reveal">' + esc(item.en) + '</div>' : '<div class="fa-en">' + esc(item.en) + '</div>';
    }
    if (item.w && (state.settings.showWritten || opts.written)) {
      h += '<div class="fa-written"><span class="written-label">written</span> <span lang="fa" dir="rtl">' + esc(item.w) + '</span> <span class="fa-wtr">' + esc(item.wtr || '') + '</span></div>';
    }
    h += '</div>';
    return h;
  }
  function trHtml(item) {
    if (!item.trp) return esc(item.tr);
    return item.trp.map(([k, t]) => '<span class="tp-' + k + '">' + esc(t) + '</span>').join('');
  }
  // Compact form for options and chips: script over phonetics.
  function faChip(item, showEn) {
    const readable = canRead(item.fa);
    return '<span class="chip-fa' + (readable ? ' readable' : '') + '"><span class="chip-script" lang="fa" dir="rtl">' + esc(item.fa) + '</span>' +
      '<span class="chip-tr">' + trHtml(item) + '</span>' + (showEn && item.en ? '<span class="chip-en">' + esc(item.en) + '</span>' : '') + '</span>';
  }

  // ─── Routing ────────────────────────────────
  function handleHash() {
    const parts = (location.hash.slice(1) || 'dashboard').split('/');
    const view = parts[0];
    document.body.classList.toggle('print-mode', view === 'print' || view === 'labels' || (['yalda', 'alphabet', 'verbs', 'bingo'].includes(view) && parts[1] === 'print'));
    if (recorder && recorder.state === 'recording') recorder.stop();
    if (view === 'chapter' && parts[1]) {
      state.ch = +parts[1];
      if (parts[2] === 'day' && parts[3]) { state.day = +parts[3]; state.view = 'day'; } else { state.day = null; state.view = 'chapter'; }
    } else if (view === 'print') { state.printCh = +parts[1]; state.printDay = +parts[2]; state.view = 'print'; }
    else if (view === 'labels') { state.printCh = +parts[1]; state.view = 'labels'; }
    else if (view === 'yalda' && state.yalda) state.view = parts[1] === 'print' ? 'yaldaprint' : 'yalda';
    else if (['alphabet', 'verbs'].includes(view) && state.ref) state.view = view + (parts[1] === 'print' ? 'print' : '');
    else if (view === 'bingo' && gossipAll().length) state.view = 'bingoprint';
    else if (['flashcards', 'wordlog', 'map'].includes(view)) state.view = view;
    else state.view = 'dashboard';
    render();
    if (state.view === 'verbs' && byId('vs_' + parts[1])) toggleVerb(parts[1]);
    const target = parts[4] === 'step' ? byId('step_' + parts[5]) : state.view === 'verbs' ? byId('vs_' + parts[1]) : null;
    if (target) target.scrollIntoView(); else window.scrollTo(0, 0);
  }

  function render() {
    LEARNED = learnedLetters();
    const views = { dashboard: renderDashboard, map: renderMap, chapter: renderChapter, day: renderDay, flashcards: renderFlashcards, wordlog: renderWordLog, print: renderPrint, labels: renderLabels, yalda: renderYalda, yaldaprint: renderYaldaPrint,
      alphabet: renderAlphabet, alphabetprint: renderAlphabetPrint, verbs: renderVerbs, verbsprint: renderVerbsPrint, bingoprint: renderBingoPrint };
    let html;
    try {
      html = (views[state.view] || renderDashboard)();
    } catch (err) {
      // Never fail silently: say so, and offer the fix that almost always works.
      console.error(err);
      html = '<div class="main"><div class="empty-state"><h3>This page didn’t load properly.</h3><p>Usually the browser is holding on to an old copy of the app. Refresh the page (on a laptop, Cmd+Shift+R; on an iPhone, close the tab and open it again).</p>' +
        '<p class="text-xs text-muted">' + esc(err && err.message) + '</p><p><a href="#dashboard" class="btn btn-primary">Home</a></p></div></div>';
    }
    if (!['print', 'labels', 'yaldaprint', 'alphabetprint', 'verbsprint', 'bingoprint'].includes(state.view)) html += renderNav();
    $('#app').innerHTML = html;
    afterRender();
  }

  function renderNav() {
    const cur = state.ch || 1;
    const items = [
      { id: 'dashboard', icon: ICONS.home, label: 'Home', hash: 'dashboard' },
      { id: 'chapter', icon: ICONS.book, label: 'Learn', hash: 'chapter/' + cur },
      { id: 'flashcards', icon: ICONS.cards, label: 'Review', hash: 'flashcards' },
      { id: 'map', icon: ICONS.map, label: 'Course', hash: 'map' },
      { id: 'wordlog', icon: ICONS.edit, label: 'Mass’s words', hash: 'wordlog' },
    ];
    return '<nav class="nav">' + items.map((it) => {
      const active = state.view === it.id || (it.id === 'chapter' && state.view === 'day');
      return '<a href="#' + it.hash + '" class="nav-item' + (active ? ' active' : '') + '">' + it.icon + '<span>' + it.label + '</span></a>';
    }).join('') + '</nav>';
  }

  // ─── Dashboard ──────────────────────────────
  function nextDay() {
    const chs = Object.keys(state.chapters).map(Number).sort((a, b) => a - b);
    for (const c of chs) for (const d of state.chapters[c].days) {
      const p = dayProgress(c, d.number);
      if (p.done < p.total) return { ch: c, day: d };
    }
    return null;
  }

  function renderDashboard() {
    const due = state.words.filter((w) => isDue(w.id)).length;
    const nd = nextDay();
    let h = '<div class="main">';
    h += '<header class="dash-head"><div class="dash-fa" lang="fa" dir="rtl">فارسی با معصومه</div><h1>Farsi with Mass</h1>';
    h += '<p class="dash-goal">' + esc(state.course ? state.course.goal : '') + '</p></header>';

    h += yaldaCard();
    if (nd) {
      const ch = state.chapters[nd.ch];
      h += '<a class="today-card" href="#chapter/' + nd.ch + '/day/' + nd.day.number + '">';
      h += '<div class="today-kicker">Today · ' + esc(chLabel(nd.ch)) + ', Day ' + nd.day.number + '</div>';
      h += '<div class="today-title">' + esc(nd.day.title.en) + '</div>';
      h += '<div class="today-fa"><span lang="fa" dir="rtl">' + esc(nd.day.title.fa) + '</span> <span class="today-tr">' + esc(nd.day.title.tr) + '</span></div>';
      h += '<div class="today-sub">' + esc(nd.day.subtitle) + '</div>';
      const mins = nd.day.steps.reduce((a, s) => a + (s.type === 'notebook' ? 0 : s.minutes || 0), 0);
      h += '<div class="today-meta"><span>' + ICONS.book + ' ~' + mins + ' min on screen</span><span>' + ICONS.pen + ' ~10 min on paper</span><span>' + esc(ch.title.en) + '</span></div>';
      h += '<span class="btn btn-coral">Start ' + ICONS.right + '</span></a>';
    }

    h += '<div class="stats-row">';
    h += '<div class="stat-card"><span class="stat-number">' + Math.min(LEARNED.has('آ') ? LEARNED.size - 1 : LEARNED.size, LETTER_COUNT) + '<small>/32</small></span><span class="stat-label">letters</span></div>';
    h += '<div class="stat-card"><span class="stat-number">' + Object.values(state.srs).filter((c) => c.reps >= 2).length + '</span><span class="stat-label">words solid</span></div>';
    h += '<a class="stat-card" href="#flashcards"><span class="stat-number">' + due + '</span><span class="stat-label">due for review</span></a>';
    h += '</div>';

    h += '<section class="panel"><div class="panel-head"><h2>Your alphabet</h2>' + (state.ref ? '<a href="#alphabet" class="text-sm">All 32, in order ' + ICONS.right + '</a>' : '') + '</div>';
    h += '<div class="alpha-grid" dir="rtl">' + ALPHABET.map((l) => '<span class="alpha' + (LEARNED.has(l) ? ' on' : '') + '" lang="fa">' + l + '</span>').join('') + '</div></section>';

    if (state.ref) h += '<section class="panel"><h2>Look it up</h2>' + refLinks() + '</section>';

    h += '<section class="panel"><div class="panel-head"><h2>Chapters</h2><a href="#map" class="text-sm">See the whole course ' + ICONS.right + '</a></div>';
    Object.keys(state.chapters).map(Number).sort((a, b) => a - b).forEach((n) => {
      const ch = state.chapters[n], p = chapterProgress(n), pct = p.total ? Math.round((p.done / p.total) * 100) : 0;
      h += '<a href="#chapter/' + n + '" class="chapter-card"><div class="chapter-number">' + esc(chLabel(n)) + '</div>';
      h += '<h3>' + esc(ch.title.en) + ' <span class="chapter-fa" lang="fa" dir="rtl">' + esc(ch.title.fa) + '</span> <span class="chapter-tr">' + esc(ch.title.tr) + '</span></h3>';
      h += '<div class="chapter-theme">' + esc(ch.description) + '</div>';
      h += '<div class="progress-bar-container"><div class="progress-bar" style="width:' + pct + '%"></div></div><div class="text-xs text-muted">' + pct + '% complete</div></a>';
    });
    h += '</section>';

    h += '<section class="panel"><h2>Settings</h2>';
    h += toggle('fadeTr', 'Hide phonetics on words I can read', 'Words made only of letters you’ve learned show the script first; tap to see the phonetics. Off by default.');
    h += toggle('showWritten', 'Show written (formal) forms', 'Adds the dictionary spelling under spoken forms, e.g. خانه khāne under خونه khune.');
    h += '</section>';

    h += '<details class="panel"><summary><h2>Mango review sets</h2></summary><div class="mango-grid">';
    const sets = [...new Set(state.words.map((w) => w.mango_set).filter(Boolean))].sort((a, b) => a - b);
    h += sets.map((s) => '<button class="btn btn-secondary btn-sm" data-act="mango" data-set="' + s + '">Set ' + s + '</button>').join('');
    h += '</div></details></div>';
    return h;
  }
  function toggle(key, label, desc) {
    return '<label class="setting"><input type="checkbox" data-act="setting" data-key="' + key + '"' + (state.settings[key] ? ' checked' : '') + '><span><b>' + esc(label) + '</b><br><span class="text-sm text-muted">' + esc(desc) + '</span></span></label>';
  }

  // ─── Course map ─────────────────────────────
  function renderMap() {
    const c = state.course;
    let h = '<div class="main"><header class="map-head"><h1>The course</h1><p>' + esc(c.goal) + '</p></header>';
    h += '<div class="week-shape">' + ['screen', 'paper', 'kitchen'].map((k) => '<div><b>' + k[0].toUpperCase() + k.slice(1) + '</b><p>' + esc(c.week[k]) + '</p></div>').join('') + '</div>';
    h += '<h2>Six tracks, every chapter</h2><div class="tracks">' + c.tracks.map((t) => '<div class="track track-' + t.id + '"><b>' + esc(t.name) + '</b><p>' + esc(t.desc) + '</p></div>').join('') + '</div>';
    h += '<h2>Milestones</h2><ol class="milestones">' + c.milestones.map((m) => '<li><span class="ms-date">' + fmtDate(m.date) + '</span>' + (m.href ? '<a href="' + esc(m.href) + '">' + esc(m.text) + '</a>' : esc(m.text)) + '</li>').join('') + '</ol>';
    c.seasons.forEach((s) => {
      h += '<section class="season"><div class="season-head"><span class="season-n">Season ' + s.n + '</span><h2>' + esc(s.name) + '</h2><span class="text-muted">' + esc(s.dates) + '</span></div>';
      s.chapters.forEach((ch) => {
        const ready = !!state.chapters[ch.n];
        h += '<' + (ready ? 'a href="#chapter/' + ch.n + '"' : 'div') + ' class="map-ch' + (ready ? ' ready' : '') + '">';
        h += '<div class="map-ch-top"><span class="map-n">' + ch.n + '</span><span class="map-week">week of ' + fmtDate(ch.week) + '</span>' + (ready ? '<span class="map-ready">ready</span>' : '') + '</div>';
        h += '<div class="map-title">' + esc(ch.en) + ' <span lang="fa" dir="rtl">' + esc(ch.fa) + '</span> <span class="map-tr">' + esc(ch.tr) + '</span></div>';
        h += '<dl class="map-tracks"><dt>Talk</dt><dd>' + esc(ch.talk) + '</dd><dt>Verbs</dt><dd>' + esc(ch.verbs) + '</dd><dt>Ear</dt><dd>' + esc(ch.ear) + '</dd><dt>Script</dt><dd><span lang="fa">' + esc(ch.script) + '</span></dd><dt>Roots</dt><dd>' + esc(ch.roots) + '</dd></dl>';
        h += '</' + (ready ? 'a' : 'div') + '>';
        const rv = state.chapters[ch.n + 0.5];
        if (rv) h += '<a href="#chapter/' + rv.number + '" class="map-ch ready map-review"><div class="map-ch-top"><span class="map-week">' + esc(rv.label) + '</span><span class="map-ready">ready</span></div><div class="map-title">' + esc(rv.title.en) + ' <span lang="fa" dir="rtl">' + esc(rv.title.fa) + '</span> <span class="map-tr">' + esc(rv.title.tr) + '</span></div><p class="text-sm">' + esc(rv.description) + '</p></a>';
      });
      h += '</section>';
    });
    return h + '</div>';
  }
  function fmtDate(iso) { return new Date(iso + 'T12:00:00').toLocaleDateString('en-US', { month: 'short', day: 'numeric' }); }

  // ─── Chapter overview ──────────────────────
  function renderChapter() {
    const n = state.ch, ch = state.chapters[n];
    if (!ch) return '<div class="main"><div class="empty-state"><h3>Chapter ' + n + ' isn’t written yet.</h3><a href="#map" class="btn btn-primary">See the course map</a></div></div>';
    let h = '<div class="main"><a href="#dashboard" class="back-link">' + ICONS.left + ' Home</a>';
    h += '<header class="chapter-head"><div class="chapter-number">' + esc(chLabel(n)) + (ch.week ? ' · week of ' + fmtDate(ch.week) : ' · after Chapter ' + Math.floor(n)) + '</div>';
    h += '<h1>' + esc(ch.title.en) + '</h1>' + fa(ch.title, { size: 'lg', noEn: true });
    h += '<p class="chapter-theme">' + esc(ch.description) + '</p></header>';
    h += '<div class="objectives-box"><h3>By the end of this week, you can:</h3><ul>' + ch.objectives.map((o) => '<li>' + esc(o) + '</li>').join('') + '</ul></div>';
    h += ch.review ? weakSpots() + '<section class="panel"><h2>Look it up</h2>' + refLinks() + '</section>' : chapterGlance(n, ch);
    h += '<div class="day-list">';
    ch.days.forEach((d) => {
      const p = dayProgress(n, d.number), done = p.done === p.total;
      const mins = d.steps.reduce((a, s) => a + (s.type === 'notebook' ? 0 : s.minutes || 0), 0);
      h += '<a href="#chapter/' + n + '/day/' + d.number + '" class="day-card' + (done ? ' completed' : '') + '">';
      h += '<span class="day-status ' + (done ? 'done' : p.done ? 'started' : 'pending') + '">' + (done ? ICONS.check : d.number) + '</span>';
      h += '<div class="day-card-content"><div class="day-card-title">' + esc(d.title.en) + ' <span lang="fa" dir="rtl" class="day-card-fa">' + esc(d.title.fa) + '</span> <span class="day-card-tr">' + esc(d.title.tr) + '</span></div>';
      h += '<div class="day-card-subtitle">' + esc(d.subtitle) + '</div><div class="text-xs text-muted">~' + mins + ' min · ' + d.steps.length + ' steps · ' + p.done + '/' + p.total + ' done</div></div></a>';
    });
    h += '</div>';
    h += '<h2 class="section-h">Weekend with Mass</h2><div class="conv-cards">' + ch.weekendCards.map((c) => talkCard(c)).join('') + '</div>';
    if (ch.review) return h + '</div>';
    h += '<h2 class="section-h">In the house</h2><div class="house-links">';
    h += '<a class="btn btn-secondary" href="#labels/' + n + '" target="_blank">' + ICONS.print + ' Print kitchen labels</a>';
    h += '<a class="btn btn-secondary" href="#flashcards" data-act="flashfilter" data-filter="ch' + n + '">' + ICONS.cards + ' Chapter ' + n + ' flashcards</a></div>';
    return h + '</div>';
  }

  // Everything the chapter teaches, gathered from its days: a map for review.
  // Chips play their audio; each group's label jumps to the step that teaches it.
  function chapterGlance(n, ch) {
    const wordById = (id) => ch.words.find((w) => w.id === id);
    const link = (d, i) => '#chapter/' + n + '/day/' + d + (i === undefined ? '' : '/step/' + i);
    const group = (href, label, body) => '<div class="gl-group"><a class="gl-label" href="' + href + '">' + esc(label) + ' ' + ICONS.right + '</a><div class="gl-items">' + body + '</div></div>';
    const chip = (item) => '<button class="gl-chip" ' + (item.audio ? 'data-audio="' + esc(item.audio) + '"' : 'disabled') + '>' + faChip(item, true) + '</button>';
    const S = { letters: [], verbs: [], words: [], phrases: [], stories: [] };
    const counts = { letters: 0, verbs: 0, words: 0, phrases: 0, stories: 0 };
    const seenPhrase = new Set(), seenVerb = new Set(), placed = new Set();
    const phrases = (list) => list.filter((p) => p && p.fa && !seenPhrase.has(p.fa) && seenPhrase.add(p.fa));

    ch.days.forEach((d) => {
      const D = 'Day ' + d.number + ' · ';
      const wordsAt = d.steps.findIndex((s) => s.type === 'words');
      const newWords = (d.newWordIds || []).map(wordById).filter(Boolean);
      if (newWords.length) {
        newWords.forEach((w) => placed.add(w.id));
        counts.words += newWords.length;
        S.words.push(group(link(d.number, wordsAt < 0 ? undefined : wordsAt), D + d.title.en, newWords.map(chip).join('')));
      }
      d.steps.forEach((s, i) => {
        const at = link(d.number, i);
        if (s.type === 'script' && s.letters) {
          counts.letters += s.letters.length;
          S.letters.push(group(at, D + s.title, '<div class="gl-alpha" dir="rtl">' + s.letters.map((l) =>
            '<a class="gl-letter" href="' + at + '" title="' + esc(l.sound) + '"><span class="alpha' + (LEARNED.has(l.ch) ? ' on' : '') + '" lang="fa">' + l.ch + '</span><span class="gl-lname">' + esc(l.name) + '</span></a>').join('') + '</div>'));
        } else if (s.type === 'verbs' && s.verbs) {
          const fresh = s.verbs.filter((vid) => !seenVerb.has(vid) && seenVerb.add(vid));
          if (!fresh.length) return;
          counts.verbs += fresh.length;
          S.verbs.push(group(at, D + s.title, fresh.map((vid) => {
            const v = state.verbs && state.verbs.verbs[vid];
            if (!v) return '';
            const extra = v.variants.length > 1 ? '<span class="gl-sub">' + v.variants.map((x) => esc(x.label.tr)).join(' · ') + '</span>' : '<span class="gl-sub">stems ' + esc(v.stems.past) + ' / ' + esc(v.stems.present) + '</span>';
            return '<div class="gl-verb">' + chip(v.inf) + extra + '</div>';
          }).join('')));
        } else if (s.type === 'possess') {
          const list = phrases(s.nouns.map((x) => x.short[0]));
          counts.phrases += list.length;
          S.phrases.push(group(at, D + s.title, list.map(chip).join('')));
        } else if (['shadow', 'gossip', 'teach'].includes(s.type)) {
          const list = phrases((s.lines || s.phrases || s.items || []).concat(s.proverb ? [s.proverb] : []));
          if (list.length) { counts.phrases += list.length; S.phrases.push(group(at, D + s.title, list.map(chip).join(''))); }
        } else if (s.type === 'roots' && s.items) {
          counts.stories += s.items.length;
          S.stories.push(group(at, D + s.title, s.items.map((r) => chip(r.word)).join('')));
        } else if (s.type === 'verse' && s.lines) {
          counts.stories += 1;
          S.stories.push(group(at, D + s.title, s.lines.map(chip).join('')));
        }
      });
    });
    const loose = ch.words.filter((w) => w.isNew && !placed.has(w.id));
    if (loose.length) { counts.words += loose.length; S.words.push(group(link(1), 'Also this chapter', loose.map(chip).join(''))); }

    const sec = (key, title, open) => S[key].length ? '<details class="gl-sec gl-' + key + '"' + (open ? ' open' : '') + '><summary>' + title + ' <span class="gl-count">' + counts[key] + '</span></summary>' + S[key].join('') + '</details>' : '';
    let h = '<section class="glance"><div class="glance-head"><h3>This chapter at a glance</h3><p>Tap a word to hear it. Tap a day to go to the lesson.</p></div>';
    h += sec('letters', 'Letters', true) + sec('verbs', 'Verbs', true) + sec('words', 'New words', true) + sec('phrases', 'Phrases', false) + sec('stories', 'Word stories & verse', false);
    return h + '</section>';
  }

  // ─── Day view ───────────────────────────────
  const STEP_LABEL = {
    warmup: 'Warm-up', listen: 'Listen', words: 'Words', verbs: 'Verb lab', ear: 'Ear gym', rule: 'Ear gym', earmix: 'Ear gym',
    script: 'Reading & writing', shadow: 'Speak', check: 'Quiz', notebook: 'Paper', talk: 'Kitchen', teach: 'The girls', story: 'Story',
    gossip: 'Gossip kit', verse: 'Verse', roots: 'Word stories', verbgym: 'Verb lab', secret: 'Reading', massvoice: 'Optional',
    possess: 'Word lab', decode: 'Reading', rhythm: 'Ear gym', speak: 'Speak',
    checkup: 'Checkup', snapshot: 'Recording', roleplay: 'Speak', alpha: 'Alphabet', verbsheet: 'Verb lab', fourways: 'Verb lab', shift: 'Verb lab', saga: 'Story', bingo: 'Gossip kit', games: 'The girls',
  };

  function renderDay() {
    const n = state.ch, ch = state.chapters[n];
    const d = ch && getDay(n, state.day);
    if (!d) return '<div class="main"><div class="empty-state"><h3>Day not found</h3></div></div>';
    let h = '<div class="main"><a href="#chapter/' + n + '" class="back-link">' + ICONS.left + ' ' + esc(chLabel(n)) + ': ' + esc(ch.title.en) + '</a>';
    h += '<header class="day-header"><div class="day-label">Day ' + d.number + '</div><h1>' + esc(d.title.en) + '</h1>' + fa(d.title, { size: 'lg', noEn: true });
    h += '<div class="day-subtitle">' + esc(d.subtitle) + '</div><div class="day-objective">' + esc(d.objective) + '</div>';
    h += '<nav class="step-index">' + d.steps.map((s, i) => '<a href="#chapter/' + n + '/day/' + d.number + '/step/' + i + '" class="' + (isDone(n, d.number, i) ? 'done' : '') + '">' + esc(STEP_LABEL[s.type] || s.type) + '</a>').join('') + '</nav></header>';
    d.steps.forEach((s, i) => {
      const done = isDone(n, d.number, i), key = sk(n, d.number, i);
      h += '<section class="step-block step-' + s.type + (done ? ' step-done' : '') + '" id="step_' + i + '">';
      h += '<div class="step-header"><span class="step-number">' + (done ? ICONS.check : i + 1) + '</span><div><div class="step-kicker">' + esc(STEP_LABEL[s.type] || '') + (s.minutes ? ' · ' + s.minutes + ' min' : '') + '</div><h2 class="step-title">' + esc(s.title) + '</h2></div></div>';
      h += renderStep(s, { ch: n, day: d.number, i, key });
      if (!['check', 'warmup', 'ear', 'rule', 'earmix', 'verbgym', 'massvoice', 'checkup', 'roleplay', 'alpha', 'shift'].includes(s.type)) {
        h += done ? '<div class="done-note">' + ICONS.check + ' Done</div>' : '<button class="btn btn-secondary mark-done" data-act="done" data-step="' + i + '">' + ICONS.check + ' ' + (s.type === 'script' ? 'I’ve learned these letters' : s.type === 'notebook' ? 'Done on paper' : 'Mark done') + '</button>';
      }
      h += '</section>';
    });
    const next = ch.days.find((x) => x.number === d.number + 1);
    h += '<div class="day-nav">' + (d.number > 1 ? '<a href="#chapter/' + n + '/day/' + (d.number - 1) + '" class="btn btn-secondary">' + ICONS.left + ' Day ' + (d.number - 1) + '</a>' : '<span></span>');
    h += next ? '<a href="#chapter/' + n + '/day/' + next.number + '" class="btn btn-primary">Day ' + next.number + ' ' + ICONS.right + '</a>' : '<a href="#chapter/' + n + '" class="btn btn-primary">Back to chapter</a>';
    return h + '</div></div>';
  }

  function renderStep(s, ctx) {
    const R = {
      warmup: stepWarmup, listen: stepListen, story: stepListen, words: stepWords, verbs: stepVerbs, ear: stepEar, rule: stepRule, earmix: stepEarMix,
      script: stepScript, shadow: stepShadow, check: stepCheck, notebook: stepNotebook, talk: (st) => talkCard(st) + '<p class="log-link"><a href="#wordlog">' + ICONS.plus + ' Log words Mass taught you</a></p>',
      teach: stepTeach, gossip: stepGossip, verse: stepVerse, roots: stepRoots, verbgym: stepVerbGym, secret: stepSecret, massvoice: stepMassVoice,
      possess: stepPossess, decode: stepDecode, rhythm: stepRhythm, speak: stepSpeak,
      checkup: stepCheckup, snapshot: stepSnapshot, roleplay: stepRoleplay, alpha: stepAlpha, verbsheet: stepVerbSheet,
      fourways: stepFourWays, shift: stepShift, saga: stepSaga, bingo: stepBingo, games: stepGames,
    };
    return (R[s.type] || (() => ''))(s, ctx);
  }
  const instr = (s) => (s.instruction ? '<p class="step-instruction">' + esc(s.instruction) + '</p>' : '');

  // Warm-up: retrieval of older words, feeding the SRS
  function stepWarmup(s, ctx) {
    if (!GEN[ctx.key]) {
      const ch = state.chapters[ctx.ch];
      let pool;
      if (s.reviewAll) {
        const all = shuffle(chapterWordsUpTo(ctx.ch));
        pool = all.filter((w) => isDue(w.id)).concat(all.filter((w) => !isDue(w.id))).slice(0, s.count || 6);
      } else if (s.chapterOnly) pool = ch.words.filter((w) => w.isNew);
      else {
        const earlier = [];
        ch.days.filter((d) => d.number < ctx.day).forEach((d) => (d.newWordIds || []).forEach((id) => { const w = ch.words.find((x) => x.id === id); if (w) earlier.push(w); }));
        const mango = shuffle(state.words.filter((w) => w.source === 'mango' && w.tr && isDue(w.id) && !/\(|stem/.test(w.english))).slice(0, 40).map(wordItem);
        const seenDue = mango.filter((w) => seen(w.id));
        pool = shuffle(earlier).slice(0, 3).concat(shuffle(seenDue.length >= 3 ? seenDue : mango));
      }
      const items = shuffle(pool).slice(0, s.count || 6);
      const allEn = state.words.map((w) => w.english).concat(ch.words.map((w) => w.en));
      GEN[ctx.key] = items.map((it) => {
        const wrong = shuffle([...new Set(allEn.filter((e) => e && e !== it.en))]).slice(0, 3);
        return { type: 'mc', item: it, prompt: 'What does this mean?', options: [it.en].concat(wrong), answer: 0, srsId: it.id };
      });
    }
    return instr(s) + quizGroup(GEN[ctx.key], ctx);
  }
  function wordItem(w) {
    return { id: w.id, fa: w.persian_spoken || w.persian_written, tr: w.tr || w.spoken_pronunciation, en: w.english, audio: w.audio && w.audio.indexOf('tts') > 0 ? w.audio : undefined, w: w.persian_written !== w.persian_spoken ? w.persian_written : undefined };
  }

  function stepListen(s, ctx) {
    let h = instr(s);
    if (s.audio) h += '<div class="scene-play">' + audioBtn(s.audio, 'xl') + '<div><b>Play the whole scene</b><div class="scene-sub">' + slowBtn(s.audio) + ' or slowly</div></div></div>';
    h += '<div class="dialogue-block">' + s.lines.map((l) => '<div class="dialogue-line ' + (l.speaker || 'narrator').toLowerCase() + '">' + (l.speaker ? '<div class="speaker-label">' + esc(l.speaker) + '</div>' : '') + fa(l, { hideEn: true }) + slowBtn(l.audio) + '</div>').join('') + '</div>';
    if (s.questions) h += '<h3 class="sub-h">Did you follow it?</h3>' + quizGroup(s.questions, ctx, true);
    return h;
  }

  function stepWords(s, ctx) {
    const ch = state.chapters[ctx.ch], d = getDay(ctx.ch, ctx.day);
    const wordById = (id) => ch.words.find((w) => w.id === id);
    let h = instr(s) + '<div class="word-grid">';
    (d.newWordIds || []).map(wordById).filter(Boolean).forEach((w) => {
      h += '<div class="word-card">' + fa(w, { size: 'lg', written: true });
      if (w.root) h += '<div class="word-root"><span class="root-label">Word story</span>' + esc(w.root) + '</div>';
      if (w.example) h += '<div class="word-example">' + fa(w.example, { size: 'sm' }) + '</div>';
      h += '</div>';
    });
    h += '</div>';
    const rev = (d.reviewWordIds || []).map(wordById).filter(Boolean);
    if (rev.length) h += '<h3 class="sub-h">Words you already know, showing up today</h3><div class="chip-row">' + rev.map((w) => '<span class="chip-wrap">' + audioBtn(w.audio, 'sm') + faChip(w, true) + '</span>').join('') + '</div>';
    return h;
  }

  // ─── Verb lab ───────────────────────────────
  function stepVerbs(s, ctx) {
    let h = '<div class="verb-intro">' + s.intro + '</div>';
    h += '<div class="verb-legend"><span class="tp-p">prefix</span> <span class="tp-s">stem</span> <span class="tp-e">ending</span>' +
      '<label class="mini-toggle"><input type="checkbox" data-act="setting" data-key="showWritten"' + (state.settings.showWritten ? ' checked' : '') + '> written forms</label></div>';
    s.verbs.forEach((vid) => { h += '<div class="verb-card" id="verb_' + ctx.key + '_' + vid + '">' + verbCard(vid, ctx.key) + '</div>'; });
    if (s.quiz) h += '<h3 class="sub-h">Quick drill</h3>' + quizGroup(s.quiz, ctx);
    return h;
  }
  function verbCard(vid, key) {
    const v = state.verbs.verbs[vid], ui = VUI[key + vid] || (VUI[key + vid] = { v: 0, neg: false });
    const tabs = taughtVariants(vid, parseFloat(key) || Infinity); // a lesson's key starts with its chapter; the verb sheet shows everything
    const variant = tabs[ui.v];
    let h = '<div class="verb-head">' + fa(v.inf, { size: 'lg', written: true }) + '<div class="verb-stems"><div><span>past stem</span><b>' + esc(v.stems.past) + '</b></div><div><span>present stem</span><b>' + esc(v.stems.present) + '</b></div></div></div>';
    h += '<p class="verb-story">' + esc(v.story) + '</p>';
    if (tabs.length > 1) {
      h += '<div class="verb-tabs">' + tabs.map((x, i) => '<button class="verb-tab' + (i === ui.v ? ' active' : '') + '" data-act="variant" data-key="' + key + '" data-verb="' + vid + '" data-i="' + i + '"><span lang="fa" dir="rtl">' + esc(x.label.fa) + '</span> ' + esc(x.label.tr) + ' <small>' + esc(x.label.en) + '</small></button>').join('') + '</div>';
    }
    h += '<div class="verb-switch"><button class="seg' + (!ui.neg ? ' active' : '') + '" data-act="neg" data-key="' + key + '" data-verb="' + vid + '" data-neg="0">Positive</button><button class="seg' + (ui.neg ? ' active' : '') + '" data-act="neg" data-key="' + key + '" data-verb="' + vid + '" data-neg="1">Negative</button></div>';
    const P = state.verbs.persons;
    const pres = ui.neg ? variant.neg_present : variant.present, past = ui.neg ? variant.neg_past : variant.past;
    // The subjunctive column appears once the course reaches it (Chapter 4)
    const subj = state.chapters[4] && variant.subjunctive && variant.subjunctive.length ? (ui.neg ? variant.neg_subjunctive : variant.subjunctive) : null;
    h += '<table class="conj' + (subj ? ' conj-3' : '') + '"><thead><tr><th></th><th>Present<small>I go · I’m going · I’ll go</small></th><th>Past<small>I went</small></th>' + (subj ? '<th>Subjunctive<small>(that) I go: mikhām beram</small></th>' : '') + '</tr></thead><tbody>';
    P.forEach((p, i) => {
      h += '<tr><th class="conj-person"><span lang="fa" dir="rtl">' + esc(p.fa) + '</span><span class="cp-tr">' + esc(p.tr) + '</span><span class="cp-en">' + esc(p.en) + '</span></th>' + conjCell(pres[i]) + conjCell(past[i]) + (subj ? conjCell(subj[i]) : '') + '</tr>';
    });
    h += '</tbody></table>';
    const imp = variant.imperative;
    if (!imp || !imp.length) return h + '<div class="imp-head">Commands</div><p class="imp-none">' + esc(v.noImp || 'No command form.') + '</p>';
    h += '<div class="imp-head">Commands</div><table class="conj conj-imp"><tbody>';
    h += '<tr><th class="conj-person"><span lang="fa" dir="rtl">تو</span><span class="cp-tr">to</span><span class="cp-en">one person, casual</span></th>' + conjCell(imp[0]) + conjCell(imp[2]) + '</tr>';
    h += '<tr><th class="conj-person"><span lang="fa" dir="rtl">شما</span><span class="cp-tr">shomā</span><span class="cp-en">polite, or a group</span></th>' + conjCell(imp[1]) + conjCell(imp[3]) + '</tr>';
    return h + '</tbody></table>';
  }
  function conjCell(f) {
    let h = '<td class="conj-cell" data-audio="' + esc(f.audio) + '"><span class="cc-fa" lang="fa" dir="rtl">' + esc(f.fa) + '</span><span class="cc-tr">' + trHtml(f) + '</span><span class="cc-en">' + esc(f.en) + '</span>';
    if (state.settings.showWritten && f.w) h += '<span class="cc-w"><span lang="fa" dir="rtl">' + esc(f.w) + '</span> ' + esc(f.wtr || '') + '</span>';
    return h + '</td>';
  }

  function conjQuestion(q) {
    const v = state.verbs.verbs[q.verb], variant = v.variants.find((x) => x.id === q.variant) || v.variants[0];
    const forms = variant[q.tense], target = forms[q.person];
    const pool = forms.filter((f) => f.tr !== target.tr && f.en !== target.en);
    const other = { present: 'past', past: 'present', neg_present: 'present', neg_past: 'past', imperative: 'present', subjunctive: 'present', neg_subjunctive: 'neg_present' }[q.tense];
    const swap = other && variant[other] && variant[other][q.person] && variant[other][q.person].tr !== target.tr ? [variant[other][q.person]] : [];
    const distract = shuffle(swap.concat(shuffle(pool).slice(0, 3))).filter((f, i, a) => a.findIndex((x) => x.tr === f.tr) === i).slice(0, 3);
    const tenseName = { present: 'present', past: 'past', imperative: 'command', neg_present: 'present, negative', neg_past: 'past, negative', subjunctive: 'subjunctive', neg_subjunctive: 'subjunctive, negative' }[q.tense];
    return { type: 'mc', prompt: 'How do you say <b>“' + esc(target.en) + '”</b>?', promptHtml: true, sub: variant.label.tr + ' (' + variant.label.en + ') · ' + tenseName, options: [target].concat(distract), answer: 0, after: target, track: 'verbs:' + v.inf.tr + ' · ' + tenseName };
  }

  // ─── Questions ──────────────────────────────
  let qCounter = 0;
  function quizGroup(questions, ctx, noMark) {
    const keys = [];
    let h = '<div class="quiz">';
    questions.forEach((q0) => {
      const q = q0.type === 'conj' ? conjQuestion(q0) : q0;
      const key = 'q' + (++qCounter);
      keys.push(key);
      if (q.head) h += '<h3 class="sub-h">' + esc(q.head) + '</h3>';
      h += renderQuestion(q, key);
    });
    if (!noMark) GROUPS[ctx.key] = { keys, ch: ctx.ch, day: ctx.day, step: ctx.i, done: ctx.done, redo: ctx.redo };
    h += '<div class="quiz-score" id="score_' + ctx.key + '"></div></div>';
    keys.forEach((k) => { QZ[k].group = noMark ? null : ctx.key; });
    return h;
  }

  function renderQuestion(q, key) {
    const order = q.options ? shuffle(q.options.map((_, i) => i)) : [];
    const rec = { q, answered: false, answer: order.indexOf(q.answer), order };
    QZ[key] = rec;
    let h = '<div class="question" id="' + key + '">';
    if (q.type === 'listen') {
      h += '<div class="q-prompt">Listen. What did you hear?</div><div class="q-audio">' + audioBtn(q.item.audio, 'lg') + slowBtn(q.item.audio) + '</div>';
    } else if (q.type === 'read') {
      h += '<div class="q-prompt">Read it out loud, then pick what it says.</div><div class="q-read" lang="fa" dir="rtl">' + esc(q.item.fa) + '</div>';
    } else if (q.type === 'scene') {
      h += '<div class="q-sub">' + esc(q.from) + '</div><div class="q-audio">' + audioBtn(q.audio, 'lg') + slowBtn(q.audio) + '</div><div class="q-prompt">' + esc(q.prompt) + '</div>';
    } else if (q.type === 'type') {
      rec.answer = -1;
      h += '<div class="q-prompt">' + esc(q.prompt || 'Type what you hear.') + '</div><div class="q-audio">' + audioBtn(q.item.audio, 'lg') + slowBtn(q.item.audio) + '</div>';
      h += '<div class="type-row"><input class="type-input" id="in_' + key + '" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="e.g. bidar"><button class="btn btn-turquoise" data-act="type" data-key="' + key + '">Check</button></div>';
      h += '<div class="q-hint">Spell it however it sounds: a or ā, ee or i. Close counts.</div>';
      return h + '<div class="q-feedback"></div></div>';
    } else if (q.type === 'build') {
      rec.answer = -1;
      rec.picked = [];
      h += '<div class="q-prompt">' + (q.prompt ? esc(q.prompt) : 'Build it in Persian: <b>' + esc(q.en) + '</b>') + '</div><div class="build-answer" dir="rtl" id="ba_' + key + '"><span class="build-placeholder">tap the pieces in order</span></div>';
      h += '<div class="build-tiles" dir="rtl">' + shuffle(q.tiles.map((t, i) => [t, i])).map(([t, i]) => '<button class="tile" data-act="tile" data-key="' + key + '" data-i="' + i + '">' + faChip(t) + '</button>').join('') + '</div>';
      h += '<button class="btn btn-turquoise btn-sm" data-act="build" data-key="' + key + '">Check</button>';
      return h + '<div class="q-feedback"></div></div>';
    } else {
      h += '<div class="q-prompt">' + (q.promptHtml ? q.prompt : esc(q.prompt)) + '</div>';
      if (q.sub) h += '<div class="q-sub">' + esc(q.sub) + '</div>';
      if (q.glyph) h += '<div class="q-read" lang="fa" dir="rtl">' + esc(q.glyph) + '</div>';
      if (q.item) h += '<div class="q-item">' + fa(q.item, { noEn: true }) + '</div>';
    }
    h += '<div class="q-options">' + order.map((oi, pos) => {
      const o = q.options[oi];
      const inner = typeof o === 'string' ? (q.type === 'read' ? '<span class="opt-tr">' + esc(o) + '</span>' : esc(o)) : faChip(o, false);
      return '<button class="q-option" data-act="answer" data-key="' + key + '" data-i="' + pos + '">' + inner + '</button>';
    }).join('') + '</div>';
    return h + '<div class="q-feedback"></div></div>';
  }

  function settle(key, correct, feedbackHtml) {
    const rec = QZ[key];
    if (rec.answered) return;
    rec.answered = true;
    rec.correct = correct;
    const el = document.getElementById(key);
    el.classList.add(correct ? 'is-right' : 'is-wrong');
    const fb = $('.q-feedback', el);
    if (fb) fb.innerHTML = (correct ? '<span class="fb-right">' + ICONS.check + ' Yes.</span> ' : '<span class="fb-wrong">' + ICONS.x + ' Not quite.</span> ') + (feedbackHtml || '');
    if (rec.q.srsId) review(rec.q.srsId, correct ? 2 : 0);
    if (rec.q.track) trackMiss(rec.q.track, correct);
    const g = rec.group && GROUPS[rec.group];
    if (g && g.keys.every((k) => QZ[k].answered)) {
      const right = g.keys.filter((k) => QZ[k].correct).length;
      const sc = document.getElementById('score_' + rec.group);
      if (sc) sc.innerHTML = '<b>' + right + ' / ' + g.keys.length + '</b> ' + (right === g.keys.length ? 'Clean sweep.' : right >= g.keys.length * 0.7 ? 'Solid. Look again at the ones you missed.' : 'These will come back in review. That’s the point.') + ' <button class="btn btn-ghost btn-sm" data-act="redo" data-key="' + rec.group + '">' + ICONS.shuffle + ' Again</button>';
      if (g.ch) markDone(g.ch, g.day, g.step);
      if (g.done) g.done(g.keys.map((k) => QZ[k]));
    }
  }

  function answer(key, pos) {
    const rec = QZ[key];
    if (!rec || rec.answered) return;
    const el = document.getElementById(key);
    const btns = $$('.q-option', el);
    btns.forEach((b, i) => { b.disabled = true; if (i === rec.answer) b.classList.add('correct'); });
    const correct = pos === rec.answer;
    if (!correct) btns[pos].classList.add('incorrect');
    const q = rec.q;
    let fb = '';
    if (q.type === 'listen' || q.type === 'read' || (q.item && q.type === 'mc')) fb = fa(q.item, { size: 'sm' });
    if (q.after) { fb = fa(q.after, { size: 'sm' }); play(q.after.audio); }
    else if (q.type === 'read' || q.type === 'mc' && q.item) play(q.item.audio);
    if (q.explain) fb += '<div class="q-explain">' + esc(q.explain) + '</div>';
    if (q.href) fb += '<a class="text-sm" href="' + esc(q.href) + '">Read it in the lesson</a>';
    settle(key, correct, fb);
  }

  function trNorm(s) {
    return (s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '')
      .replace(/ee/g, 'i').replace(/oo/g, 'u').replace(/ah(?![aeiou])/g, 'a').replace(/eh\b/g, 'e').replace(/q/g, 'gh').replace(/x/g, 'kh')
      .replace(/[^a-z]/g, '').replace(/(.)\1+/g, '$1');
  }
  function lev(a, b) {
    const m = a.length, n = b.length, d = Array.from({ length: m + 1 }, (_, i) => [i].concat(Array(n).fill(0)));
    for (let j = 1; j <= n; j++) d[0][j] = j;
    for (let i = 1; i <= m; i++) for (let j = 1; j <= n; j++) d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
    return d[m][n];
  }
  function checkType(key) {
    const rec = QZ[key];
    if (!rec || rec.answered) return;
    const val = byId('in_' + key).value;
    if (!val.trim()) return;
    const a = trNorm(val), b = trNorm(rec.q.item.tr), dist = lev(a, b);
    const ok = dist <= (b.length > 5 ? 1 : 0);
    play(rec.q.item.audio);
    settle(key, ok, (ok && dist ? 'Close enough. ' : '') + fa(rec.q.item, { size: 'sm' }));
  }

  function tapTile(key, i) {
    const rec = QZ[key];
    if (!rec || rec.answered) return;
    const idx = rec.picked.indexOf(i);
    if (idx >= 0) rec.picked.splice(idx, 1); else rec.picked.push(i);
    const box = byId('ba_' + key);
    box.innerHTML = rec.picked.length ? rec.picked.map((p) => '<button class="tile in" data-act="tile" data-key="' + key + '" data-i="' + p + '">' + faChip(rec.q.tiles[p]) + '</button>').join('') : '<span class="build-placeholder">tap the pieces in order</span>';
    $$('.build-tiles .tile', document.getElementById(key)).forEach((t) => t.classList.toggle('used', rec.picked.includes(+t.dataset.i)));
  }
  function checkBuild(key) {
    const rec = QZ[key];
    if (!rec || rec.answered || !rec.picked.length) return;
    const ok = rec.picked.length === rec.q.tiles.length && rec.picked.every((p, i) => p === i);
    const full = { fa: rec.q.tiles.map((t) => t.fa).join(' '), tr: rec.q.tiles.map((t) => t.tr).join(' '), en: rec.q.en };
    if (rec.q.prompt) { // not a sentence: show the pieces in order
      settle(key, ok, '<div class="chip-row" dir="rtl">' + rec.q.tiles.map((t) => faChip(t)).join('') + '</div>' + (ok ? '' : '<div class="q-explain">' + esc(rec.q.explain || '') + '</div>'));
      return;
    }
    settle(key, ok, fa(full, { size: 'sm', noAudio: true }) + (ok ? '' : '<div class="q-explain">Persian usually puts the verb last.</div>'));
  }

  function redo(groupKey) {
    delete GEN[groupKey];
    const g = GROUPS[groupKey];
    if (g.redo) { g.redo(); return; }
    const sec = $('#step_' + g.step);
    const s = getDay(g.ch, g.day).steps[g.step];
    const body = renderStep(s, { ch: g.ch, day: g.day, i: g.step, key: groupKey });
    const head = $('.step-header', sec).outerHTML;
    sec.innerHTML = head + body;
  }

  // ─── Ear gym ────────────────────────────────
  function stepEar(s, ctx) {
    let h = instr(s) + '<div class="pairs">';
    s.pairs.forEach((p) => {
      h += '<div class="pair"><div class="pair-contrast">' + esc(p.contrast) + '</div><div class="pair-row">';
      [p.a, p.b].forEach((x) => { h += '<div class="pair-side">' + fa(x, { size: 'md' }) + '<div class="voices">' + audioBtn(x.audio, 'sm') + '<small>voice 1</small>' + audioBtn(x.audio2, 'sm') + '<small>voice 2</small></div></div>'; });
      h += '</div></div>';
    });
    h += '</div>';
    return h + roundsBox(ctx, s.rounds || 6, 'Test your ear');
  }
  function stepRule(s, ctx) {
    let h = instr(s);
    s.rules.forEach((r) => {
      h += '<div class="rule-card"><div class="rule-name">' + esc(r.name) + '</div><p>' + esc(r.text) + '</p><div class="rule-rows">';
      r.examples.forEach(([w, sp]) => { h += '<div class="rule-row"><div class="rule-w"><span class="rule-tag">written</span>' + fa(w, { size: 'sm' }) + '</div><span class="rule-arrow">→</span><div class="rule-s"><span class="rule-tag spoken">Mass says</span>' + fa(sp, { size: 'sm' }) + '</div></div>'; });
      h += '</div></div>';
    });
    return h + roundsBox(ctx, s.rounds || 6, 'Written or spoken?');
  }
  function stepEarMix(s, ctx) { return instr(s) + roundsBox(ctx, s.rounds || 10, 'Mixed pairs'); }
  function roundsBox(ctx, n, label) {
    return '<div class="rounds" id="rounds_' + ctx.key + '"><button class="btn btn-coral" data-act="round-start" data-key="' + ctx.key + '">' + ICONS.play + ' ' + esc(label) + ' (' + n + ' rounds)</button></div>';
  }
  function roundItems(key) {
    const [c, d, i] = key.split('_').map(Number);
    const s = getDay(c, d).steps[i];
    if (s.type === 'ear') return s.pairs.map((p) => ({ kind: 'pair', p }));
    if (s.type === 'rule') return [].concat(...s.rules.map((r) => r.examples.map(([w, sp]) => ({ kind: 'rule', w, sp }))));
    const all = [];
    // A review mixes the pairs from every chapter before it
    const from = state.chapters[c].review ? Object.values(state.chapters).filter((x) => x.number < c) : [state.chapters[c]];
    from.forEach((x) => x.days.forEach((dd) => dd.steps.forEach((st) => { if (st.type === 'ear') st.pairs.forEach((p) => all.push({ kind: 'pair', p })); })));
    return all;
  }
  function roundStart(key) {
    const [c, d, i] = key.split('_').map(Number);
    const s = getDay(c, d).steps[i];
    ROUNDS[key] = { n: s.rounds || 6, k: 0, right: 0, items: roundItems(key) };
    roundNext(key);
  }
  function roundNext(key) {
    const R = ROUNDS[key];
    const box = byId('rounds_' + key);
    if (R.k >= R.n) {
      box.innerHTML = '<div class="round-done"><b>' + R.right + ' / ' + R.n + '</b> ' + (R.right === R.n ? 'Your ear is getting it.' : 'Run it again tomorrow. Ears train slowly, then suddenly.') + ' <button class="btn btn-ghost btn-sm" data-act="round-start" data-key="' + key + '">' + ICONS.shuffle + ' Again</button></div>';
      const [c, d, i] = key.split('_').map(Number);
      markDone(c, d, i);
      return;
    }
    const it = pickWeak(R.items, (x) => (x.kind === 'pair' ? pairTrack(x.p) : ''));
    let h = '<div class="round-count">Round ' + (R.k + 1) + ' of ' + R.n + '</div>';
    if (it.kind === 'pair') {
      const which = Math.random() < 0.5 ? 'a' : 'b', x = it.p[which];
      R.cur = { answer: which, audio: Math.random() < 0.5 ? x.audio : (x.audio2 || x.audio), track: pairTrack(it.p) };
      h += '<div class="round-play">' + audioBtn(R.cur.audio, 'xl') + '<span>Which word did you hear?</span></div><div class="round-opts">';
      ['a', 'b'].forEach((w) => { h += '<button class="q-option" data-act="round-answer" data-key="' + key + '" data-v="' + w + '">' + faChip(it.p[w], true) + '</button>'; });
    } else {
      const which = Math.random() < 0.5 ? 'w' : 'sp';
      R.cur = { answer: which, audio: it[which].audio, item: it };
      h += '<div class="round-play">' + audioBtn(R.cur.audio, 'xl') + '<span>Written form, or how Mass says it?</span></div><div class="round-opts">';
      h += '<button class="q-option" data-act="round-answer" data-key="' + key + '" data-v="w">Written<br><small>' + esc(it.w.tr) + '</small></button>';
      h += '<button class="q-option" data-act="round-answer" data-key="' + key + '" data-v="sp">Mass says<br><small>' + esc(it.sp.tr) + '</small></button>';
    }
    box.innerHTML = h + '</div><div class="q-feedback"></div>';
    play(R.cur.audio);
  }
  function roundAnswer(key, v) {
    const R = ROUNDS[key];
    if (!R || R.cur.done) return;
    R.cur.done = true;
    const ok = v === R.cur.answer;
    if (ok) R.right++;
    if (R.cur.track) trackMiss(R.cur.track, ok);
    R.k++;
    const box = byId('rounds_' + key);
    $$('.q-option', box).forEach((b) => { b.disabled = true; if (b.dataset.v === R.cur.answer) b.classList.add('correct'); else if (b.dataset.v === v) b.classList.add('incorrect'); });
    $('.q-feedback', box).innerHTML = (ok ? '<span class="fb-right">' + ICONS.check + ' Yes.</span>' : '<span class="fb-wrong">' + ICONS.x + ' Listen again.</span> ' + audioBtn(R.cur.audio, 'sm')) + ' <button class="btn btn-primary btn-sm" data-act="round-next" data-key="' + key + '">Next ' + ICONS.right + '</button>';
  }

  // ─── Reading & writing ─────────────────────
  function stepScript(s, ctx) {
    let h = '<p class="step-instruction">' + esc(s.intro) + '</p><div class="letter-grid">';
    s.letters.forEach((l) => {
      h += '<div class="letter-card"><div class="letter-top"><div class="letter-big" lang="fa">' + l.ch + '</div><div><div class="letter-sound">' + esc(l.sound) + '</div><div class="letter-name">' + esc(l.name) + '</div>' + (l.connects ? '' : '<div class="letter-nojoin">never joins forward</div>') + '</div></div>';
      h += '<div class="letter-forms" dir="rtl">' + ['isolated', 'initial', 'medial', 'final'].filter((k) => l.forms[k]).map((k) => '<div class="lf"><span class="lf-g" lang="fa">' + esc(l.forms[k]) + '</span><span class="lf-l">' + { isolated: 'alone', initial: 'start', medial: 'middle', final: 'end' }[k] + '</span></div>').join('') + '</div>';
      h += '<p class="letter-tip">' + esc(l.tip) + '</p>';
      if (l.examples.length) h += '<div class="letter-ex">' + l.examples.map((e) => fa(e, { size: 'sm', keepTr: true })).join('') + '</div>';
      h += '</div>';
    });
    h += '</div>';
    if (s.aside) h += '<div class="aside">' + esc(s.aside) + '</div>';
    if (s.readIt) h += '<h3 class="sub-h">Read it</h3>' + quizGroup(s.readIt, ctx, true);
    h += '<div class="print-row"><a class="btn btn-secondary" href="#print/' + ctx.ch + '/' + ctx.day + '" target="_blank">' + ICONS.print + ' Print a tracing sheet</a></div>';
    return h;
  }

  function stepSecret(s) {
    return instr(s) + '<div class="secret-grid">' + s.items.map((it) => '<div class="secret" data-act="secret"><div class="secret-fa" lang="fa" dir="rtl">' + esc(it.fa) + '</div><div class="secret-reveal">' + fa(it, { size: 'sm', keepTr: true }) + '</div><div class="secret-hint">tap to check</div></div>').join('') + '</div>';
  }

  // ─── Speaking ───────────────────────────────
  function stepShadow(s, ctx) {
    const canRec = !!(navigator.mediaDevices && window.MediaRecorder);
    let h = instr(s) + '<div class="shadow-list">';
    s.lines.forEach((l, j) => {
      const key = ctx.key + '_' + j;
      h += '<div class="shadow-line">' + fa(l) + '<div class="shadow-ctrl">' + slowBtn(l.audio);
      if (canRec) h += '<button class="rec-btn" data-act="rec" data-key="' + key + '">' + ICONS.mic + ' Record</button><span class="rec-mine" id="mine_' + key + '">' + (RECS[key] ? '<button class="btn btn-ghost btn-sm" data-act="mine" data-key="' + key + '">' + ICONS.play + ' Mine</button>' : '') + '</span>';
      h += '</div></div>';
    });
    return h + '</div>' + (canRec ? '' : '<p class="text-sm text-muted">Recording isn’t available in this browser. Shadow out loud anyway.</p>');
  }
  let recorder = null;
  // One recorder for the whole app. The button toggles; `done` gets the finished blob.
  async function record(btn, done) {
    if (recorder && recorder.state === 'recording') { recorder.stop(); return; }
    const idle = btn.innerHTML;
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const chunks = [], rec = new MediaRecorder(stream);
      recorder = rec;
      rec.ondataavailable = (e) => chunks.push(e.data);
      rec.onstop = () => {
        stream.getTracks().forEach((t) => t.stop());
        btn.classList.remove('recording');
        btn.innerHTML = idle;
        done(new Blob(chunks, { type: rec.mimeType }));
      };
      play(null); // don't record the app talking
      rec.start();
      btn.classList.add('recording');
      btn.innerHTML = ICONS.stop + ' Stop';
      return true;
    } catch (e) { toast('Microphone not available'); }
  }
  function toggleRec(key, btn) {
    record(btn, (blob) => {
      if (RECS[key]) URL.revokeObjectURL(RECS[key]);
      RECS[key] = URL.createObjectURL(blob);
      const box = byId('mine_' + key);
      if (!box) return; // left the page mid-recording
      box.innerHTML = '<button class="btn btn-ghost btn-sm" data-act="mine" data-key="' + key + '">' + ICONS.play + ' Mine</button>';
      play(RECS[key]);
    });
  }

  // Unscripted: a prompt, a countdown, and your own voice back. Recordings stay in memory only.
  const TAKES = {};
  let talking = null; // the countdown that's running: { key, timer, btn, idle }
  const clock = (n) => Math.floor(n / 60) + ':' + String(n % 60).padStart(2, '0');
  const takeBtns = (key) => (TAKES[key] || []).map((k, i) => '<button class="btn btn-ghost btn-sm" data-act="mine" data-key="' + k + '">' + ICONS.play + ' Take ' + (i + 1) + '</button>').join('');
  function stepSpeak(s, ctx) {
    const canRec = !!(navigator.mediaDevices && window.MediaRecorder);
    let h = instr(s) + '<div class="talkbox"><div class="talk-prompt">' + esc(s.prompt) + '</div>';
    h += '<ul class="talk-ideas">' + s.ideas.map((x) => '<li>' + esc(x) + '</li>').join('') + '</ul>';
    h += '<div class="conv-label">Ways to start</div><div class="chip-row">' + s.starters.map((x) => faChip(x, true)).join('') + '</div>';
    h += '<div class="talk-go"><button class="rec-btn" data-act="speak" data-key="' + ctx.key + '" data-sec="' + s.seconds + '">' + (canRec ? ICONS.mic + ' Record' : ICONS.play + ' Start the clock') + '</button>';
    h += '<span class="talk-clock" id="clock_' + ctx.key + '">' + clock(s.seconds) + '</span><span class="rec-mine" id="takes_' + ctx.key + '">' + takeBtns(ctx.key) + '</span>';
    h += '<div class="talk-bar"><div id="bar_' + ctx.key + '"></div></div></div>';
    h += '<details class="talk-sample"><summary>One way to say it (after you’ve tried)</summary><div class="shadow-list">' + s.sample.map((l) => '<div class="shadow-line">' + fa(l) + slowBtn(l.audio) + '</div>').join('') + '</div></details></div>';
    h += '<div class="conv-label">How did it go?</div><ul class="tasks">' + s.check.map((t, j) => {
      const k = 'sp_' + ctx.key + '_' + j;
      return '<li><label><input type="checkbox" data-act="task" data-k="' + k + '"' + (state.progress[k] ? ' checked' : '') + '><span>' + esc(t) + '</span></label></li>';
    }).join('') + '</ul>';
    return h;
  }
  function stopClock() {
    if (!talking) return;
    clearInterval(talking.timer);
    if (talking.idle) { talking.btn.classList.remove('recording'); talking.btn.innerHTML = talking.idle; }
    talking = null;
  }
  async function speak(key, btn) {
    if (recorder && recorder.state === 'recording') { recorder.stop(); return; }
    if (talking) { const same = talking.key === key; stopClock(); if (same) return; }
    const total = +btn.dataset.sec, idle = btn.innerHTML;
    const recording = navigator.mediaDevices && window.MediaRecorder && await record(btn, (blob) => {
      stopClock();
      const list = TAKES[key] || (TAKES[key] = []), k = key + '_take' + (list.length + 1);
      RECS[k] = URL.createObjectURL(blob);
      list.push(k);
      const box = byId('takes_' + key);
      if (box) box.innerHTML = takeBtns(key);
    });
    if (!recording) { play(null); btn.classList.add('recording'); btn.innerHTML = ICONS.stop + ' Stop'; } // no microphone: the clock still runs
    const t0 = Date.now();
    talking = { key, btn, idle: recording ? '' : idle, timer: setInterval(() => {
      const box = byId('clock_' + key);
      if (!box) { stopClock(); return; } // left the page
      const left = Math.max(0, total - Math.floor((Date.now() - t0) / 1000));
      box.textContent = left ? clock(left) : 'Time! Finish your sentence.';
      byId('bar_' + key).style.width = Math.min(100, (Date.now() - t0) / total / 10) + '%';
    }, 200) };
  }

  // ─── Whose? (possession) ────────────────────
  const OWNER_EN = ['my', 'your', 'his / her', 'our', 'your (polite or plural)', 'their'];
  function stepPossess(s, ctx) {
    let h = '<div class="verb-intro">' + s.intro + '</div>';
    h += '<div class="verb-legend"><span class="tp-e">what changes</span><label class="mini-toggle"><input type="checkbox" data-act="setting" data-key="showWritten"' + (state.settings.showWritten ? ' checked' : '') + '> written forms</label></div>';
    h += '<div class="verb-card" id="noun_' + ctx.key + '">' + nounCard(s, ctx.key) + '</div>';
    return h + '<h3 class="sub-h">Quick drill</h3>' + quizGroup(s.quiz, ctx);
  }
  function nounCard(s, key) {
    const at = VUI['noun' + key] || 0, x = s.nouns[at];
    let h = '<div class="verb-tabs">' + s.nouns.map((n, i) => '<button class="verb-tab' + (i === at ? ' active' : '') + '" data-act="noun" data-key="' + key + '" data-i="' + i + '"><span lang="fa" dir="rtl">' + esc(n.label.fa) + '</span> ' + esc(n.label.tr) + ' <small>' + esc(n.label.en) + '</small></button>').join('') + '</div>';
    h += '<p class="verb-story">' + esc(x.note) + '</p><table class="conj conj-own"><thead><tr><th></th><th>With an ending<small>what people say</small></th><th>With the ezafe<small>to point: MY mom, not yours</small></th></tr></thead><tbody>';
    state.verbs.persons.forEach((p, i) => {
      h += '<tr><th class="conj-person"><span lang="fa" dir="rtl">' + esc(p.fa) + '</span><span class="cp-tr">' + esc(p.tr) + '</span><span class="cp-en">' + OWNER_EN[i] + '</span></th>' + conjCell(x.short[i]) + conjCell(x.long[i]) + '</tr>';
    });
    return h + '</tbody></table>';
  }

  // ─── Decoding: words with no vowels showing ─
  function stepDecode(s, ctx) {
    let h = '<p class="step-instruction">' + esc(s.intro) + '</p><div class="secret-grid decode-grid">';
    h += s.cards.map((c) => '<div class="secret" data-act="secret"><div class="secret-fa" lang="fa" dir="rtl">' + esc(c.fa) + '</div><div class="decode-see">' + esc(c.see) + '</div><div class="secret-reveal">' + c.items.map((it) => fa(it, { size: 'sm', keepTr: true })).join('') + (c.note ? '<p class="decode-note">' + esc(c.note) + '</p>' : '') + '</div><div class="secret-hint">say it, then tap</div></div>').join('') + '</div>';
    h += '<h3 class="sub-h">Read it</h3>' + quizGroup(s.questions, ctx);
    return h + '<div class="aside">' + esc(s.aside) + '</div>';
  }

  // ─── Rhythm: a line of verse as long and short beats ─
  const beats = (feet) => '<div class="beats">' + feet.map((f) => '<span class="foot">' + f.map(([t, long]) => '<span class="beat' + (long ? ' long' : '') + '">' + esc(t) + '</span>').join('') + '</span>').join('') + '</div>';
  function stepRhythm(s, ctx) {
    let h = '<p class="step-instruction">' + esc(s.intro) + '</p>';
    h += '<div class="rhythm-line"><div class="conv-label">The pattern</div>' + beats(s.pattern) + '<button class="btn btn-secondary btn-sm" data-act="beat">Tap it out</button></div>';
    h += s.lines.map((l) => '<div class="rhythm-line"><div class="rhythm-verse">' + fa(l) + slowBtn(l.audio) + '</div>' + beats(l.feet) + '<button class="btn btn-ghost btn-sm" data-act="beat">Just the beat</button></div>').join('');
    return h + '<p class="aside">' + esc(s.note) + '</p>' + quizGroup(s.quiz, ctx);
  }
  let beatCtx = null, beatRun = 0;
  // Drums out one row of blocks: a low, long note for long syllables and a high tick for short ones.
  function playBeat(btn) {
    const blocks = $$('.beat', btn.closest('.rhythm-line')), run = ++beatRun, unit = 0.24;
    play(null);
    beatCtx = beatCtx || new (window.AudioContext || window.webkitAudioContext)();
    beatCtx.resume();
    $$('.beat.on').forEach((b) => b.classList.remove('on'));
    let t = 0.1;
    blocks.forEach((b) => {
      const long = b.classList.contains('long'), len = (long ? 2 : 1) * unit;
      setTimeout(() => {
        if (run !== beatRun || !b.isConnected) return;
        const o = beatCtx.createOscillator(), g = beatCtx.createGain(), now = beatCtx.currentTime;
        o.frequency.value = long ? 220 : 440;
        g.gain.setValueAtTime(0.25, now);
        g.gain.exponentialRampToValueAtTime(0.001, now + len * 0.9);
        o.connect(g);
        g.connect(beatCtx.destination);
        o.start(now);
        o.stop(now + len);
        b.classList.add('on');
        setTimeout(() => b.classList.remove('on'), len * 900);
      }, t * 1000);
      t += len;
    });
  }

  // ─── Quiz / check ──────────────────────────
  function stepCheck(s, ctx) { return quizGroup(s.questions, ctx); }
  function stepVerbGym(s, ctx) {
    if (!GEN[ctx.key]) {
      const qs = [];
      const vids = (s.verbs || verbsTaught(ctx.ch)).filter((id) => state.verbs.verbs[id]);
      for (let k = 0; k < (s.count || 12); k++) {
        const vid = pickVerb(vids), variant = pick(taughtVariants(vid, ctx.ch));
        const subj = ctx.ch >= 4 && variant.subjunctive && variant.subjunctive.length ? ['subjunctive', 'subjunctive', 'neg_subjunctive'] : [];
        const tense = pick(['present', 'past', 'neg_present', 'neg_past'].concat(variant.imperative.length ? ['imperative'] : [], subj));
        qs.push({ type: 'conj', verb: vid, variant: variant.id, tense, person: Math.floor(Math.random() * (tense === 'imperative' ? 4 : 6)) });
      }
      GEN[ctx.key] = qs;
    }
    return instr(s) + quizGroup(GEN[ctx.key], ctx);
  }

  // A verb's tabs as of chapter n: some compounds, and dāshtan's subjunctive, come later than the verb itself.
  function taughtVariants(vid, n) {
    const v = state.verbs.verbs[vid], list = v.variants.filter((x) => !x.from || x.from <= n);
    return v.subjFrom > n ? list.map((x) => Object.assign({}, x, { subjunctive: [], neg_subjunctive: [] })) : list;
  }

  // Verbs from every verb lab up to and including chapter n, in the order they were taught.
  function verbsTaught(n) {
    const out = [];
    Object.keys(state.chapters).map(Number).filter((c) => c <= n).sort((a, b) => a - b).forEach((c) =>
      state.chapters[c].days.forEach((d) => d.steps.forEach((st) => { if (st.type === 'verbs') st.verbs.forEach((id) => { if (!out.includes(id)) out.push(id); }); })));
    return out;
  }

  // ─── Paper ──────────────────────────────────
  function stepNotebook(s, ctx) {
    let h = '<p class="step-instruction">Pen and paper. Writing by hand is how letters stick: people who learn new letters by hand recognize them better weeks later.</p><ol class="tasks">';
    s.tasks.forEach((t, j) => {
      const k = 'nb_' + ctx.key + '_' + j, on = !!state.progress[k];
      h += '<li><label><input type="checkbox" data-act="task" data-k="' + k + '"' + (on ? ' checked' : '') + '><span>' + esc(t) + '</span></label></li>';
    });
    h += '</ol>';
    if (s.print) h += '<div class="print-row"><a class="btn btn-secondary" href="#print/' + ctx.ch + '/' + ctx.day + '" target="_blank">' + ICONS.print + ' Print today’s tracing sheet</a>' + (state.chapters[ctx.ch].review ? '' : '<a class="btn btn-ghost" href="#labels/' + ctx.ch + '" target="_blank">' + ICONS.print + ' Kitchen labels</a>') + '</div>';
    return h;
  }

  // ─── Home & heart ───────────────────────────
  function talkCard(c) {
    let h = '<div class="conv-card">' + (c.day ? '<div class="conv-card-day">' + esc(c.day) + '</div>' : '') + '<h3>' + esc(c.topic) + '</h3>';
    h += '<div class="conv-label">Open with</div>' + c.openers.map((o) => '<div class="conv-opener">' + fa(o, { size: 'sm' }) + '</div>').join('');
    h += '<div class="conv-label">Try to use</div><div class="chip-row">' + c.practice.map((p) => faChip(p)).join('') + '</div>';
    h += '<div class="conv-mass-note"><div class="conv-mass-label">For Mass</div>' + esc(c.massNote) + '</div></div>';
    return h;
  }
  function stepTeach(s) {
    return '<p class="step-instruction">' + esc(s.game) + '</p><div class="teach-grid">' + s.items.map((it) => '<div class="teach-card">' + fa(it) + '</div>').join('') + '</div>';
  }
  function stepGossip(s) {
    let h = '<p class="step-instruction">' + esc(s.intro) + '</p><div class="gossip-list">' + s.phrases.map((p) => '<div class="gossip">' + fa(p) + slowBtn(p.audio) + '</div>').join('') + '</div>';
    h += '<div class="proverb"><div class="conv-label">A proverb for the occasion</div>' + fa(s.proverb) + '</div>';
    return h + '<p class="aside">' + esc(s.tip) + '</p>';
  }
  function stepVerse(s) {
    let h = '<div class="verse"><div class="verse-poet">' + esc(s.poet) + '</div>' + s.lines.map((l) => fa(l, { size: 'lg', cls: 'verse-line' }) + slowBtn(l.audio)).join('') + '</div>';
    h += '<div class="conv-label">Word by word, right to left</div><div class="chip-row" dir="rtl">' + s.gloss.map((g) => faChip(g, true)).join('') + '</div>';
    return h + '<p class="aside">' + esc(s.note) + '</p>';
  }
  function stepRoots(s) {
    let h = s.intro ? '<p class="step-instruction">' + esc(s.intro) + '</p>' : '';
    return h + '<div class="roots">' + s.items.map((r) => '<div class="root">' + '<div class="root-eq" dir="rtl">' + r.parts.map((p) => faChip(p, true)).join('<span class="plus">+</span>') + '<span class="plus">=</span>' + faChip(r.word, true) + audioBtn(r.word.audio, 'sm') + '</div><p>' + esc(r.story) + '</p></div>').join('') + '</div>';
  }
  function stepMassVoice(s) {
    return instr(s) + '<ol class="massvoice">' + s.items.map((it) => '<li>' + fa(it, { size: 'sm' }) + '</li>').join('') + '</ol>';
  }

  // ─── Print: tracing sheet ──────────────────
  function renderPrint() {
    const ch = state.chapters[state.printCh], d = ch && getDay(state.printCh, state.printDay);
    if (!d) return '<div class="sheet">Not found</div>';
    const alpha = d.steps.find((s) => s.type === 'alpha');
    if (alpha && alpha.letters.length > 10) return renderAlphaTest(d);
    const script = alpha ? { letters: alpha.letters.map(refLetter).map((l) => Object.assign({ examples: [l.word] }, l)) } : d.steps.find((s) => s.type === 'script');
    const letters = script ? script.letters : [];
    let words = [];
    if (script) words = (script.readIt || []).map((q) => q.item).concat(...letters.map((l) => l.examples));
    else {
      const sec = d.steps.find((s) => s.type === 'secret'), dec = d.steps.find((s) => s.type === 'decode'), verse = d.steps.find((s) => s.type === 'verse');
      if (dec) words = dec.cards.map((c) => (c.items.length > 1 ? { fa: c.fa, tr: c.note } : { fa: c.fa, tr: c.items[0].tr, en: c.items[0].en })).concat(dec.questions.map((q) => q.item));
      else words = sec ? sec.items : verse && !ch.letters.length ? verse.lines : [];
    }
    words = words.filter((w, i, a) => a.findIndex((x) => x.fa === w.fa) === i);
    const verbStep = d.steps.find((s) => s.type === 'verbs');
    let h = '<div class="sheet-bar"><button class="btn btn-primary" onclick="window.print()">' + ICONS.print + ' Print</button><a href="#chapter/' + state.printCh + '/day/' + state.printDay + '" class="btn btn-ghost">Back to the lesson</a></div>';
    h += '<div class="sheet"><div class="sheet-head"><div><b>Farsi with Mass</b> · ' + esc(chLabel(state.printCh)) + ', Day ' + d.number + ' · ' + esc(d.title.en) + '</div><div>Date ________</div></div>';
    if (!letters.length) {
      const all = [];
      ch.days.forEach((dd) => dd.steps.forEach((s) => { if (s.type === 'script') all.push(...s.letters); }));
      if (all.length) h += '<h2>Write every letter from memory, in every shape</h2><p class="sheet-note">Then check against the key at the bottom of the page.</p>';
      all.forEach(() => { h += '<div class="trace-row blank"></div>'; });
      if (all.length) h += '<p class="sheet-key" dir="rtl" lang="fa">' + all.map((l) => l.ch).join('  ') + '</p>';
    }
    letters.forEach((l) => {
      h += '<div class="sheet-letter"><div class="sl-model"><span class="sl-big" lang="fa">' + l.ch + '</span><span>' + esc(l.name) + '<br><small>' + esc(l.sound.split(',')[0]) + '</small></span></div>';
      h += '<div class="trace-row" dir="rtl" lang="fa">' + Array(7).fill('<span class="trace">' + l.ch + '</span>').join('') + '</div>';
      const forms = ['isolated', 'initial', 'medial', 'final'].filter((k) => l.forms[k]).map((k) => l.forms[k]);
      h += '<div class="trace-row small" dir="rtl" lang="fa">' + [].concat(forms, forms).map((f) => '<span class="trace">' + f + '</span>').join('') + '</div>';
      h += '<div class="trace-row blank"></div></div>';
    });
    if (words.length) {
      h += '<h2>Words</h2><div class="sheet-words">' + words.map((w) => '<div class="sw"><div class="trace-word" lang="fa" dir="rtl">' + esc(w.fa) + '</div><div class="sw-tr">' + esc(w.tr) + (w.en ? ' · ' + esc(w.en) : '') + '</div><div class="sw-line"></div><div class="sw-line"></div></div>').join('') + '</div>';
    }
    const own = d.steps.find((s) => s.type === 'possess');
    if (own) {
      h += '<h2>From memory: whose? In phonetics</h2><table class="sheet-verb"><tr><th></th>' + own.nouns.map((x) => '<th>' + esc(x.label.tr) + ' <small>' + esc(x.label.en) + '</small></th>').join('') + '</tr>';
      OWNER_EN.forEach((o) => { h += '<tr><td>' + o + '</td>' + '<td></td>'.repeat(own.nouns.length) + '</tr>'; });
      h += '</table><p class="sheet-key">Key: ' + own.nouns.map((x) => x.short.map((f) => esc(f.tr)).join(', ')).join(' / ') + '</p>';
    }
    if (verbStep) {
      const v = state.verbs.verbs[verbStep.verbs[0]], variant = v.variants[0];
      h += '<h2>From memory: ' + esc(variant.label.tr) + ' (' + esc(variant.label.en) + '), in phonetics</h2><table class="sheet-verb"><tr><th></th><th>present</th><th>past</th></tr>';
      state.verbs.persons.forEach((p, i) => { h += '<tr><td>' + esc(p.tr) + ' <small>' + esc(p.en) + '</small></td><td></td><td></td></tr>'; });
      h += '</table><p class="sheet-key">Key: ' + variant.present.map((f) => esc(f.tr)).join(', ') + ' / ' + variant.past.map((f) => esc(f.tr)).join(', ') + '</p>';
    }
    return h + '</div>';
  }

  function renderLabels() {
    const ch = state.chapters[state.printCh];
    if (!ch) return '';
    let h = '<div class="sheet-bar"><button class="btn btn-primary" onclick="window.print()">' + ICONS.print + ' Print</button><a href="#chapter/' + state.printCh + '" class="btn btn-ghost">Back</a><span class="text-sm text-muted">Cut along the dashes and tape them up around the house.</span></div>';
    h += '<div class="labels">' + ch.labels.map((l) => '<div class="label' + (/!|…/.test(l.fa) ? ' cmd' : '') + '"><div class="label-fa" lang="fa" dir="rtl">' + esc(l.fa) + '</div><div class="label-tr">' + esc(l.tr) + '</div><div class="label-en">' + esc(l.en) + '</div></div>').join('') + '</div>';
    return h;
  }

  // ─── Yalda night ────────────────────────────
  function yaldaCard() {
    const y = state.yalda;
    if (!y) return '';
    const now = new Date(), today = now.getFullYear() + '-' + String(now.getMonth() + 1).padStart(2, '0') + '-' + String(now.getDate()).padStart(2, '0');
    if (today < y.show.from || today > y.show.to) return '';
    return '<a class="yalda-card" href="#yalda"><div class="today-kicker">' + esc(y.when) + '</div><div class="today-title">' + esc(y.title.en) + '</div>' +
      '<div class="today-fa"><span lang="fa" dir="rtl">' + esc(y.title.fa) + '</span> <span class="today-tr">' + esc(y.title.tr) + '</span></div>' +
      '<div class="today-sub">A poem to read aloud, six fortunes to draw, and riddles for the girls</div></a>';
  }
  function phraseList(items) {
    return '<div class="gossip-list yalda-list">' + items.map((p) => '<div class="gossip">' + fa(p) + slowBtn(p.audio) + '</div>').join('') + '</div>';
  }
  function glossChips(gloss) {
    return '<div class="conv-label">Word by word, right to left</div><div class="chip-row" dir="rtl">' + gloss.map((x) => faChip(x, true)).join('') + '</div>';
  }
  function falHtml() {
    const f = state.fal.current;
    const btn = '<button class="btn btn-coral" data-act="fal">' + (f ? 'Draw another' : 'Draw a fāl') + '</button>';
    if (!f) return '<div class="fal-closed"><p>Wish made?</p>' + btn + '</div>';
    return '<div class="verse"><div class="verse-poet">' + esc(f.name) + ' · Hafez, ghazal ' + f.number + '</div>' + f.lines.map((l) => fa(l, { size: 'lg', cls: 'verse-line', keepTr: true })).join('') +
      '<div class="fal-all">' + audioBtn(f.audio) + '<span>Hear it all</span>' + slowBtn(f.audio) + '</div></div>' +
      '<p class="aside">' + esc(f.answer) + '</p>' + glossChips(f.gloss) + btn;
  }
  // Deal from a shuffled deck, so nobody gets a repeat until all six have been drawn.
  function drawFal() {
    if (!state.fal.deck.length) {
      state.fal.deck = shuffle(state.yalda.fals);
      if (state.fal.deck[0] === state.fal.current) state.fal.deck.push(state.fal.deck.shift());
    }
    state.fal.current = state.fal.deck.shift();
    $('#fal').innerHTML = falHtml();
    $('#fal').scrollIntoView({ block: 'start', behavior: 'smooth' });
  }
  function renderYalda() {
    const y = state.yalda, poem = y.fals[0];
    const printBtn = '<a class="btn btn-secondary" href="#yalda/print" target="_blank">' + ICONS.print + ' Print the table page and fāl cards</a>';
    const part = (title, body) => '<section class="panel"><h2>' + title + '</h2>' + body + '</section>';
    let h = '<div class="main"><a href="#dashboard" class="back-link">' + ICONS.left + ' Home</a>';
    h += '<header class="chapter-head"><div class="chapter-number">' + esc(y.when) + '</div><h1>' + esc(y.title.en) + '</h1>' + fa(y.title, { noEn: true }) + '<p class="chapter-theme">' + esc(y.intro) + '</p></header>';
    h += part('Get ready', '<ol class="tasks">' + y.prep.map((t, i) => '<li><label><input type="checkbox" data-act="task" data-k="yalda_' + i + '"' + (state.progress['yalda_' + i] ? ' checked' : '') + '><span>' + esc(t) + '</span></label></li>').join('') + '</ol><div class="print-row">' + printBtn + '</div>');
    h += part('1. The poem to learn', '<p class="step-instruction">' + esc(poem.name) + ', by Hafez (ghazal ' + poem.number + '). Play each line, read it along with the voice, then record yourself and compare.</p>' +
      '<div class="fal-all">' + audioBtn(poem.audio) + '<span>Hear the whole poem</span>' + slowBtn(poem.audio) + '</div>' + stepShadow({ lines: poem.lines }, { key: 'yalda' }) + glossChips(poem.gloss) + '<p class="aside">' + esc(y.poemNote) + '</p>');
    h += part('2. Fāl-e Hafez: ask him something', '<ol class="fal-steps">' + y.steps.map((t) => '<li>' + esc(t) + '</li>').join('') + '</ol><p class="text-sm text-muted">' + esc(y.limit) + '</p><div id="fal">' + falHtml() + '</div>');
    h += part('3. Things to say', '<div class="conv-label">At the table</div>' + phraseList(y.table) + '<div class="conv-label">For the fāl</div>' + phraseList(y.asking));
    h += part('4. Riddles for the girls', '<p class="step-instruction">' + esc(y.riddleIntro) + '</p>' + phraseList(y.riddleAsk) +
      y.riddles.map((r) => '<div class="riddle">' + r.lines.map((l) => fa(l)).join('') + '<details><summary>Answer</summary>' + fa(r.answer) + '</details></div>').join(''));
    h += part('5. Talk with Mass', talkCard(y.talk));
    return h + '</div>';
  }
  function renderYaldaPrint() {
    const y = state.yalda, poem = y.fals[0];
    const line = (l) => '<div class="yp-line"><div class="yp-fa" lang="fa" dir="rtl">' + esc(l.fa) + '</div><div class="yp-tr">' + esc(l.tr) + '</div><div class="yp-en">' + esc(l.en) + '</div></div>';
    const rows = (items) => items.map((p) => '<div class="yp-row"><b>' + esc(p.tr) + '</b><span>' + esc(p.en) + '</span></div>').join('');
    let h = '<div class="sheet-bar"><button class="btn btn-primary" onclick="window.print()">' + ICONS.print + ' Print</button><a href="#yalda" class="btn btn-ghost">Back</a><span class="text-sm text-muted">Two pages: one for the table, one to cut into fāl cards.</span></div>';
    h += '<div class="sheet yp-page"><div class="sheet-head"><div><b>' + esc(y.title.tr) + '</b> · ' + esc(y.title.en) + '</div><div>' + esc(y.when) + '</div></div>';
    h += '<h2>The poem: ' + esc(poem.name) + '</h2>' + poem.lines.map(line).join('');
    h += '<div class="yp-cols"><div><h2>At the table</h2>' + rows(y.table) + '</div><div><h2>For the fāl</h2>' + rows(y.asking) + '</div></div>';
    h += '<h2>Riddles</h2>' + y.riddles.map((r) => '<div class="yp-row"><b>' + r.lines.map((l) => esc(l.tr)).join(' ') + ' chiye?</b><span>' + r.lines.map((l) => esc(l.en)).join(' ') + ' <i>(' + esc(r.answer.tr) + ', ' + esc(r.answer.en) + ')</i></span></div>').join('') + '</div>';
    h += '<div class="sheet yp-page yp-cards">' + y.fals.map((f) => '<div class="yp-card"><div class="yp-name">' + esc(f.name) + '</div>' + f.lines.slice(0, 2).map(line).join('') + '<div class="yp-answer">' + esc(f.answer) + '</div></div>').join('') + '</div>';
    return h;
  }

  // ─── What to work on ────────────────────────
  // Words have the spaced-repetition schedule. Verbs, letters and sounds keep a simple
  // running count: a miss adds one, a right answer takes one away. "verbs:raftan · past" → 2
  function trackMiss(id, correct) {
    const n = Math.max(0, (state.misses[id] || 0) + (correct ? -1 : 1));
    if (n) state.misses[id] = Math.min(n, 5); else delete state.misses[id];
    save('misses', state.misses);
  }
  const missesOf = (kind) => Object.keys(state.misses).filter((k) => k.startsWith(kind + ':')).sort((a, b) => state.misses[b] - state.misses[a]).map((k) => k.slice(kind.length + 1));
  const pairTrack = (p) => 'ear:' + p.a.tr + ' / ' + p.b.tr;
  // Random, but things you've missed are more likely to come up.
  function pickWeak(items, idOf) {
    const w = items.map((x) => 1 + 2 * (state.misses[idOf(x)] || 0));
    let t = Math.random() * w.reduce((a, b) => a + b, 0);
    for (let i = 0; i < items.length; i++) { t -= w[i]; if (t < 0) return items[i]; }
    return items[items.length - 1];
  }
  function pickVerb(vids) {
    const missed = missesOf('verbs');
    const score = (vid) => { const tr = state.verbs.verbs[vid].inf.tr; return missed.filter((m) => m.startsWith(tr + ' ·')).reduce((a, m) => a + state.misses['verbs:' + m], 0); };
    return pick([].concat(...vids.map((v) => Array(1 + Math.min(4, score(v))).fill(v))));
  }
  function chapterWordsUpTo(n) {
    const out = [];
    Object.values(state.chapters).filter((c) => c.number < n).forEach((c) => c.words.forEach((w) => { if (!out.find((x) => x.id === w.id)) out.push(w); }));
    return out;
  }
  function weakSpots() {
    const groups = [['verbs', 'Verbs', '#verbs', 'Open the verb sheet'], ['letters', 'Letters', '#alphabet', 'Open the alphabet'], ['ear', 'Sounds', '#chapter/4.5/day/2/step/2', 'Train these pairs']]
      .map(([k, label, href, cta]) => ({ list: missesOf(k).slice(0, 6), label, href, cta })).filter((g) => g.list.length);
    if (!groups.length) return '';
    return '<section class="panel"><h2>Your weak spots</h2><p class="text-sm text-muted">What you’ve missed and haven’t made up for yet. These come up more often in the drills until you get them right. Words you miss go to your flashcards.</p><dl class="weak">' +
      groups.map((g) => '<dt>' + g.label + '</dt><dd>' + g.list.map((x) => '<span class="weak-item">' + (g.label === 'Letters' ? '<span lang="fa">' + esc(x) + '</span> ' + esc(refLetter(x).name) : esc(x)) + '</span>').join('') + ' <a href="' + g.href + '" class="text-sm">' + g.cta + '</a></dd>').join('') + '</dl></section>';
  }
  function refLinks() {
    return '<div class="house-links"><a class="btn btn-secondary" href="#alphabet">The alphabet, in order</a><a class="btn btn-secondary" href="#verbs">The verb sheet</a></div>';
  }

  // ─── Alphabet ───────────────────────────────
  const refLetter = (ch) => state.ref.alphabet.letters.find((l) => l.ch === ch);
  const letterChip = (l) => ({ fa: l.ch, tr: l.name });
  function letterCards(list) {
    const all = state.ref.alphabet.letters;
    return '<div class="abc">' + list.map((l) => '<div class="abc-card"><div class="abc-n">' + (all.indexOf(l) + 1) + '</div><button class="abc-big" lang="fa" data-audio="' + esc(l.say) + '" aria-label="Hear the name">' + l.ch + '</button><div class="abc-name">' + esc(l.name) + '</div><div class="abc-sound">' + esc(l.short) + '</div>' +
      '<div class="abc-forms" dir="rtl" lang="fa">' + ['initial', 'medial', 'final'].filter((k) => l.forms[k]).map((k) => '<span>' + esc(l.forms[k]) + '</span>').join('') + '</div>' + (l.connects ? '' : '<div class="letter-nojoin">never joins forward</div>') +
      '<div class="abc-word">' + fa(l.word, { size: 'sm', keepTr: true }) + '</div></div>').join('') + '</div>';
  }
  // Generated letter questions: the order, the names, the letters that share a sound.
  function letterQuestions(chars, n) {
    const all = state.ref.alphabet.letters, twins = state.ref.alphabet.twins;
    const others = (l, k) => shuffle(all.filter((x) => x !== l)).slice(0, k);
    const near = (l) => {
      const g = (state.ref.alphabet.shapes.find((s) => s.includes(l.ch)) || []).filter((c) => c !== l.ch).map(refLetter);
      return shuffle(g).slice(0, 2).concat(others(l, 31).filter((x) => !g.includes(x))).slice(0, 3);
    };
    const used = new Set(), out = [];
    for (let k = 0; out.length < n && k < 300; k++) {
      const l = pickWeak(chars.map(refLetter), (x) => 'letters:' + x.ch), i = all.indexOf(l), kind = pick(['next', 'next', 'before', 'name', 'find', 'twin']);
      if (used.has(l.ch) && chars.length > out.length) continue;
      const q = { type: 'mc', answer: 0, track: 'letters:' + l.ch };
      const neighbors = (right) => [right].concat(shuffle(all.filter((x) => x !== right && x !== l && Math.abs(all.indexOf(x) - i) < 5)).slice(0, 3)).map(letterChip);
      if (kind === 'next' && all[i + 1]) Object.assign(q, { prompt: 'Which letter comes right after ' + l.name + '?', glyph: l.ch, options: neighbors(all[i + 1]), explain: all.slice(Math.max(0, i - 1), i + 3).map((x) => x.name).join(', ') });
      else if (kind === 'before' && i) Object.assign(q, { prompt: 'Which letter comes right before ' + l.name + '?', glyph: l.ch, options: neighbors(all[i - 1]), explain: all.slice(Math.max(0, i - 2), i + 2).map((x) => x.name).join(', ') });
      else if (kind === 'name') Object.assign(q, { prompt: 'Which letter is this?', glyph: l.ch, options: [l].concat(near(l)).map((x) => x.name), explain: 'The letter ' + l.name + ' says ' + l.short + '.' });
      else if (kind === 'find') Object.assign(q, { prompt: 'Find the letter ' + l.name + ' as it looks inside a word.', options: [l].concat(near(l)).map((x) => ({ fa: x.forms.medial || x.forms.final || x.ch, tr: '' })), explain: 'It’s in ' + l.word.tr + ' (' + l.word.en + ').' });
      else if (kind === 'twin') {
        const t = twins.find((x) => x.letters.includes(l.ch));
        if (!t) continue;
        const mate = refLetter(pick(t.letters.filter((c) => c !== l.ch)));
        Object.assign(q, { prompt: 'Which of these makes the same sound as ' + l.name + '?', glyph: l.ch, options: [mate].concat(others(l, 31).filter((x) => !t.letters.includes(x.ch)).slice(0, 3)).map(letterChip), explain: 'Letters for ' + t.sound + ': ' + t.letters.map((c) => refLetter(c).name).join(', ') + '.' });
      } else continue;
      used.add(l.ch);
      out.push(q);
    }
    return out;
  }
  const recitalHtml = () => '<div class="scene-play">' + audioBtn(state.ref.alphabet.recital, 'xl') + '<div><b>Hear all 32 names</b><div class="scene-sub">' + slowBtn(state.ref.alphabet.recital) + ' or slowly</div></div></div>';
  function stepAlpha(s, ctx) {
    const list = s.letters.map(refLetter), whole = list.length > 10;
    if (!GEN[ctx.key]) GEN[ctx.key] = letterQuestions(s.letters, whole ? 8 : 5).concat(s.questions);
    return instr(s) + (whole ? recitalHtml() + '<div class="alpha-grid" dir="rtl">' + list.map((l) => '<button class="alpha on" lang="fa" data-audio="' + esc(l.say) + '" aria-label="' + esc(l.name) + '">' + l.ch + '</button>').join('') + '</div>' : letterCards(list)) +
      '<p class="log-link"><a href="#alphabet">See the whole alphabet on one page</a></p>' + quizGroup(GEN[ctx.key], ctx);
  }
  function letterQuiz() {
    byId('abc-quiz').innerHTML = quizGroup(letterQuestions(state.ref.alphabet.letters.map((l) => l.ch), 10), { key: 'abc', redo: letterQuiz });
  }
  function renderAlphabet() {
    const A = state.ref.alphabet;
    let h = '<div class="main main-wide"><a href="#dashboard" class="back-link">' + ICONS.left + ' Home</a><header class="chapter-head"><h1>The alphabet, in order</h1><p class="chapter-theme">All 32 letters the way Iranians learn them, and the way every dictionary and phone list is sorted. Tap a letter to hear its name.</p></header>';
    h += recitalHtml() + '<div class="print-row"><a class="btn btn-secondary" href="#alphabet/print" target="_blank">' + ICONS.print + ' Print it on one page</a></div>';
    h += letterCards(A.letters);
    h += '<section class="panel"><h2>Drill it</h2><p class="text-sm text-muted">What comes next, what it’s called, and which letters share a sound. New questions every time.</p><div id="abc-quiz"><button class="btn btn-coral" data-act="letterquiz">Ten questions</button></div></section>';
    h += '<section class="panel"><h2>Letters that sound the same</h2>' + A.twins.map((t) => '<div class="twin"><h3>' + t.letters.length + ' ways to write ' + esc(t.sound) + '</h3><div class="chip-row">' + t.letters.map((c) => faChip(letterChip(refLetter(c)))).join('') + '</div><p>' + esc(t.note) + '</p><div class="chip-row">' + t.words.map((w) => '<span class="chip-wrap">' + audioBtn(w.audio, 'sm') + faChip(w, true) + '</span>').join('') + '</div></div>').join('') + '</section>';
    h += '<section class="panel"><h2>Three extras</h2><p class="text-sm text-muted">Not counted in the 32, but you’ll see them.</p>' + A.extras.map((x) => '<div class="twin"><div class="chip-row">' + faChip({ fa: x.ch, tr: x.name, en: x.sound }, true) + '</div><p>' + esc(x.tip) + '</p></div>').join('') + '</section>';
    return h + '</div>';
  }
  function printBar(back, note) {
    return '<div class="sheet-bar"><button class="btn btn-primary" onclick="window.print()">' + ICONS.print + ' Print</button><a href="' + back + '" class="btn btn-ghost">Back</a><span class="text-sm text-muted">' + esc(note) + '</span></div>';
  }
  function renderAlphabetPrint() {
    const A = state.ref.alphabet;
    return printBar('#alphabet', 'One page.') + '<div class="sheet ref-sheet"><div class="sheet-head"><div><b>Farsi with Mass</b> · The alphabet, in order</div><div>shapes, right to left: start, middle, end</div></div><div class="abc-print">' +
      A.letters.map((l, i) => '<div class="ap"><span class="ap-n">' + (i + 1) + '</span><span class="ap-big" lang="fa">' + l.ch + '</span><span class="ap-t"><b>' + esc(l.name) + '</b> ' + esc(l.short) + '<br><small>' + esc(l.word.tr) + ', ' + esc(l.word.en) + '</small></span><span class="ap-f" dir="rtl" lang="fa">' + ['initial', 'medial', 'final'].filter((k) => l.forms[k]).map((k) => '<i>' + esc(l.forms[k]) + '</i>').join('') + '</span></div>').join('') +
      '</div><p class="ap-twins">Same sound: ' + A.twins.map((t) => '<b>' + esc(t.sound) + '</b> <span lang="fa" dir="rtl">' + t.letters.join(' ') + '</span>').join(' &nbsp; ') + '</p></div>';
  }
  function renderAlphaTest(d) {
    const A = state.ref.alphabet.letters;
    return printBar('#chapter/' + state.printCh + '/day/' + d.number, 'Fill it in from memory. The key is at the bottom, so fold it under.') + '<div class="sheet ref-sheet"><div class="sheet-head"><div><b>Farsi with Mass</b> · ' + esc(chLabel(state.printCh)) + ', Day ' + d.number + ' · The whole alphabet, from memory</div><div>Time ______</div></div><div class="abc-test" dir="rtl">' +
      A.map((l, i) => '<div class="at"><span dir="ltr">' + (i + 1) + '</span></div>').join('') + '</div><p class="sheet-note">Start at the top right. Then say each name out loud.</p><p class="sheet-key" dir="rtl" lang="fa">' + A.map((l) => l.ch).join('  ') + '</p></div>';
  }

  // ─── Verb sheet ─────────────────────────────
  const sheetVariant = (vid) => { const v = state.verbs.verbs[vid]; return v.variants.find((x) => x.id === state.ref.verbs.variant[vid]) || v.variants[0]; };
  function sheetGroups(n) {
    const taught = verbsTaught(n || 99);
    return state.ref.verbs.groups.map((g) => Object.assign({}, g, { verbs: g.verbs.filter((v) => taught.includes(v)) })).filter((g) => g.verbs.length);
  }
  function endingsHtml(withAudio) {
    const R = state.ref.verbs, v = sheetVariant(R.model), P = state.verbs.persons;
    const ends = ['-am', '-i', '-e', '-im', '-in', '-an'];
    const cell = (f) => '<td' + (withAudio ? ' class="conj-cell" data-audio="' + esc(f.audio) + '"' : '') + '><span lang="fa" dir="rtl">' + esc(f.fa) + '</span> <b>' + trHtml(f) + '</b></td>';
    return '<table class="ends"><thead><tr><th></th><th>ending</th><th>present</th><th>past</th><th>subjunctive</th></tr></thead><tbody>' +
      P.map((p, i) => '<tr><th><span lang="fa" dir="rtl">' + esc(p.fa) + '</span> ' + esc(p.tr) + ' <small>' + esc(p.en) + '</small></th><td><b class="tp-e">' + ends[i] + '</b>' + (i === 2 ? '<small> (past: none)</small>' : '') + '</td>' + cell(v.present[i]) + cell(v.past[i]) + cell(v.subjunctive[i]) + '</tr>').join('') + '</tbody></table>';
  }
  const ruleList = () => '<dl class="vrules">' + state.ref.verbs.rules.map((r) => '<dt>' + esc(r.name) + '</dt><dd><b>' + esc(r.pattern) + '</b>. ' + esc(r.note) + '</dd>').join('') + '<dt>Not</dt><dd>' + esc(state.ref.verbs.negatives) + '</dd></dl>';
  const SHEET_COLS = ['past stem', 'present stem', 'I do', 'I did', 'that I do', 'do it!'];
  function sheetRows(vids, full) {
    const cell = (f, i) => {
      const label = full ? ' data-l="' + SHEET_COLS[i] + '"' : '';
      if (!f) return '<td class="none"' + label + '>none</td>';
      return full ? '<td class="conj-cell"' + label + ' data-audio="' + esc(f.audio) + '"><span class="cc-fa" lang="fa" dir="rtl">' + esc(f.fa) + '</span><span class="cc-tr">' + trHtml(f) + '</span></td>' : '<td>' + trHtml(f) + '</td>';
    };
    return vids.map((vid) => {
      const v = state.verbs.verbs[vid], x = sheetVariant(vid), st = state.ref.verbs.stems[vid];
      // Where the bare verb can't stand alone, say which phrase the forms come from
      const as = x.label.tr !== v.inf.tr ? '<small> as in ' + esc(x.label.tr) + '</small>' : '';
      const name = full ? '<button class="vs-name" data-act="verbfull" data-verb="' + vid + '" aria-expanded="false">' + faChip(v.inf) + '<span class="vs-en">' + esc(v.inf.en) + as + '</span><span class="vs-more">all forms</span></button>' : '<b>' + esc(v.inf.tr) + '</b> <small>' + esc(v.inf.en) + '</small>';
      const stem = (t, i) => '<td class="vs-stem"' + (full ? ' data-l="' + SHEET_COLS[i] + '"' : '') + '>' + esc(t) + '</td>';
      return '<tr id="vs_' + vid + '"><th>' + name + '</th>' + stem(st[0], 0) + stem(st[1], 1) + cell(x.present[0], 2) + cell(x.past[0], 3) + cell(x.subjunctive && x.subjunctive[0], 4) + cell(x.imperative && x.imperative[0], 5) + '</tr>';
    }).join('');
  }
  const sheetHead = () => '<thead><tr><th></th>' + SHEET_COLS.map((c) => '<th>' + c + '</th>').join('') + '</tr></thead>';
  function renderVerbs() {
    let h = '<div class="main main-wide"><a href="#dashboard" class="back-link">' + ICONS.left + ' Home</a><header class="chapter-head"><h1>The verb sheet</h1><p class="chapter-theme">Every verb the course has taught. Two stems each, and one set of endings for all of them. Tap a form to hear it, or a verb to open its full tables.</p></header>';
    h += '<div class="print-row"><a class="btn btn-secondary" href="#verbs/print" target="_blank">' + ICONS.print + ' Print it on one page</a></div>';
    h += '<section class="panel"><h2>The machine: raftan, to go</h2>' + endingsHtml(true) + ruleList() + '</section>';
    sheetGroups().forEach((g) => { h += '<section class="panel"><h2>' + esc(g.name) + '</h2><p>' + esc(g.note) + '</p><table class="vsheet vsheet-live">' + sheetHead() + '<tbody>' + sheetRows(g.verbs, true) + '</tbody></table></section>'; });
    return h + '</div>';
  }
  function toggleVerb(vid) {
    const open = byId('vsf_' + vid), row = byId('vs_' + vid), btn = $('.vs-name', row);
    btn.setAttribute('aria-expanded', String(!open));
    if (open) { open.remove(); return; }
    row.insertAdjacentHTML('afterend', '<tr id="vsf_' + vid + '" class="vs-full"><td colspan="7"><div class="verb-card" id="verb_sheet_' + vid + '">' + verbCard(vid, 'sheet') + '</div></td></tr>');
  }
  function renderVerbsPrint() {
    let h = printBar('#verbs', 'One page.') + '<div class="sheet ref-sheet vs-print"><div class="sheet-head"><div><b>Farsi with Mass</b> · The verb sheet</div><div>two stems, six endings</div></div>';
    h += '<div class="vp-top">' + endingsHtml(false) + ruleList() + '</div><table class="vsheet">' + sheetHead();
    sheetGroups().forEach((g) => { h += '<tbody><tr class="vp-g"><th colspan="7">' + esc(g.name) + '</th></tr>' + sheetRows(g.verbs, false) + '</tbody>'; });
    return h + '</table></div>';
  }
  function stepVerbSheet(s, ctx) {
    return instr(s) + sheetGroups(ctx.ch).map((g) => '<div class="vgroup"><h3>' + esc(g.name) + '</h3><p class="text-sm">' + esc(g.note) + '</p><div class="vpairs">' + g.verbs.map((vid) => {
      const v = state.verbs.verbs[vid], st = state.ref.verbs.stems[vid];
      return '<a class="vpair" href="#verbs/' + vid + '">' + faChip(v.inf, true) + '<span class="vpair-st"><b>' + esc(st[0]) + '</b><b>' + esc(st[1]) + '</b></span></a>';
    }).join('') + '</div></div>').join('') + '<div class="print-row"><a class="btn btn-secondary" href="#verbs">Open the verb sheet</a><a class="btn btn-ghost" href="#verbs/print" target="_blank">' + ICONS.print + ' Print it</a></div>';
  }
  function stepFourWays(s) {
    const labels = ['now', 'then', 'want, must, maybe, let', 'command'];
    return instr(s) + '<div class="four">' + s.frames.map((f) => '<div class="four-card"><h3>' + esc(f.verb) + '</h3>' + f.rows.map((r, i) => '<div class="four-row"><span class="four-l">' + labels[i] + '</span>' + fa(r) + '</div>').join('') + '</div>').join('') + '</div>';
  }
  // Given one form, change it to another tense. Same person throughout.
  function stepShift(s, ctx) {
    if (!GEN[ctx.key]) {
      const vids = verbsTaught(ctx.ch), qs = [];
      const T = { present: 'Make it now', past: 'Make it yesterday', subjunctive: 'Make it fit after mikhām or bāyad', imperative: 'Make it an order' };
      const form = (x, t, p) => (t === 'imperative' ? (x.imperative && (p === 1 ? x.imperative[0] : p === 4 ? x.imperative[1] : null)) : x[t] && x[t][p]);
      for (let k = 0; qs.length < (s.count || 12) && k < 300; k++) {
        const vid = pickVerb(vids), v = state.verbs.verbs[vid], x = pick(taughtVariants(vid, ctx.ch));
        const to = pick(['present', 'past', 'past', 'subjunctive', 'subjunctive', 'imperative']), p = to === 'imperative' ? pick([1, 4]) : Math.floor(Math.random() * 6);
        const from = pick(['present', 'past', 'subjunctive'].filter((t) => t !== to));
        const a = form(x, from, p), b = form(x, to, p);
        if (!a || !b || a.tr === b.tr || qs.some((q) => q.after.tr === b.tr)) continue;
        const pool = ['present', 'past', 'subjunctive', 'imperative'].map((t) => form(x, t, p)).concat([form(x, to === 'imperative' ? 'present' : to, (p + 1) % 6), x.neg_present[p], x.neg_past[p]])
          .filter((f, i, all) => f && f.tr !== b.tr && f.tr !== a.tr && all.findIndex((g) => g && g.tr === f.tr) === i);
        if (pool.length < 3) continue;
        qs.push({ type: 'mc', item: a, prompt: T[to] + '.', sub: 'You have: ' + a.en, options: [b].concat(pool.slice(0, 3)), answer: 0, after: b, track: 'verbs:' + v.inf.tr + ' · ' + { present: 'present', past: 'past', subjunctive: 'subjunctive', imperative: 'command' }[to] });
      }
      GEN[ctx.key] = qs;
    }
    return instr(s) + quizGroup(GEN[ctx.key], ctx);
  }

  // ─── Checkup ────────────────────────────────
  const SKILLS = [['words', 'Words', '#flashcards', 'Flashcards'], ['verbs', 'Verbs', '#verbs', 'Verb sheet'], ['letters', 'Letters', '#alphabet', 'Alphabet'], ['ear', 'Listening', '#chapter/4.5/day/2', 'Listening day']];
  function checkupQuestions(n, per) {
    const words = chapterWordsUpTo(n), old = { listen: [], read: [], pairs: [] };
    Object.values(state.chapters).filter((c) => c.number < n).forEach((c) => c.days.forEach((d) => d.steps.forEach((st) => {
      (st.questions || []).concat(st.readIt || []).forEach((q) => { if (['listen', 'read'].includes(q.type) && !old[q.type].some((x) => x.item.fa === q.item.fa)) old[q.type].push(q); });
      if (st.type === 'ear') old.pairs.push(...st.pairs);
    })));
    const out = { verbs: [] };
    out.words = shuffle(words).slice(0, per).map((w, i) => {
      const wrong = shuffle(words.filter((x) => x.en !== w.en && x.fa !== w.fa)).slice(0, 3);
      return i % 2 ? { type: 'mc', prompt: 'How do you say “' + w.en + '”?', options: [w].concat(wrong), answer: 0, after: w, srsId: w.id } : { type: 'mc', item: w, prompt: 'What does this mean?', options: [w.en].concat(wrong.map((x) => x.en)), answer: 0, srsId: w.id };
    });
    const tenses = shuffle(['present', 'past', 'subjunctive', 'imperative', 'neg_present', 'neg_past']), vids = shuffle(verbsTaught(n));
    while (out.verbs.length < per && vids.length) {
      const vid = vids.shift(), x = pick(taughtVariants(vid, n)), t = tenses[out.verbs.length % tenses.length];
      if (!x[t] || !x[t].length) continue;
      out.verbs.push(conjQuestion({ verb: vid, variant: x.id, tense: t, person: Math.floor(Math.random() * (t === 'imperative' ? 2 : 6)) }));
    }
    out.letters = letterQuestions(state.ref.alphabet.letters.map((l) => l.ch), per - 2).concat(shuffle(old.read).slice(0, 2));
    out.ear = shuffle(old.listen).slice(0, per - 3).concat(shuffle(old.pairs).slice(0, 3).map((p) => { const [a, b] = shuffle([p.a, p.b]); return { type: 'listen', item: a, options: [a, b], answer: 0, track: pairTrack(p) }; }));
    return [].concat(...SKILLS.map(([id, label]) => out[id].map((q, i) => Object.assign({}, q, { skill: id, head: i ? undefined : label }))));
  }
  function checkupScores(slot) {
    const b = state.checkups.before, a = slot === 'after' ? state.checkups.after : null, cur = slot === 'after' ? a : b;
    if (!cur) return '';
    return '<div class="scores"><table><thead><tr><th></th>' + (a && b ? '<th>Day 1</th>' : '') + '<th>' + (a ? 'Now' : 'Score') + '</th><th></th></tr></thead><tbody>' + SKILLS.map(([id, label, href, cta]) => {
      const [r, t] = cur[id];
      return '<tr><th>' + label + '</th>' + (a && b ? '<td>' + b[id][0] + ' / ' + b[id][1] + '</td>' : '') + '<td><b>' + r + ' / ' + t + '</b></td><td>' + (r < t ? '<a href="' + href + '">' + cta + '</a>' : 'Clean') + '</td></tr>';
    }).join('') + '</tbody></table>' + (a ? '' : '<p class="text-sm text-muted">This first score is saved for Day 5. Taking the checkup again for practice won’t change it.</p>') + '</div>';
  }
  function stepCheckup(s, ctx) {
    const slot = s.compare ? 'after' : 'before';
    if (!GEN[ctx.key]) GEN[ctx.key] = checkupQuestions(ctx.ch, s.per);
    const done = (recs) => {
      const res = { at: Date.now() };
      SKILLS.forEach(([id]) => { const mine = recs.filter((r) => r.q.skill === id); res[id] = [mine.filter((r) => r.correct).length, mine.length]; });
      if (slot === 'after' || !state.checkups.before) { state.checkups[slot] = res; save('checkups', state.checkups); }
      byId('checkup_' + ctx.key).innerHTML = checkupScores(slot) + weakSpots();
    };
    return instr(s) + quizGroup(GEN[ctx.key], Object.assign({ done }, ctx)) + '<div id="checkup_' + ctx.key + '">' + checkupScores(slot) + '</div>';
  }

  // ─── Before-and-after recording ─────────────
  // Kept in IndexedDB (audio is too big for localStorage). It never leaves this browser.
  function recDB(mode, fn) {
    return new Promise((ok, no) => {
      const open = indexedDB.open('farsi', 1);
      open.onupgradeneeded = () => open.result.createObjectStore('rec');
      open.onerror = () => no(open.error);
      open.onsuccess = () => {
        const t = open.result.transaction('rec', mode), rq = fn(t.objectStore('rec'));
        t.oncomplete = () => { open.result.close(); ok(rq.result); };
        t.onerror = () => no(t.error);
      };
    });
  }
  const snapKey = (slot) => 'review-4_' + slot;
  const loadSnap = (slot) => recDB('readonly', (st) => st.get(snapKey(slot))).catch(() => null);
  function stepSnapshot(s) {
    const canRec = !!(navigator.mediaDevices && window.MediaRecorder && window.indexedDB);
    return instr(s) + '<div class="shadow-list">' + s.lines.map((l) => '<div class="shadow-line">' + fa(l) + '<div class="shadow-ctrl">' + slowBtn(l.audio) + '</div></div>').join('') + '</div>' +
      (canRec ? '<div class="snap"><button class="rec-btn" data-act="snap" data-slot="' + s.slot + '">' + ICONS.mic + ' Record all five</button><span class="snap-play" data-slot="' + s.slot + '"></span></div>' : '<p class="text-sm text-muted">Recording isn’t available in this browser. Say the lines out loud anyway.</p>');
  }
  async function snap(btn) {
    const slot = btn.dataset.slot;
    if (!(recorder && recorder.state === 'recording') && await loadSnap(slot) && !confirm('Record over the one you already saved?')) return;
    record(btn, async (blob) => {
      try {
        const buf = await blob.arrayBuffer();
        await recDB('readwrite', (st) => st.put({ buf, type: blob.type, at: Date.now() }, snapKey(slot)));
        toast('Saved in this browser');
        fillSnapshots();
      } catch (e) { toast('Couldn’t save the recording'); }
    });
  }
  async function fillSnapshots() {
    for (const box of $$('.snap-play')) {
      const after = box.dataset.slot === 'after', found = [];
      for (const slot of after ? ['before', 'after'] : ['before']) {
        const r = await loadSnap(slot), k = snapKey(slot);
        if (!r) continue;
        if (RECS[k]) URL.revokeObjectURL(RECS[k]);
        RECS[k] = URL.createObjectURL(new Blob([r.buf], { type: r.type }));
        found.push(slot);
      }
      const b = (slots, label) => '<button class="btn btn-ghost btn-sm" data-act="snapplay" data-slots="' + slots + '">' + ICONS.play + ' ' + label + '</button>';
      box.innerHTML = found.map((x) => b(x, x === 'before' ? 'Day 1' : 'Day 5')).join('') + (found.length === 2 ? b('before after', 'Back to back') : '') + (after && !found.includes('before') ? '<span class="text-sm text-muted">There’s no Day 1 recording in this browser.</span>' : '');
    }
  }
  function playSnaps(slots) {
    play(RECS[snapKey(slots[0])]);
    if (slots[1] && current) current.onended = () => playSnaps(slots.slice(1));
  }

  // ─── Play your part ─────────────────────────
  const ROLE = {};
  function stepRoleplay(s, ctx) {
    ROLE[ctx.key] = { lines: s.lines, ctx };
    return instr(s) + '<div class="role" id="role_' + ctx.key + '">' + roleButtons(ctx.key) + '</div>';
  }
  const roleButtons = (key) => '<div class="role-btns"><button class="btn btn-coral" data-act="role-start" data-key="' + key + '" data-me="Sam">Play Sam</button><button class="btn btn-secondary" data-act="role-start" data-key="' + key + '" data-me="Mass">Play Mass</button></div>';
  function roleStart(key, me) { Object.assign(ROLE[key], { me, i: 0, right: 0, total: 0 }); roleDraw(key); }
  // One turn: the other person's lines up to your next one, then your cue in English.
  function roleDraw(key) {
    const R = ROLE[key], heard = [];
    while (R.i < R.lines.length && R.lines[R.i].speaker !== R.me) heard.push(R.lines[R.i++]);
    const mine = R.lines[R.i];
    let h = '<div class="round-count">' + (mine ? 'Line ' + (R.i + 1) + ' of ' + R.lines.length : 'The end') + '</div>';
    h += heard.map((l) => '<div class="dialogue-line ' + l.speaker.toLowerCase() + '"><div class="speaker-label">' + esc(l.speaker) + '</div>' + fa(l, { hideEn: true }) + slowBtn(l.audio) + '</div>').join('');
    if (mine) h += '<div class="role-cue"><div class="speaker-label">You (' + esc(R.me) + ')</div><p>Say: <b>“' + esc(mine.en) + '”</b></p><div class="role-ans"><button class="btn btn-turquoise" data-act="role-check" data-key="' + key + '">I said it. Show me</button></div></div>';
    else {
      h += '<div class="round-done"><b>' + R.right + ' / ' + R.total + '</b> lines you were happy with. ' + (R.right === R.total ? 'Next time, look away from the screen while the other person talks.' : 'Run it again. The second time goes faster.') + '</div>' + roleButtons(key);
      markDone(R.ctx.ch, R.ctx.day, R.ctx.i);
    }
    byId('role_' + key).innerHTML = h;
    if (heard.length) play(heard[0].audio);
    if (heard.length > 1) current.onended = () => play(heard[1].audio);
  }
  function roleCheck(key) {
    const R = ROLE[key], l = R.lines[R.i];
    $('.role-ans', byId('role_' + key)).innerHTML = fa(l, { noEn: true }) + '<div class="role-btns"><button class="btn btn-primary" data-act="role-next" data-ok="1" data-key="' + key + '">Got it</button><button class="btn btn-secondary" data-act="role-next" data-ok="0" data-key="' + key + '">Not quite</button></div>';
    play(l.audio);
  }
  function roleNext(key, ok) {
    const R = ROLE[key];
    R.total++; if (ok) R.right++;
    R.i++;
    roleDraw(key);
  }

  // ─── The neighbor saga, bingo, game night ───
  function stepSaga(s) {
    return instr(s) + '<div class="scene-play">' + audioBtn(s.audio, 'xl') + '<div><b>Play all four episodes</b><div class="scene-sub">' + slowBtn(s.audio) + ' or slowly</div></div></div>' +
      s.episodes.map((e) => '<details class="saga-ep"><summary>' + audioBtn(e.audio, 'sm') + '<span><b>Episode ' + e.n + ': ' + esc(e.title) + '</b><small>tap for what happened</small></span></summary><p>' + esc(e.recap) + ' <a href="' + e.href + '">Read it again</a></p></details>').join('');
  }
  // The 32 gossip phrases of Chapters 1 to 4, dealt onto two cards of 16
  function gossipAll() {
    const steps = [].concat(...Object.values(state.chapters).filter((c) => c.number <= 4).map((c) => [].concat(...c.days.map((d) => d.steps))));
    return [].concat(...steps.filter((s) => s.type === 'gossip').map((s) => s.phrases));
  }
  function bingo() {
    const n = gossipAll().length;
    if (!state.bingo || state.bingo.order.length !== n) { state.bingo = { order: shuffle(Array.from({ length: n }, (_, i) => i)), ticks: {} }; save('bingo', state.bingo); }
    return state.bingo;
  }
  const bingoCards = () => { const all = gossipAll(), o = bingo().order; return [o.slice(0, 16), o.slice(16, 32)].map((c) => c.map((i) => ({ i, p: all[i] }))); };
  const FOUR = [0, 1, 2, 3];
  const BINGO_LINES = FOUR.map((r) => FOUR.map((c) => r * 4 + c)).concat(FOUR.map((c) => FOUR.map((r) => r * 4 + c)), [[0, 5, 10, 15], [3, 6, 9, 12]]);
  function bingoHtml() {
    const who = state.bingoWho || 0, card = bingoCards()[who], t = bingo().ticks;
    const won = BINGO_LINES.some((l) => l.every((k) => t[card[k].i])), n = card.filter((x) => t[x.i]).length;
    return '<div class="seg-row">' + ['Sam’s card', 'Mass’s card'].map((l, i) => '<button class="seg' + (i === who ? ' active' : '') + '" data-act="bingo-who" data-who="' + i + '">' + l + '</button>').join('') + '</div>' +
      '<div class="bingo-grid">' + card.map(({ i, p }) => '<div class="bingo-cell' + (t[i] ? ' on' : '') + '"><button data-act="bingo" data-i="' + i + '" aria-pressed="' + !!t[i] + '">' + faChip(p, true) + '</button>' + audioBtn(p.audio, 'sm') + '</div>').join('') + '</div>' +
      '<p class="bingo-status">' + (won ? '<b>Bingo!</b> ' : '') + n + ' of 16 used</p>';
  }
  function stepBingo(s) {
    return instr(s) + '<div id="bingo">' + bingoHtml() + '</div><div class="print-row"><a class="btn btn-secondary" href="#bingo/print" target="_blank">' + ICONS.print + ' Print both cards</a><button class="btn btn-ghost" data-act="bingo-new">' + ICONS.shuffle + ' Deal new cards</button></div>';
  }
  function bingoDraw() { byId('bingo').innerHTML = bingoHtml(); }
  function bingoTick(i) { const t = bingo().ticks; if (t[i]) delete t[i]; else t[i] = true; save('bingo', state.bingo); bingoDraw(); }
  function renderBingoPrint() {
    return printBar('#chapter/4.5/day/4/step/4', 'One page. Cut it across the middle.') + '<div class="sheet ref-sheet">' + bingoCards().map((card, i) => '<div class="bp"><h2>Gossip bingo: ' + (i ? 'Mass' : 'Sam') + ' <small>Only whispers about something real count. Four in a row wins.</small></h2><div class="bp-grid">' +
      card.map(({ p }) => '<div><b>' + esc(p.tr) + '</b><span lang="fa" dir="rtl">' + esc(p.fa) + '</span><small>' + esc(p.en) + '</small></div>').join('') + '</div></div>').join('') + '</div>';
  }
  function stepGames(s) {
    return instr(s) + s.games.map((g, i) => '<div class="game"><h3>' + (i + 1) + '. ' + esc(g.name) + '</h3><p>' + esc(g.how) + '</p><div class="teach-grid">' + g.items.map((it) => '<div class="teach-card">' + fa(it) + '</div>').join('') + '</div></div>').join('');
  }

  // ─── Flashcards ─────────────────────────────
  function flashItem(w) {
    const chw = chapterWord(w.id);
    return chw || wordItem(w);
  }
  function chapterWord(id) {
    for (const c of Object.values(state.chapters)) { const w = c.words.find((x) => x.id === id); if (w) return w; }
    return null;
  }
  function buildDeck(filter) {
    let words = [];
    if (filter === 'due') words = state.words.filter((w) => isDue(w.id) && (seen(w.id) || w.chapter)).concat(state.words.filter((w) => isDue(w.id) && !seen(w.id) && !w.chapter).slice(0, 15));
    else if (filter === 'all') words = state.words.slice();
    else if (filter.startsWith('ch')) { const c = state.chapters[filter.slice(2)]; const ids = c ? c.words.filter((x) => x.isNew).map((x) => x.id) : []; words = state.words.filter((w) => ids.includes(w.id)); }
    else if (filter.startsWith('mango')) words = state.words.filter((w) => w.mango_set === +filter.slice(5));
    return shuffle(words.filter((w) => !/\(stem\)|stem\)/.test(w.english)));
  }
  function renderFlashcards() {
    const F = state.flash;
    let h = '<div class="main"><header class="flash-header"><h1>Review</h1>';
    h += '<div class="seg-row">' + [['fa2en', 'Persian → English'], ['en2fa', 'English → Persian']].map(([m, l]) => '<button class="seg' + (F.mode === m ? ' active' : '') + '" data-act="flashmode" data-mode="' + m + '">' + l + '</button>').join('') + '</div></header>';
    const filters = [['due', 'Due'], ['all', 'All']].concat(Object.keys(state.chapters).filter((n) => !state.chapters[n].review).map((n) => ['ch' + n, 'Chapter ' + n]));
    h += '<div class="flash-filters">' + filters.map(([id, l]) => '<button class="filter-btn' + (F.filter === id ? ' active' : '') + '" data-act="flashfilter" data-filter="' + id + '">' + l + '</button>').join('') + (F.filter.startsWith('mango') ? '<button class="filter-btn active">Mango ' + F.filter.slice(5) + '</button>' : '') + '</div>';
    const w = F.deck[F.index];
    if (!F.deck.length) return h + '<div class="flash-done"><h2>All caught up.</h2><p>Nothing due right now.</p></div></div>';
    if (!w) return h + '<div class="flash-done"><h2>Session complete.</h2><button class="btn btn-primary" data-act="flashreset">Start over</button></div></div>';
    const it = flashItem(w);
    h += '<div class="flash-counter">' + (F.index + 1) + ' / ' + F.deck.length + '</div><div class="flashcard-scene"><div class="flashcard' + (F.flipped ? ' flipped' : '') + '" data-act="flip">';
    const front = F.mode === 'fa2en' ? fa(it, { size: 'xl', noEn: true }) : '<div class="flash-en">' + esc(it.en) + '</div>';
    const back = F.mode === 'fa2en' ? '<div class="flash-en">' + esc(it.en) + '</div>' + (it.root ? '<div class="word-root">' + esc(it.root) + '</div>' : '') : fa(it, { size: 'xl', noEn: true, written: true });
    h += '<div class="flashcard-face flashcard-front">' + front + '<div class="flash-hint">tap to flip</div></div><div class="flashcard-face flashcard-back">' + back + '</div></div></div>';
    if (F.flipped) h += '<div class="rating-buttons">' + [['forgot', 'Forgot', 0], ['hard', 'Hard', 1], ['good', 'Good', 2], ['easy', 'Easy', 3]].map(([c, l, q]) => '<button class="rating-btn ' + c + '" data-act="rate" data-q="' + q + '">' + l + '</button>').join('') + '</div>';
    h += '<div class="flash-nav"><button class="flash-nav-btn" data-act="prevcard"' + (F.index === 0 ? ' disabled' : '') + '>' + ICONS.left + '</button><button class="flash-nav-btn" data-act="skipcard">' + ICONS.right + '</button></div></div>';
    return h;
  }

  // ─── Mass's words ───────────────────────────
  function renderWordLog() {
    let h = '<div class="main"><div class="wordlog-form"><h2>Log a word from Mass</h2><p class="text-muted text-sm">Words she uses in conversation. They join your review deck.</p>';
    h += '<div class="form-row"><div class="form-group"><label>How it sounds</label><input id="wl_tr" placeholder="e.g. dorost"></div><div class="form-group"><label>English</label><input id="wl_en" placeholder="meaning"></div></div>';
    h += '<div class="form-row"><div class="form-group"><label>Persian script (optional, ask Mass)</label><input id="wl_fa" dir="rtl" placeholder="فارسی"></div><div class="form-group"><label>Note</label><input id="wl_note" placeholder="how she used it"></div></div>';
    h += '<button class="btn btn-coral" data-act="addword">' + ICONS.plus + ' Add word</button></div>';
    const log = state.wordLog.slice().reverse();
    if (!log.length) return h + '<div class="empty-state"><h3>No words yet</h3><p>After you talk with Mass, add the words she used here.</p></div></div>';
    h += '<h2 class="section-h">From Mass (' + log.length + ')</h2><div class="wordlog-list">' + log.map((w) => '<div class="wordlog-item"><div class="wordlog-item-persian" lang="fa" dir="rtl">' + esc(w.persian_spoken || '') + '</div><div class="wordlog-item-details"><b>' + esc(w.tr) + '</b> · ' + esc(w.english) + (w.note ? '<div class="text-xs text-muted">' + esc(w.note) + '</div>' : '') + '</div><div class="wordlog-item-date">' + new Date(w.added).toLocaleDateString() + '</div><button class="wordlog-delete" data-act="delword" data-id="' + w.id + '">' + ICONS.trash + '</button></div>').join('') + '</div>';
    return h + '</div>';
  }
  // Words from Mass are numbered from here up, so a new chapter's word ids can never land on one of them.
  const LOG_IDS = 100000;
  function renumberLog() {
    const low = state.wordLog.filter((w) => w.id <= LOG_IDS);
    if (!low.length) return;
    low.forEach((w) => {
      const id = Math.max(LOG_IDS, ...state.wordLog.map((x) => x.id)) + 1;
      if (state.srs[w.id]) { state.srs[id] = state.srs[w.id]; delete state.srs[w.id]; }
      w.id = id;
    });
    save('srs', state.srs);
    save('wordLog', state.wordLog);
  }
  function addWord() {
    const v = (id) => ($('#' + id).value || '').trim();
    const tr = v('wl_tr'), en = v('wl_en');
    if (!tr || !en) { toast('Add how it sounds and what it means'); return; }
    const maxId = Math.max(LOG_IDS, ...state.wordLog.map((w) => w.id));
    const w = { id: maxId + 1, english: en, tr, spoken_pronunciation: tr, persian_spoken: v('wl_fa'), persian_written: v('wl_fa'), note: v('wl_note'), source: 'mass', added: Date.now() };
    state.wordLog.push(w);
    state.words.push(w);
    save('wordLog', state.wordLog);
    toast('Added');
    render();
  }

  // ─── Events ────────────────────────────────
  function afterRender() {
    $$('.type-input').forEach((inp) => inp.addEventListener('keydown', (e) => { if (e.key === 'Enter') checkType(inp.id.slice(3)); }));
    fillSnapshots();
  }

  document.addEventListener('click', (e) => {
    const au = e.target.closest('[data-audio]');
    if (au && !e.target.closest('[data-act]')) { e.preventDefault(); e.stopPropagation(); play(au.dataset.audio, +au.dataset.rate || 1); return; }
    const el = e.target.closest('[data-act]');
    if (!el) return;
    const a = el.dataset.act, key = el.dataset.key;
    switch (a) {
      case 'answer': answer(key, +el.dataset.i); break;
      case 'type': checkType(key); break;
      case 'tile': tapTile(key, +el.dataset.i); break;
      case 'build': checkBuild(key); break;
      case 'redo': redo(key); break;
      case 'reveal': el.classList.toggle('revealed'); break;
      case 'secret': el.classList.add('open'); { const item = au || $('.secret-reveal [data-audio]', el); if (item) play(item.dataset.audio); } break;
      case 'done': markDone(state.ch, state.day, +el.dataset.step); if (getDay(state.ch, state.day).steps[+el.dataset.step].type === 'script') render(); break;
      case 'task': state.progress[el.dataset.k] = el.checked; save('progress', state.progress); break;
      case 'variant': VUI[key + el.dataset.verb].v = +el.dataset.i; byId('verb_' + key + '_' + el.dataset.verb).innerHTML = verbCard(el.dataset.verb, key); break;
      case 'neg': VUI[key + el.dataset.verb].neg = el.dataset.neg === '1'; byId('verb_' + key + '_' + el.dataset.verb).innerHTML = verbCard(el.dataset.verb, key); break;
      case 'noun': VUI['noun' + key] = +el.dataset.i; byId('noun_' + key).innerHTML = nounCard(getDay(state.ch, state.day).steps[+key.split('_')[2]], key); break;
      case 'beat': playBeat(el); break;
      case 'speak': speak(key, el); break;
      case 'setting': state.settings[el.dataset.key] = el.checked; save('settings', state.settings); render(); break;
      case 'fal': drawFal(); break;
      case 'letterquiz': letterQuiz(); break;
      case 'verbfull': toggleVerb(el.dataset.verb); break;
      case 'snap': snap(el); break;
      case 'snapplay': playSnaps(el.dataset.slots.split(' ')); break;
      case 'role-start': roleStart(key, el.dataset.me); break;
      case 'role-check': roleCheck(key); break;
      case 'role-next': roleNext(key, el.dataset.ok === '1'); break;
      case 'bingo': bingoTick(+el.dataset.i); break;
      case 'bingo-who': state.bingoWho = +el.dataset.who; bingoDraw(); break;
      case 'bingo-new': if (confirm('Deal two new cards and clear the ticks?')) { state.bingo = null; bingoDraw(); } break;
      case 'round-start': roundStart(key); break;
      case 'round-next': roundNext(key); break;
      case 'round-answer': roundAnswer(key, el.dataset.v); break;
      case 'rec': toggleRec(key, el); break;
      case 'mine': play(RECS[key]); break;
      case 'flip': state.flash.flipped = !state.flash.flipped; render(); if (state.flash.flipped && state.flash.mode === 'en2fa') { const w = state.flash.deck[state.flash.index]; const it = w && flashItem(w); if (it && it.audio) play(it.audio); } break;
      case 'rate': { const w = state.flash.deck[state.flash.index]; if (w) review(w.id, +el.dataset.q); state.flash.index++; state.flash.flipped = false; render(); break; }
      case 'prevcard': if (state.flash.index > 0) { state.flash.index--; state.flash.flipped = false; render(); } break;
      case 'skipcard': state.flash.index++; state.flash.flipped = false; render(); break;
      case 'flashreset': setFilter(state.flash.filter); break;
      case 'flashfilter': setFilter(el.dataset.filter); if (state.view !== 'flashcards') { e.preventDefault(); location.hash = 'flashcards'; } break;
      case 'flashmode': state.flash.mode = el.dataset.mode; state.flash.flipped = false; render(); break;
      case 'mango': setFilter('mango' + el.dataset.set); location.hash = 'flashcards'; break;
      case 'addword': addWord(); break;
      case 'delword': state.wordLog = state.wordLog.filter((w) => w.id !== +el.dataset.id); state.words = state.words.filter((w) => w.id !== +el.dataset.id || w.source !== 'mass'); save('wordLog', state.wordLog); render(); break;
    }
  });
  function setFilter(f) { Object.assign(state.flash, { filter: f, deck: buildDeck(f), index: 0, flipped: false }); if (state.view === 'flashcards') render(); }

  // ─── Data loading ───────────────────────────
  async function getJSON(path) { const r = await fetch(path + '?v=' + Date.now()); if (!r.ok) throw new Error(path); return r.json(); }
  async function init() {
    state.srs = load('srs', {});
    state.progress = load('progress', {});
    state.settings = load('settings', { fadeTr: false, showWritten: false });
    state.wordLog = load('wordLog', []);
    state.misses = load('misses', {});
    state.checkups = load('checkups', {});
    state.bingo = load('bingo', null);
    renumberLog();
    const [words, verbs, course] = await Promise.all([getJSON('data/words.json'), getJSON('data/verbs.json'), getJSON('data/course.json')]);
    state.words = words; state.verbs = verbs; state.course = course;
    try { state.yalda = await getJSON('data/yalda.json'); } catch (e) { /* the Yalda page is optional */ }
    for (let i = 1; i <= 40; i++) { try { state.chapters[i] = await getJSON('data/chapter-' + i + '.json'); } catch (e) { break; } }
    try { state.ref = await getJSON('data/reference.json'); } catch (e) { /* the reference pages are optional */ }
    if (state.ref && state.chapters[4]) { try { state.chapters[4.5] = await getJSON('data/review-4.json'); } catch (e) { /* so is the review */ } }
    // Chapter words carry the authoritative phonetics and audio for their ids
    Object.values(state.chapters).forEach((c) => c.words.forEach((cw) => {
      const w = state.words.find((x) => x.id === cw.id);
      if (w) Object.assign(w, { tr: cw.tr, audio: cw.audio, persian_spoken: cw.fa });
      else state.words.push({ id: cw.id, english: cw.en, persian_spoken: cw.fa, persian_written: cw.w || cw.fa, tr: cw.tr, audio: cw.audio, chapter: c.number, source: 'course' });
    }));
    state.wordLog.forEach((w) => { if (!state.words.find((x) => x.id === w.id)) state.words.push(w); });
    state.flash.deck = buildDeck('due');
    window.addEventListener('hashchange', handleHash);
    handleHash();
  }
  init();
})();
