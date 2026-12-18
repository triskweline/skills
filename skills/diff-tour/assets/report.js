/* diff tour — report behaviour. No library, no build step.
   Everything here is progressive: with JavaScript off the tour is still a complete,
   readable document with plain-text diffs.

   One rule for the viewed state: `mark()` is the only writer, and after every write it
   runs one full `repaint()`. Every widget that shows viewed state registers a painter that
   reads nothing but the `seen` class on the figures. Nothing polls, nothing listens to
   clicks it did not receive. JS sets classes, attributes and custom properties; the
   stylesheet decides what they look like. */
(function () {
  'use strict';

  var uid = document.documentElement.getAttribute('data-uid') || 'x';
  /* Tells the stylesheet that the controls below are live: the summary's tabs show one
     panel at a time only then, and stay a plain document otherwise. */
  document.documentElement.classList.add('js');

  /* ---- storage. file:// shares one origin across every tour on the machine, so keys
     carry the tour's own uid. Browsers that refuse storage for file origins throw on
     access, so every use is guarded and falls back to memory. ---- */
  var memory = {};
  var store = {
    get: function (k) {
      try { var v = localStorage.getItem(k); if (v !== null) return v; } catch (e) {}
      return Object.prototype.hasOwnProperty.call(memory, k) ? memory[k] : null;
    },
    set: function (k, v) {
      memory[k] = v;
      try { localStorage.setItem(k, v); } catch (e) {}
    },
    remove: function (k) {
      delete memory[k];
      try { localStorage.removeItem(k); } catch (e) {}
    }
  };

  var hunks = [].slice.call(document.querySelectorAll('figure.hunk'));
  var chapters = [].slice.call(document.querySelectorAll('section.chapter'));

  /* ---- theme ---- */
  var themeKey = 'difftour.theme';
  var saved = store.get(themeKey);
  if (saved) document.documentElement.setAttribute('data-theme', saved);

  function toggleTheme() {
    var now = document.documentElement.getAttribute('data-theme');
    if (!now) {
      now = matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
    }
    var next = now === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    store.set(themeKey, next);
  }

  /* ---- viewed state ----
     The key hashes the hunk's own bytes, not its h17 id, so re-generating the tour after a
     rebase keeps the marks for unchanged hunks. The `seen` class on the figure is the
     runtime truth; storage only persists it. */
  function key(fig) { return 'difftour.' + uid + '.' + fig.getAttribute('data-key'); }
  function stored(fig) { return store.get(key(fig)) === '1'; }
  function seen(fig) { return fig.classList.contains('seen'); }
  function allSeen(figs) { return figs.length > 0 && figs.every(seen); }
  function countSeen(figs) { return figs.filter(seen).length; }
  /* ---- reading mode. A mode sets aside the hunks the reader chose not to owe a look:
     they open folded and never stand between the reader and a finished chapter, but they
     are not marked viewed, so their beat's prose never fades and switching modes is free.
     Each mode names the highest level it sets aside, in code and in test files. Notes in
     code, and every fishy and hot hunk, are never set aside. The mode is the reader's
     preference, not the tour's, so it is kept across tours, like the theme. ---- */
  var MODES = {
    deep: { code: 0, tests: 0 },
    review: { code: 0, tests: 1 },
    triage: { code: 1, tests: 2 }
  };
  var modeKey = 'difftour.mode';
  var mode = MODES[store.get(modeKey)] ? store.get(modeKey) : 'deep';
  function aside(f) { return +level(f) <= MODES[mode][f.hasAttribute('data-test') ? 'tests' : 'code']; }
  /* Progress counts only the hunks the reader owes a look. A hunk set aside can still be
     opened and marked. */
  function owed(figs) { return figs.filter(function (f) { return !aside(f); }); }
  function finished(figs) { return owed(figs).every(seen); }

  /* Collapsing is a separate, unpersisted state: the path in a hunk's header toggles it,
     marking sets it, jumping to a hunk clears it. */
  /* Octicon-like icons, drawn in the text colour. */
  var ICONS = {
    up: '<path d="M8 2 4.5 5.5h2.25V9h2.5V5.5h2.25z"/><path d="M2 12.5h2M5.5 12.5h2M9 12.5h2M12.5 12.5h1.5" stroke="currentColor" stroke-width="1.5"/>',
    down: '<path d="M8 14l3.5-3.5H9.25V7h-2.5v3.5H4.5z"/><path d="M2 3.5h2M5.5 3.5h2M9 3.5h2M12.5 3.5h1.5" stroke="currentColor" stroke-width="1.5"/>',
    all: '<path d="M8 1 5 4h2v2.5h2V4h2zM8 15l3-3H9V9.5H7V12H5z"/><path d="M2 8h2M5.5 8h2M9 8h2M12.5 8h1.5" stroke="currentColor" stroke-width="1.5"/>',
    fold: '<path d="M8 6.5 5 3.5h2V1h2v2.5h2zM8 9.5l3 3H9V15H7v-2.5H5z"/><path d="M2 8h2M5.5 8h2M9 8h2M12.5 8h1.5" stroke="currentColor" stroke-width="1.5"/>',
    copy: '<path d="M5.75 1h7.5c.97 0 1.75.78 1.75 1.75v7.5c0 .97-.78 1.75-1.75 1.75h-7.5C4.78 12 4 11.22 4 10.25v-7.5C4 1.78 4.78 1 5.75 1zm0 1.5a.25.25 0 0 0-.25.25v7.5c0 .14.11.25.25.25h7.5c.14 0 .25-.11.25-.25v-7.5a.25.25 0 0 0-.25-.25z"/><path d="M1 5.75C1 4.78 1.78 4 2.75 4H3v1.5h-.25a.25.25 0 0 0-.25.25v7.5c0 .14.11.25.25.25h7.5c.14 0 .25-.11.25-.25V13h1.5v.25c0 .97-.78 1.75-1.75 1.75h-7.5C1.78 15 1 14.22 1 13.25z"/>',
    chev: '<path d="M4.5 6 8 9.5 11.5 6" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
  };
  function icon(name) {
    return '<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true" fill="currentColor">' + ICONS[name] + '</svg>';
  }
  function iconButton(name, label, onClick) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'icon ' + name;
    b.title = label;
    b.setAttribute('aria-label', label);
    b.innerHTML = icon(name);
    b.addEventListener('click', function (e) { e.stopPropagation(); onClick(); });
    return b;
  }

  /* ---- tooltips: one shared popover, tethered to whatever the pointer or the keyboard is
     on, and shown at once, unlike a title attribute. Its content is HTML. `side` says
     where it opens: "right" for the sidebar strip at the screen's left edge, "below" for
     everything else; the stylesheet flips it where it would leave the screen. ---- */
  var tip = document.createElement('div');
  tip.className = 'tip';
  tip.id = 'tip';
  tip.setAttribute('role', 'tooltip');
  tip.setAttribute('popover', 'manual');
  document.body.appendChild(tip);
  var tipAt = null;
  var anchoring = !!(window.CSS && CSS.supports && CSS.supports('position-anchor: --tip'));
  function hideTip() {
    if (!tipAt) return;
    tipAt.style.anchorName = '';
    tipAt.removeAttribute('aria-describedby');
    tipAt = null;
    try { tip.hidePopover(); } catch (e) {}
  }
  function showTip(el, html, side) {
    hideTip();
    tipAt = el;
    el.style.anchorName = '--tip';
    el.setAttribute('aria-describedby', 'tip');
    tip.innerHTML = html;
    tip.setAttribute('data-side', side);
    try { tip.showPopover(); } catch (e) { return; }
    if (!anchoring) {
      /* Without anchor positioning, place it by hand, kept inside the window. */
      var r = el.getBoundingClientRect(), t = tip.getBoundingClientRect();
      var x = side === 'right' ? r.right + 8 : r.left, y = side === 'right' ? r.top : r.bottom + 8;
      tip.style.left = Math.max(8, Math.min(x, innerWidth - t.width - 8)) + 'px';
      tip.style.top = Math.max(8, Math.min(y, innerHeight - t.height - 8)) + 'px';
    }
  }
  function tooltip(el, html, side) {
    function show() { showTip(el, typeof html === 'function' ? html() : html, side); }
    el.addEventListener('pointerenter', show);
    el.addEventListener('focus', show);
    el.addEventListener('pointerleave', hideTip);
    el.addEventListener('blur', hideTip);
  }
  if (!anchoring) window.addEventListener('scroll', hideTip, { passive: true });

  function collapse(fig, on) {
    fig.classList.toggle('collapsed', on);
    var ctl = fig.querySelector('[aria-expanded]');
    if (ctl) ctl.setAttribute('aria-expanded', on ? 'false' : 'true');
  }

  var painters = [];      // each repaints one widget from the `seen` classes; order is irrelevant
  var chapterRecs = [];   // {el, link, num, figs, done}, in document order

  /* Repaint everything, then work out what this change finished: which chapters went
     from unfinished to finished, and which are still open. A chapter of skip hunks only
     is finished from the start. */
  function repaint() {
    painters.forEach(function (paint) { paint(); });
    var delta = { completed: [], remaining: [] };
    chapterRecs.forEach(function (rec) {
      if (!rec.figs.length) return;
      var now = finished(rec.figs);
      if (now && !rec.done) delta.completed.push(rec);
      if (!now) delta.remaining.push(rec);
      rec.done = now;
    });
    return delta;
  }

  /* `move` is for marks made while reading: the page then moves on to the next unviewed
     hunk. A bulk mark from the legend or the sidebar leaves the page where it is. */
  function mark(figs, on, move) {
    /* The same hunk can be shown in two chapters, so two figures can share a key; a mark
       on one is a mark on both. */
    var keys = {};
    figs.forEach(function (f) { keys[key(f)] = true; });
    Object.keys(keys).forEach(function (k) { if (on) store.set(k, '1'); else store.remove(k); });
    hunks.forEach(function (f) {
      if (!keys[key(f)]) return;
      f.classList.toggle('seen', on);
      // An unmark while reading opens the hunk; a bulk unmark leaves set-aside hunks folded.
      collapse(f, on || (!move && aside(f)));
    });
    announce(repaint(), on && move ? figs : null);
  }

  /* ---- each hunk: the path collapses, the button marks ----
     Only the path is the collapse control, never the whole figcaption: it also holds the
     viewed button, and interactive content nested inside something with role="button" is
     unreachable for a screen reader. */
  hunks.forEach(function (fig) {
    fig.classList.toggle('seen', stored(fig));
    var hit = fig.querySelector('figcaption .where');
    if (hit) {
      hit.insertAdjacentHTML('afterbegin', '<span class="chev">' + icon('chev') + '</span>');
      hit.tabIndex = 0;
      hit.setAttribute('role', 'button');
      hit.setAttribute('aria-expanded', 'true');
      function toggle() { collapse(fig, !fig.classList.contains('collapsed')); }
      hit.addEventListener('click', function (e) {
        if (e.target.closest('a, button')) return;
        var sel = window.getSelection && window.getSelection();
        if (sel && String(sel).length) return;
        toggle();
      });
      hit.addEventListener('keydown', function (e) {
        if (e.target !== hit) return;
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(); }
      });
      /* The path no longer fills the header, so the empty space beside it toggles too. */
      hit.parentNode.addEventListener('click', function (e) { if (e.target === hit.parentNode) toggle(); });
    }
    if (hit && fig.getAttribute('data-loc')) {
      var loc = fig.getAttribute('data-loc');
      hit.parentNode.insertBefore(iconButton('copy', 'Copy ' + loc, function () { copy(loc); }), hit.nextSibling);
    }
    /* A viewed hunk opens folded, and so does one the reading mode sets aside. */
    collapse(fig, seen(fig) || aside(fig));

    var tools = fig.querySelector('figcaption .tools');
    if (tools) {
      var b = document.createElement('button');
      b.className = 'seen';
      b.type = 'button';
      b.addEventListener('click', function () { mark([fig], !seen(fig), true); });
      tools.appendChild(b);
      painters.push(function () {
        var on = seen(fig);
        b.textContent = on ? '✓ viewed' : 'mark viewed';
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
    }
  });

  /* ---- each beat lists its hunks in the prose column: a heat square that toggles the
     hunk's viewed state, the path that jumps to it, and one button for all of them. The
     list is sticky with the prose, so the reader always sees how far through the beat
     they are. ---- */
  [].slice.call(document.querySelectorAll('section.beat')).forEach(function (beat) {
    var say = beat.querySelector('.say');
    var own = [].slice.call(beat.querySelectorAll('.show figure.hunk'));
    if (!say || !own.length) return;
    var box = document.createElement('div');
    box.className = 'changes';
    var lbl = document.createElement('p');
    lbl.className = 'lbl';
    lbl.textContent = own.length === 1 ? 'One change:' : own.length + ' changes:';
    box.appendChild(lbl);
    var ol = document.createElement('ol');
    var squares = [];
    own.forEach(function (fig) {
      var li = document.createElement('li');
      var sq = document.createElement('button');
      sq.type = 'button';
      sq.className = 'sq l' + (fig.getAttribute('data-level') || '1');
      sq.addEventListener('click', function () { mark([fig], !seen(fig), true); });
      var where = fig.querySelector('figcaption .where');
      var loc = document.createElement('a');
      loc.className = 'loc';
      loc.href = '#' + fig.id;
      var code = document.createElement('code');
      code.textContent = where ? where.textContent.trim().split(' · ')[0] : fig.id;
      loc.appendChild(code);
      loc.title = code.textContent;
      sq.title = 'mark ' + code.textContent + ' viewed';
      sq.setAttribute('aria-label', sq.title);
      li.appendChild(sq);
      li.appendChild(loc);
      ol.appendChild(li);
      squares.push({ el: sq, fig: fig });
    });
    box.appendChild(ol);

    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'seen group';
    b.addEventListener('click', function () { mark(own, !allSeen(own), true); });
    box.appendChild(b);
    say.appendChild(box);

    painters.push(function () {
      squares.forEach(function (s) {
        s.el.setAttribute('aria-pressed', seen(s.fig) ? 'true' : 'false');
      });
      var all = allSeen(own), n = countSeen(own);
      b.textContent = all
        ? (own.length === 1 ? '✓ viewed' : 'All ' + own.length + ' viewed')
        : (own.length === 1 ? 'Mark viewed' : 'Mark all ' + own.length + ' viewed' + (n ? ' (' + n + ' done)' : ''));
      b.setAttribute('aria-pressed', all ? 'true' : 'false');
    });
  });

  /* ---- navigation, built from the chapters themselves. Each entry carries a stripe down
     its left edge: the chapter's hunks in reading order, each segment as tall as the
     hunk's line count, coloured by level. ---- */
  var nav = document.getElementById('nav');
  var list = nav && nav.querySelector('ol');
  var links = {};
  var LEVEL_VAR = ['var(--line)', 'var(--l1)', 'var(--l2)', 'var(--l3)', 'var(--l4)'];

  function lines(fig) {
    var code = fig.querySelector('pre > code');
    return code ? Math.max(1, code.textContent.split('\n').length - 1) : 1;
  }
  /* One segment per hunk. A note, fishy or hot segment carries its flags as a tooltip and
     links to its hunk, so the reader learns why a chapter is warm without scrolling. */
  function stripe(figs) {
    var el = document.createElement('span');
    el.className = 'stripe';
    figs.forEach(function (fig) {
      var lvl = +(fig.getAttribute('data-level') || '1');
      var seg = document.createElement(lvl >= 2 ? 'a' : 'span');
      seg.style.flexGrow = lines(fig);
      seg.style.background = LEVEL_VAR[lvl];
      if (lvl >= 2) {
        var flags = [].slice.call(fig.querySelectorAll(':scope > p.flag'));
        var loc = document.createElement('p');
        loc.className = 'loc';
        loc.textContent = fig.getAttribute('data-loc') || '';
        seg.href = '#' + fig.id;
        seg.setAttribute('aria-label', flags.map(function (p) { return p.textContent.trim(); }).concat(loc.textContent).join(' '));
        tooltip(seg, flags.map(function (p) { return p.outerHTML; }).join('') + loc.outerHTML, 'right');
        seg.addEventListener('click', function () { collapse(fig, false); });
      } else {
        seg.setAttribute('aria-hidden', 'true');
      }
      el.appendChild(seg);
    });
    return el;
  }

  if (list) {
    list.innerHTML = '';
    chapters.forEach(function (ch, i) {
      var h2 = ch.querySelector('h2');
      if (!h2) return;
      if (!ch.id) ch.id = 'topic-' + (i + 1);
      var figs = [].slice.call(ch.querySelectorAll('figure.hunk'));
      var num = h2.querySelector('.n');
      var title = h2.querySelector('.t') || h2;
      var li = document.createElement('li');
      var a = document.createElement('a');
      a.href = '#' + ch.id;
      a.innerHTML = '<span class="n"></span><span class="t"></span><span class="c"></span>';
      a.querySelector('.n').textContent = num ? num.textContent : String(i + 1);
      a.querySelector('.t').textContent = title.textContent.trim();
      li.appendChild(a);
      /* The whole entry is the chapter's target, not just its title line. */
      li.addEventListener('click', function (e) {
        if (e.target.closest('a')) return;
        a.click();
      });
      /* The entry's share of the sidebar grows with the chapter's size. */
      li.style.setProperty('--share', String(Math.max(1, figs.length)));
      if (figs.length) li.appendChild(stripe(figs));
      list.appendChild(li);
      links[ch.id] = a;
      chapterRecs.push({ el: ch, link: a, num: num ? num.textContent : String(i + 1), figs: figs, done: false });
    });
  }

  /* ---- each chapter title carries one button for every hunk in the chapter, across all
     its beats, so a reader who has read a whole topic marks it in one press. ---- */
  chapterRecs.forEach(function (rec) {
    var h2 = rec.el.querySelector(':scope > h2');
    if (!h2 || !rec.figs.length) return;
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'seen group';
    b.addEventListener('click', function () { mark(rec.figs, !allSeen(rec.figs), true); });
    h2.appendChild(b);
    painters.push(function () {
      var all = allSeen(rec.figs), n = countSeen(rec.figs), total = rec.figs.length;
      b.textContent = all
        ? (total === 1 ? '✓ viewed' : 'All ' + total + ' viewed')
        : (total === 1 ? 'Mark viewed' : 'Mark all ' + total + ' viewed' + (n ? ' (' + n + ' done)' : ''));
      b.setAttribute('aria-pressed', all ? 'true' : 'false');
    });
  });

  painters.push(function () {
    chapterRecs.forEach(function (rec) {
      var c = rec.link.querySelector('.c');
      var need = owed(rec.figs);
      c.textContent = need.length ? countSeen(need) + '/' + need.length : '';
      rec.link.classList.toggle('done', rec.figs.length > 0 && finished(rec.figs));
    });
    var bar = document.querySelector('.progress i'), need = owed(hunks);
    if (bar) bar.style.setProperty('--progress', (need.length ? 100 * countSeen(need) / need.length : 100) + '%');
  });

  /* ---- the reading-mode cards under the summary. Each card's count says how much is
     left to read in that mode; the tooltip says exactly what it folds. The sidebar head
     names the current mode. ---- */
  function level(f) { return f.getAttribute('data-level') || '1'; }
  /* What a mode shows, as a table: code and tests against the five levels, a filled square
     for a level that stays open, a dashed outline for one it folds. */
  function matrix(name, folded) {
    var names = ['skip', 'read', 'note', 'fishy', 'hot'];
    var rows = [['Code', 'code'], ['Tests', 'tests']].map(function (row) {
      return '<tr><th>' + row[0] + '</th>' + names.map(function (_, i) {
        var off = i <= MODES[name][row[1]];
        return '<td><span class="sq l' + i + (off ? ' off' : '') + '" aria-label="' + (off ? 'folded' : 'open') + '"></span></td>';
      }).join('') + '</tr>';
    });
    return '<table class="matrix"><tr><th></th>' + names.map(function (l) { return '<th>' + l + '</th>'; }).join('') + '</tr>'
      + rows.join('') + '</table><p>Outlined levels open folded and don\u2019t count as left to read: '
      + folded + ' of ' + hunks.length + ' hunks here.</p>';
  }
  [].slice.call(document.querySelectorAll('button.mode')).forEach(function (b) {
    var name = b.getAttribute('data-mode');
    if (!MODES[name]) return;
    var was = mode;
    mode = name;
    var n = hunks.filter(aside).length;
    var left = hunks.filter(function (f) { return !aside(f); });
    mode = was;
    var count = b.querySelector('.count');
    if (count) count.textContent = left.length + ' hunk' + (left.length === 1 ? '' : 's') + ' \u00b7 '
      + left.reduce(function (sum, f) { return sum + lines(f); }, 0) + ' lines';
    tooltip(b, matrix(name, n), 'below');
    b.addEventListener('click', function () {
      if (mode === name) return;
      mode = name;
      store.set(modeKey, name);
      hunks.forEach(function (f) { if (!seen(f)) collapse(f, aside(f)); });
      repaint();
    });
    painters.push(function () { b.setAttribute('aria-pressed', mode === name ? 'true' : 'false'); });
  });
  var current = document.querySelector('#nav .current-mode');
  if (current) painters.push(function () {
    var on = document.querySelector('button.mode[data-mode="' + mode + '"] b');
    current.textContent = on ? on.textContent : '';
  });

  /* ---- the summary's tabs: one panel at a time, the first open. ---- */
  [].forEach.call(document.querySelectorAll('.tabs'), function (box) {
    var tabs = [].slice.call(box.querySelectorAll('[role="tab"]'));
    function show(tab) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute('aria-selected', on ? 'true' : 'false');
        t.tabIndex = on ? 0 : -1;
        var panel = document.getElementById(t.getAttribute('aria-controls'));
        if (panel) panel.hidden = !on;
      });
    }
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { show(t); });
      t.addEventListener('keydown', function (e) {
        var step = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
        if (!step) return;
        var next = tabs[(i + step + tabs.length) % tabs.length];
        show(next);
        next.focus();
      });
    });
    if (tabs.length) show(tabs[0]);
  });

  var reset = nav && nav.querySelector('.reset');
  if (reset) reset.addEventListener('click', function () { mark(hunks, false); });
  var themer = document.querySelector('button.theme');
  if (themer) themer.addEventListener('click', toggleTheme);

  /* ---- finishing a chapter. A reader marking hunks viewed loses track of what is left
     and scrolls up and down to find it. So when the last hunk of a chapter is marked, a
     flash says which chapter is done and how many remain, and the page moves on to the
     next chapter that still has unviewed hunks. When the last one is done, the flash says
     so and the page returns to the top. Only `mark()` announces, so marks restored on
     load never do, and unmarking cannot complete anything. ---- */
  var flashBox, flashTimer;
  function flash(title, line, done, brief) {
    if (!flashBox) {
      var wrap = document.createElement('div');
      wrap.className = 'flash';
      wrap.setAttribute('role', 'status');
      flashBox = document.createElement('div');
      flashBox.className = 'box';
      wrap.appendChild(flashBox);
      document.body.appendChild(wrap);
    }
    flashBox.innerHTML = '<b></b><span></span>';
    flashBox.firstChild.textContent = title;
    flashBox.lastChild.textContent = line;
    flashBox.parentNode.classList.add('on');
    flashBox.parentNode.classList.toggle('done', !!done);
    flashBox.parentNode.classList.toggle('brief', !!brief);
    clearTimeout(flashTimer);
    flashTimer = setTimeout(function () { flashBox.parentNode.classList.remove('on'); }, brief ? 1500 : 3000);
  }

  /* ---- copying a reference: the reader wants to talk about a place in the code, so a
     copy says in a brief flash exactly what went to the clipboard. The async clipboard
     needs a secure context; elsewhere a hidden textarea and execCommand do it. ---- */
  function copy(text, ln) {
    function done(ok) {
      flash(ok ? 'Copied' : 'Could not copy', text, false, true);
      if (ok && ln) {
        ln.classList.remove('copied');
        void ln.offsetWidth;   // restart the animation on a second click
        ln.classList.add('copied');
      }
    }
    function fallback() {
      var ta = document.createElement('textarea'), ok = false;
      ta.value = text;
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      try { ok = document.execCommand('copy'); } catch (e) {}
      ta.remove();
      done(ok);
    }
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(function () { done(true); }, fallback);
    } else fallback();
  }
  /* A few seconds of falling emoji when the whole tour is done. */
  function party() {
    var wrap = document.createElement('div');
    wrap.className = 'party';
    wrap.setAttribute('aria-hidden', 'true');
    var glyphs = ['🥳', '🎉', '👏', '🎈', '🍻', '⭐', '🎊', '✨'];
    for (var i = 0; i < 40; i++) {
      var g = document.createElement('span');
      g.textContent = glyphs[i % glyphs.length];
      g.style.setProperty('--x', (Math.random() * 100) + 'vw');
      g.style.setProperty('--delay', (Math.random() * 1.2) + 's');
      g.style.setProperty('--dur', (2.2 + Math.random() * 1.3) + 's');
      g.style.setProperty('--size', (22 + Math.random() * 18) + 'px');
      wrap.appendChild(g);
    }
    document.body.appendChild(wrap);
    setTimeout(function () { wrap.remove(); }, 4000);
  }
  function announce(delta, marked) {
    if (delta.completed.length && !delta.remaining.length) {
      flash('All chapters done', 'Tour completed', true);
      party();
      window.scrollTo({ top: 0, behavior: 'smooth' });
      return;
    }
    if (delta.completed.length) {
      var last = delta.completed[delta.completed.length - 1];
      flash('Chapter ' + last.num + ' done', delta.remaining.length + ' remaining');
    }
    if (!marked) return;
    /* Move on to the next unviewed hunk after the last one marked, skip hunks aside, so
       the reader never hunts; only when nothing after it is left, start again from the top. A hunk that
       opens its beat is shown with the beat's prose, and one that opens its chapter with
       the chapter's title. */
    var after = Math.max.apply(null, marked.map(function (f) { return hunks.indexOf(f); }));
    var next = null;
    function open(f) { return !seen(f) && !aside(f); }
    for (var i = after + 1; i < hunks.length && !next; i++) if (open(hunks[i])) next = hunks[i];
    for (var j = 0; j < hunks.length && !next; j++) if (open(hunks[j])) next = hunks[j];
    if (!next) return;
    var target = next, beat = next.closest('section.beat'), ch = next.closest('section.chapter');
    if (beat && beat.querySelector('figure.hunk') === next) {
      target = beat;
      if (ch && ch.querySelector('figure.hunk') === next) target = ch;
    }
    target.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  /* First paint: every widget shows the restored state, every chapter record learns
     whether it is already done. Nothing is announced, because nothing was marked. */
  repaint();

  /* ---- which chapter am I in ---- */
  if (window.IntersectionObserver && chapters.length) {
    var visible = {};
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { visible[e.target.id] = e.isIntersecting; });
      var current = null;
      for (var i = 0; i < chapters.length; i++) {
        if (visible[chapters[i].id]) current = chapters[i].id;
      }
      Object.keys(links).forEach(function (id) {
        var li = links[id].parentNode;
        if (id === current) li.setAttribute('aria-current', 'true');
        else li.removeAttribute('aria-current');
      });
      if (current && links[current]) {
        var a = links[current], box = list.getBoundingClientRect(), r = a.getBoundingClientRect();
        if (r.top < box.top || r.bottom > box.bottom) {
          a.scrollIntoView({ block: 'nearest' });
        }
      }
    }, { rootMargin: '-10% 0px -70% 0px' });
    chapters.forEach(function (ch) { spy.observe(ch); });
  }

  /* ---- highlight lazily. A 200-hunk tour should open instantly rather than
     tokenising code nobody has scrolled to. ---- */
  var blocks = [].slice.call(document.querySelectorAll('pre.diff > code'));

  /* Wrap every line of a highlighted block in its own span, splitting tokens that span
     lines and reopening them on the next line, so a line can be styled on its own. Prism
     keeps every newline as text, so line N of the hunk is the Nth wrapper. Every block
     is wrapped: the first and last line paint the block's vertical padding in their own
     background, and the marks address lines by number. */
  function wrapLines(code) {
    var html = code.innerHTML, out = '<span class="ln">', open = [];
    var re = /<\/span>|<span\b[^>]*>|\n|[^<\n]+/g, tokens = [], m;
    while ((m = re.exec(html))) tokens.push(m[0]);
    for (var i = 0; i < tokens.length; i++) {
      var t = tokens[i];
      if (t === '\n') {
        /* Prism ends a run's span right after its last newline. Close those spans here,
           before the chain is reopened, or the next line would begin with an empty span
           of the previous run and be styled as part of it. */
        out += '\n';
        while (tokens[i + 1] === '</span>' && open.length) { open.pop(); out += '</span>'; i++; }
        out += open.map(function () { return '</span>'; }).join('') + '</span>';
        out += '<span class="ln">' + open.join('');
      } else if (t === '</span>') { open.pop(); out += t; }
      else if (t.charAt(0) === '<') { open.push(t); out += t; }
      else out += t;
    }
    code.innerHTML = out + '</span>';
    var last = code.lastElementChild;
    if (last && last.className === 'ln' && !last.textContent) last.remove();
  }
  function markLines(fig, code) {
    var focus = fig.getAttribute('data-focus'), dim = fig.getAttribute('data-dim');
    if (!focus && !dim) return;
    var lines = [].slice.call(code.querySelectorAll(':scope > .ln'));
    function apply(spec, cls) {
      (spec || '').split(',').forEach(function (range) {
        var parts = range.trim().split('-'), from = +parts[0], to = +(parts[1] || parts[0]);
        for (var n = from; n <= to; n++) if (lines[n - 1]) lines[n - 1].classList.add(cls);
      });
    }
    apply(dim, 'dim');
    apply(focus, 'focus');
    lines.forEach(function (ln) { if (ln.classList.contains('dim')) hoverDim(ln); });
  }

  /* Hovering a dimmed line lifts its whole run, the adjacent dimmed lines, back to full
     strength, so a reader who wants to read it after all can. The run is found from the
     siblings each time; there is no container for it. Moving between two lines of the same
     run fires a leave and an enter too, so the leave looks at where the pointer went. */
  function dimRun(ln) {
    var run = [ln], p = ln, n = ln;
    while ((p = p.previousElementSibling) && p.classList.contains('dim')) run.unshift(p);
    while ((n = n.nextElementSibling) && n.classList.contains('dim')) run.push(n);
    return run;
  }
  function hoverDim(ln) {
    ln.addEventListener('mouseenter', function () {
      dimRun(ln).forEach(function (l) { l.classList.add('lit'); });
    });
    ln.addEventListener('mouseleave', function (e) {
      var to = e.relatedTarget && e.relatedTarget.closest ? e.relatedTarget.closest('.ln.dim') : null;
      var run = dimRun(ln);
      if (to && run.indexOf(to) >= 0) return;
      run.forEach(function (l) { l.classList.remove('lit'); });
    });
  }
  /* ---- the rail: a click at the left edge of a code line copies that line's place,
     path:line in the new file, or the old file's number for a removed line. Numbers are
     counted when clicked, from where the hunk starts and from the lines grown around it,
     so they stay right however far the hunk has grown. ---- */
  function lineRef(fig, ln) {
    var loc = fig.getAttribute('data-loc') || '', path = loc.replace(/:\d+$/, '');
    var lines = [].slice.call(ln.parentNode.children);
    var count = lines[0].classList.contains('grown')
      ? +fig.getAttribute('data-from')
      : +(fig.getAttribute('data-from0') || fig.getAttribute('data-new'));
    var old = +fig.getAttribute('data-old');
    for (var i = 0; i < lines.length; i++) {
      var l = lines[i], sign = l.textContent.charAt(0), grown = l.classList.contains('grown');
      var here = l === ln;
      if (sign === '\\') { if (here) return null; continue; }
      if (sign === '-') {
        if (here) return grown ? null : path + ':' + old + ' (before the change)';
        if (!grown) old++;
        continue;
      }
      if (here) return path + ':' + count;
      count++;
      if (!grown && sign === ' ') old++;
    }
    return null;
  }
  document.addEventListener('click', function (e) {
    var ln = e.target.closest && e.target.closest('figure.hunk pre.diff .ln');
    if (!ln || ln.classList.contains('elsewhere')) return;
    var rail = parseFloat(getComputedStyle(ln, '::after').width) || 0;
    if (e.clientX - ln.getBoundingClientRect().left > rail) return;
    var fig = ln.closest('figure.hunk'), ref = fig.hasAttribute('data-new') && lineRef(fig, ln);
    if (ref) copy(ref, ln);
  });

  /* The legend's example hunk is static, so its faded lines get their hover here. */
  [].forEach.call(document.querySelectorAll('.marks-demo .ln.dim'), hoverDim);

  /* ---- key concepts: each chapter carries popovers explaining the names its worker
     picked. Every occurrence of such a name in the chapter's code and code spans gets a
     faint underline, and a click opens the explanation tethered to it. A name matches
     only as a whole identifier, a longer name wins over a shorter one inside it, and in code
     only in files of the concept's own language family. ---- */
  var conceptsBy = new Map();
  [].forEach.call(document.querySelectorAll('section.chapter'), function (ch) {
    var pops = [].slice.call(ch.querySelectorAll('.concepts > [popover]'));
    if (pops.length) conceptsBy.set(ch, { pops: pops, byLang: {} });
  });
  /* The pattern for one chapter and one language: the concepts whose family holds the
     language, or all of them for prose, which has none. */
  function conceptsFor(ch, lang) {
    var c = ch && conceptsBy.get(ch);
    if (!c) return null;
    var key = lang || '';
    if (!(key in c.byLang)) {
      var byName = {};
      c.pops.forEach(function (p) {
        var langs = p.getAttribute('data-langs');
        if (!lang || !langs || langs.split(' ').indexOf(lang) >= 0) byName[p.getAttribute('data-name')] = p;
      });
      var names = Object.keys(byName).sort(function (a, b) { return b.length - a.length; });
      var alt = names.map(function (n) { return n.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }).join('|');
      var re = null;
      try { if (names.length) re = new RegExp('(?<![\\w$])(?:' + alt + ')(?![\\w$])', 'g'); } catch (e) {}
      c.byLang[key] = re && { byName: byName, re: re };
    }
    return c.byLang[key];
  }

  /* Wraps every match under `root` in .cref spans. A match can run across several text
     nodes, as Prism splits `Foo::Bar` into tokens; each piece gets its own span. */
  function underline(root, ch) {
    var lang = /\blanguage-diff-(\S+)/.exec(root.className), c = conceptsFor(ch, lang ? lang[1] : '');
    if (!c) return;
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), nodes = [], text = '', t;
    while ((t = walker.nextNode())) {
      if (t.parentNode.closest('.cref')) continue;
      nodes.push({ node: t, at: text.length });
      text += t.nodeValue;
    }
    var hits = [], m;
    c.re.lastIndex = 0;
    while ((m = c.re.exec(text))) hits.push([m.index, m.index + m[0].length, c.byName[m[0]]]);
    /* Back to front, so splitting a node never moves the offsets still to come. */
    for (var i = hits.length - 1; i >= 0; i--) {
      for (var j = nodes.length - 1; j >= 0; j--) {
        var nd = nodes[j], a = Math.max(hits[i][0], nd.at), b = Math.min(hits[i][1], nd.at + nd.node.nodeValue.length);
        if (a >= b) continue;
        var piece = nd.node;
        if (b - nd.at < piece.nodeValue.length) piece.splitText(b - nd.at);
        if (a > nd.at) piece = piece.splitText(a - nd.at);
        var span = document.createElement('span');
        span.className = 'cref';
        span.setAttribute('data-concept', hits[i][2].id);
        piece.parentNode.insertBefore(span, piece);
        span.appendChild(piece);
      }
    }
  }

  /* One anchor at a time: the clicked reference carries the anchor name the popovers are
     positioned against. Where showPopover takes a source, that also tethers it. */
  var anchored = null;
  document.addEventListener('click', function (e) {
    var ref = e.target.closest && e.target.closest('.cref');
    if (!ref) return;
    var pop = document.getElementById(ref.getAttribute('data-concept'));
    if (!pop) return;
    e.preventDefault();
    e.stopPropagation();
    if (pop.matches(':popover-open') && anchored === ref) { pop.hidePopover(); return; }
    if (anchored) anchored.style.anchorName = '';
    anchored = ref;
    ref.style.anchorName = '--concept';
    if (pop.matches(':popover-open')) pop.hidePopover();
    try { pop.showPopover({ source: ref }); } catch (err) { try { pop.showPopover(); } catch (err2) {} }
  }, true);
  [].forEach.call(document.querySelectorAll('section.chapter'), function (ch) {
    if (!conceptsBy.has(ch)) return;
    [].forEach.call(ch.querySelectorAll('code'), function (code) {
      if (!code.closest('pre, .concepts')) underline(code, ch);
    });
  });

  function light(el) {
    if (el.classList.contains('highlighted')) return;
    el.classList.add('highlighted');
    if (window.Prism) {
      try { Prism.highlightElement(el); } catch (e) {}
    }
    wrapLines(el);
    underline(el, el.closest('section.chapter'));
    var fig = el.closest('figure.hunk');
    if (fig) markLines(fig, el);
  }

  if (window.IntersectionObserver) {
    var near = new IntersectionObserver(function (entries, obs) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        obs.unobserve(e.target);
        light(e.target);
      });
    }, { rootMargin: '900px 0px' });
    blocks.forEach(function (el) { near.observe(el); });
  } else {
    blocks.forEach(light);
  }

  /* ---- grow buttons: a hunk can show more of its file above and below, like on
     GitHub. The assembler embeds each changed file once, as it is at the toured tip, and
     gives every hunk its range in it (data-from, data-to). Grown lines join the hunk's
     own diff as unchanged lines, inserted as new line elements before or after the
     existing ones, so the focus and dim marks on those keep their places. A grown line
     that another hunk changed is marked, since it shows the new code as if unchanged. ---- */
  var sources = {};
  [].forEach.call(document.querySelectorAll('script[type="embedded-source-file"]'), function (tag) {
    var text = JSON.parse(tag.textContent), lines = text.split('\n');
    if (lines.length && lines[lines.length - 1] === '') lines.pop();
    /* Other hunks' changes, placed in the new file: which lines they added, and which
       removed lines stood before a given line. */
    var added = {}, removed = {};
    JSON.parse(tag.getAttribute('data-changes') || '[]').forEach(function (c) {
      if (c[1] === '+') added[c[0]] = c[3];
      else (removed[c[0]] = removed[c[0]] || []).push([c[2], c[3]]);
    });
    sources[tag.getAttribute('data-path')] = { lines: lines, added: added, removed: removed };
  });
  var STEP = 20;

  function grownLines(code, texts) {
    var pre = document.createElement('pre'), tmp = document.createElement('code');
    pre.className = code.parentNode.className;
    tmp.className = code.className.replace(/\bhighlighted\b/, '');
    tmp.textContent = texts.join('\n') + '\n';
    pre.appendChild(tmp);
    if (window.Prism) { try { Prism.highlightElement(tmp); } catch (e) {} }
    wrapLines(tmp);
    underline(tmp, code.closest('section.chapter'));
    return [].slice.call(tmp.querySelectorAll(':scope > .ln'));
  }

  function grow(fig, up, all) {
    var code = fig.querySelector('pre.diff > code'), src = sources[fig.getAttribute('data-path')];
    if (!code || !src) return;
    light(code);
    var from = +fig.getAttribute('data-from'), to = +fig.getAttribute('data-to');
    var a, b;
    if (up) { b = from - 1; a = all ? 1 : Math.max(1, b - STEP + 1); }
    else { a = to + 1; b = all ? src.lines.length : Math.min(src.lines.length, a + STEP - 1); }
    if (a > b) return;
    /* Lines another hunk changed show as that hunk's diff shows them: added lines with
       a plus, removed lines put back with a minus where they stood. */
    var own = fig.id.replace(/-\d+$/, ''), texts = [], owners = [];
    function other(id) { return id && id !== own ? id : null; }
    for (var n = a; n <= b; n++) {
      (src.removed[n] || []).forEach(function (r) {
        if (other(r[1])) { texts.push('-' + r[0]); owners.push(r[1]); }
      });
      var by = other(src.added[n]);
      texts.push((by ? '+' : ' ') + src.lines[n - 1]);
      owners.push(by);
    }
    if (b === src.lines.length) (src.removed[b + 1] || []).forEach(function (r) {
      if (other(r[1])) { texts.push('-' + r[0]); owners.push(r[1]); }
    });
    var lns = grownLines(code, texts);
    lns.forEach(function (ln, i) {
      ln.classList.add('grown');
      if (!owners[i]) return;
      ln.classList.add('elsewhere');
      ln.title = 'Changed in another hunk; click to go there';
      ln.addEventListener('click', function () { location.hash = '#' + owners[i]; });
    });
    var anchor = up ? code.firstChild : null;
    lns.forEach(function (ln) { code.insertBefore(ln, anchor); });
    if (up) fig.setAttribute('data-from', a); else fig.setAttribute('data-to', b);
    paintGrow(fig);
  }

  function paintGrow(fig) {
    var src = sources[fig.getAttribute('data-path')];
    var from = +fig.getAttribute('data-from'), to = +fig.getAttribute('data-to');
    var above = from - 1, below = src.lines.length - to;
    /* A bar with nothing left to show goes away: the top one once line 1 is shown, the
       bottom one once the last line is. */
    fig.querySelector('.ctx').hidden = above <= 0;
    fig.querySelector('.grow.down').hidden = below <= 0;
    /* The header button shows the whole file, or, once the whole file is shown, returns
       the hunk to its own lines. It only disappears when the hunk is the whole file. */
    var all = fig.querySelector('figcaption button.all');
    var from0 = +fig.getAttribute('data-from0'), to0 = +fig.getAttribute('data-to0');
    all.hidden = from0 <= 1 && to0 >= src.lines.length;
    var full = above <= 0 && below <= 0;
    var label = full ? 'Show only the changed lines' : 'Show the whole file';
    all.innerHTML = icon(full ? 'fold' : 'all');
    all.title = label;
    all.setAttribute('aria-label', label);
    /* The bar names the declaration until the hunk has grown; from then on it names the
       lines it shows, which is what a reader who grew it wants to know. */
    var bar = fig.querySelector('.ctx .label');
    bar.textContent = fig.getAttribute('data-grown') ? 'Lines ' + from + '–' + to : fig.getAttribute('data-decl');
  }

  [].forEach.call(document.querySelectorAll('figure.hunk[data-path]'), function (fig) {
    var pre = fig.querySelector('pre.diff'), ctx = fig.querySelector('.ctx');
    if (!pre || !ctx || !sources[fig.getAttribute('data-path')]) return;
    function step(up, all) { fig.setAttribute('data-grown', '1'); grow(fig, up, all); }
    /* The hunk's own range and declaration, to return to. */
    fig.setAttribute('data-from0', fig.getAttribute('data-from'));
    fig.setAttribute('data-to0', fig.getAttribute('data-to'));
    fig.setAttribute('data-decl', fig.querySelector('.ctx .label').textContent);
    function shrink() {
      [].forEach.call(fig.querySelectorAll('pre.diff > code > .ln.grown'), function (ln) { ln.remove(); });
      fig.setAttribute('data-from', fig.getAttribute('data-from0'));
      fig.setAttribute('data-to', fig.getAttribute('data-to0'));
      fig.removeAttribute('data-grown');
      paintGrow(fig);
    }
    /* After a step, the bar the reader clicked stays in reach for the next one; once it
       has gone, because nothing is left in that direction, the line it reached does. */
    function keep(bar, line) {
      var target = bar.hidden ? line() : bar;
      /* Instantly: during a smooth scroll the icon would slide away from the pointer. */
      if (target) target.scrollIntoView({ block: 'nearest', behavior: 'instant' });
    }
    function lines() { return fig.querySelectorAll('pre.diff > code > .ln'); }
    ctx.insertBefore(iconButton('up', 'Show ' + STEP + ' more lines above', function () {
      step(true, false);
      keep(ctx, function () { return lines()[0]; });
    }), ctx.firstChild);
    var bar = document.createElement('div');
    bar.className = 'grow down';
    bar.appendChild(iconButton('down', 'Show ' + STEP + ' more lines below', function () {
      step(false, false);
      keep(bar, function () { var l = lines(); return l[l.length - 1]; });
    }));
    pre.parentNode.insertBefore(bar, pre.nextSibling);
    var cap = fig.querySelector('figcaption'), where = cap && cap.querySelector('.where');
    if (where) where.parentNode.insertBefore(iconButton('all', 'Show the whole file', function () {
      var src = sources[fig.getAttribute('data-path')];
      if (+fig.getAttribute('data-from') <= 1 && +fig.getAttribute('data-to') >= src.lines.length) { shrink(); return; }
      collapse(fig, false); step(true, true); step(false, true);
    }), cap.querySelector('.tools'));
    paintGrow(fig);
  });

  /* Jumping to a hunk should highlight it even if it is far below the fold, and open
     it if it was collapsed. */
  function lightAt(hash) {
    if (!hash || hash.length < 2) return;
    var t = document.getElementById(hash.slice(1));
    if (!t) return;
    if (t.matches('figure.hunk')) collapse(t, false);
    [].slice.call(t.querySelectorAll('pre > code')).forEach(light);
  }
  addEventListener('hashchange', function () { lightAt(location.hash); });
  lightAt(location.hash);
})();
