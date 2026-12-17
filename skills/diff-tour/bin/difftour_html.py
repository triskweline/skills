"""Fragments + numbered hunks -> one self-contained HTML page.

Imported by difftour.py for `--assemble`; not a script of its own.

Workers write plain fragments: <h2> per topic, <h3> per beat, <p> prose, and a
`<!-- hunk h17 -->` placeholder where a hunk belongs. The placeholder may carry the
hunk's attention level: `<!-- hunk h17 skip -->`, `<!-- hunk h17 note: why -->`,
`<!-- hunk h17 fishy: why -->`, `<!-- hunk h17 hot: why -->`. Everything else on the
page is mechanical and happens here: chapter numbers, ids, the meta line, the
two-column layout, the figures with the real diff bytes, syntax highlighting, the
sidebar with its heat strips. Nothing in this file decides anything about the tour;
it only lays out what the workers wrote.

Standard library only. Works on Python 3.10+.
"""

import datetime
import hashlib
import html
import json
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
ASSETS = os.path.join(SKILL, 'assets')
VENDOR = os.path.join(SKILL, 'vendor', 'prism')

# ------------------------------------------------------------------ languages

# Prism 1.30.0 grammars, in require order. All of them are inlined into every page;
# subsetting would save ~85 KB on a page that is already hundreds of KB.
GRAMMARS = [
    'bash', 'clike', 'c', 'javascript', 'coffeescript', 'cpp', 'csharp', 'css', 'diff',
    'docker', 'elixir', 'ruby', 'markup', 'markup-templating', 'erb', 'go', 'graphql',
    'groovy', 'haml', 'handlebars', 'hcl', 'http', 'ini', 'java', 'json', 'jsx', 'kotlin',
    'less', 'liquid', 'lua', 'makefile', 'markdown', 'nginx', 'perl', 'php', 'powershell',
    'protobuf', 'python', 'r', 'regex', 'rust', 'scala', 'scss', 'sql', 'swift', 'toml',
    'typescript', 'tsx', 'twig', 'yaml',
]

BY_SUFFIX = {
    'js': 'javascript', 'mjs': 'javascript', 'cjs': 'javascript',
    'jsx': 'jsx', 'ts': 'typescript', 'tsx': 'tsx', 'mts': 'typescript',
    'coffee': 'coffeescript',
    'html': 'markup', 'htm': 'markup', 'xml': 'markup', 'svg': 'markup',
    'vue': 'markup', 'xhtml': 'markup', 'plist': 'markup', 'xsd': 'markup',
    'css': 'css', 'scss': 'scss', 'sass': 'scss', 'less': 'less',
    'rb': 'ruby', 'rake': 'ruby', 'gemspec': 'ruby', 'ru': 'ruby',
    'erb': 'erb', 'haml': 'haml',
    'py': 'python', 'pyi': 'python',
    'php': 'php', 'java': 'java', 'kt': 'kotlin', 'kts': 'kotlin',
    'swift': 'swift', 'scala': 'scala', 'sbt': 'scala',
    'groovy': 'groovy', 'gradle': 'groovy',
    'go': 'go', 'rs': 'rust',
    'c': 'c', 'h': 'c', 'cpp': 'cpp', 'cc': 'cpp', 'cxx': 'cpp',
    'hpp': 'cpp', 'hh': 'cpp', 'cs': 'csharp',
    'lua': 'lua', 'pl': 'perl', 'pm': 'perl', 'r': 'r',
    'ex': 'elixir', 'exs': 'elixir',
    'sql': 'sql', 'graphql': 'graphql', 'gql': 'graphql',
    'sh': 'bash', 'bash': 'bash', 'zsh': 'bash', 'ksh': 'bash',
    'ps1': 'powershell', 'psm1': 'powershell',
    'json': 'json', 'jsonc': 'json', 'json5': 'json', 'geojson': 'json',
    'yaml': 'yaml', 'yml': 'yaml', 'toml': 'toml',
    'ini': 'ini', 'cfg': 'ini', 'conf': 'ini', 'properties': 'ini',
    'tf': 'hcl', 'tfvars': 'hcl', 'hcl': 'hcl', 'proto': 'protobuf',
    'md': 'markdown', 'markdown': 'markdown', 'mdx': 'markdown',
    'hbs': 'handlebars', 'twig': 'twig', 'liquid': 'liquid',
    'http': 'http', 'diff': 'diff', 'patch': 'diff',
}

BY_NAME = {
    'dockerfile': 'docker', 'containerfile': 'docker',
    'makefile': 'makefile', 'gnumakefile': 'makefile', 'rakefile': 'ruby',
    'gemfile': 'ruby', 'guardfile': 'ruby', 'brewfile': 'ruby',
    'vagrantfile': 'ruby', 'podfile': 'ruby', 'capfile': 'ruby',
    'nginx.conf': 'nginx',
}

SHEBANG = re.compile(r'^[+ ]?#!.*?\b(bash|sh|zsh|ruby|python[\d.]*|node|perl|lua)\b')
SHEBANG_LANG = {'sh': 'bash', 'zsh': 'bash', 'bash': 'bash', 'ruby': 'ruby',
                'node': 'javascript', 'perl': 'perl', 'lua': 'lua'}


def language_of(path, body):
    """The Prism language for a path, or 'none'. `body` is the hunk's lines, for a shebang."""
    name = path.rsplit('/', 1)[-1].lower()
    if name in BY_NAME:
        return BY_NAME[name]
    if '.' in name:
        for part in reversed(name.split('.')):
            if part in BY_SUFFIX:
                return BY_SUFFIX[part]
        return 'none'
    for line in body[1:4]:
        m = SHEBANG.match(line)
        if m:
            word = m.group(1)
            return SHEBANG_LANG.get(word, 'python' if word.startswith('python') else 'none')
    return 'none'


def prism_bundle():
    parts = ['window.Prism = window.Prism || {}; window.Prism.manual = true;']
    for name in ['core'] + GRAMMARS + ['diff-highlight']:
        path = os.path.join(VENDOR, 'prism-%s.min.js' % name)
        if os.path.exists(path):
            with open(path, encoding='utf-8') as f:
                parts.append(f.read().rstrip())
    return '\n'.join(parts)


# ------------------------------------------------------------------ fragments

PLACEHOLDER = re.compile(
    r'<!--\s*hunk\s+(h\d+)(?:\s+(skip|note|fishy|hot)\b\s*:?\s*(.*?))?\s*-->', re.S | re.I)

# Attention levels, low to high. The number is what the page sorts and filters by.
LEVELS = {'skip': 0, None: 1, 'note': 2, 'fishy': 3, 'hot': 4}
LEVEL_NAME = dict((n, name) for name, n in LEVELS.items())

# A flag: one reason for a hunk's level, written after its placeholder, e.g.
# `<!-- fishy: … -->` or `<!-- note taste: … -->`. The hunk takes its highest flag's level.
# Behaviour flags are about what the code does, taste flags about how it is built; the family
# changes only the label. The placeholder's own inline reason, `<!-- hunk h3 fishy: … -->`,
# counts as a behaviour flag.
FLAG = re.compile(r'<!--\s*(read|note|fishy|hot)(\s+taste)?\s*:((?:(?!<!--).)*?)-->', re.S | re.I)
FLAG_LEVEL = {'read': 1, 'note': 2, 'fishy': 3, 'hot': 4}
FLAG_LABEL = {
    ('note', 'behaviour'): 'Decide',
    ('fishy', 'behaviour'): 'Weird',
    ('hot', 'behaviour'): 'Costly if wrong',
    ('read', 'taste'): 'Nit',
    ('note', 'taste'): 'Debt',
    ('fishy', 'taste'): 'Tar pit',
}
WRAPPERS = re.compile(r'</?(?:section|article|main|body|html|head|div)\b[^>]*>|<!doctype[^>]*>', re.I)
NUMBERING = re.compile(r'^\s*\d+(?:\.\d+)*[.):]?\s+')
H1 = re.compile(r'<h1[^>]*>(.*?)</h1>', re.S | re.I)
H2 = re.compile(r'<h2[^>]*>(.*?)</h2>', re.S | re.I)
H3 = re.compile(r'<h3[^>]*>(.*?)</h3>', re.S | re.I)


def _title(raw):
    return NUMBERING.sub('', raw.strip(), count=1).strip()


def _prose(raw):
    """Worker prose, passed through. A worker that wrote bare paragraphs instead of
    <p> still gets paragraphs."""
    text = raw.strip()
    if not text:
        return ''
    if not re.search(r'<(p|ul|ol|pre|blockquote|table|h\d)\b', text, re.I):
        text = '\n'.join('<p>%s</p>' % para.strip()
                         for para in re.split(r'\n\s*\n', text) if para.strip())
    return text


# A line mark: `<!-- focus: ...lines... -->` or `<!-- dim @9: ...lines... -->`, written
# directly after a hunk placeholder. The block is the quoted lines of the hunk to mark;
# `@N` is an optional guess at the first line's number, used only to break a tie. A block
# cannot contain "<!--": a mark that seems to is one that was never closed.
MARK = re.compile(r'<!--\s*(focus|dim)(?:\s*@\s*(\d+))?\s*:((?:(?!<!--).)*?)-->', re.S | re.I)
SENTINEL = re.compile(r'<!--mark:(\d+)-->')
_MARKS = {}      # sentinel number -> (kind, hint, block), or ('invalid', None, message)
_PROBLEMS = []   # mark problems found where no hunk can own them (the intro fragment)
_CONCEPT_PROBLEMS = []   # concepts comments found outside any chapter


def _extract_marks(text):
    """Replace every mark with a sentinel before the fragment is split at headings and
    placeholders, so a quoted line that looks like a heading or a placeholder cannot
    derail the parse. Badly formed marks become 'invalid' sentinels, which are reported
    and never shown."""
    def store(entry):
        n = len(_MARKS) + 1
        _MARKS[n] = entry
        return '<!--mark:%d-->' % n

    text = MARK.sub(lambda m: store((m.group(1).lower(), int(m.group(2)) if m.group(2) else None, m.group(3))), text)
    # A block that contained "-->" ended there; what followed it up to the real "-->" now
    # sits in the open, right after the sentinel.
    text = re.sub(r'(<!--mark:\d+-->)([^<]*?-->)',
                  lambda m: m.group(1) + store(('invalid', None,
                      'a quoted line contained "-->", which ends the comment early; the mark covers only the lines before it')),
                  text)
    # What is left of "<!-- focus" or "<!-- dim" is a closed comment without a colon, or a
    # comment never closed. The latter would swallow the page up to the layout's own
    # closing marker, so it is cut at the next placeholder or heading.
    def stray(m):
        if m.group(1) is not None:
            return store(('invalid', None, 'a focus/dim comment without a colon was ignored'))
        return store(('invalid', None,
                      'a focus/dim comment was never closed with -->; it and the text after it, up to the next placeholder or heading, were dropped'))
    text = re.sub(r'<!--\s*(?:focus|dim)\b(?:(?:(?!<!--).)*?(-->)|.*?(?=<!--\s*hunk|<h[23]\b|\Z))', stray, text, flags=re.S | re.I)
    return text


def _take_marks(text):
    """-> (text without sentinels, the marks they stood for)."""
    marks = [_MARKS[int(n)] for n in SENTINEL.findall(text)]
    return SENTINEL.sub('', text), marks


def _take_flags(text):
    """-> (text without flag comments, [(level, family, explanation)], problems)."""
    flags, problems = [], []

    def take(m):
        level, family = m.group(1).lower(), 'taste' if m.group(2) else 'behaviour'
        if (level, family) in FLAG_LABEL:
            flags.append((level, family, m.group(3).strip()))
        else:
            problems.append('a "%s%s" flag does not exist and was ignored' % (level, ' taste' * (family == 'taste')))
        return ''
    return FLAG.sub(take, text), flags, problems


def _beat(title, raw):
    """One beat: its own prose, then (hunk id, level, flags, note prose, marks) items."""
    parts = PLACEHOLDER.split(raw)
    items = []
    for i in range(1, len(parts), 4):
        placed = parts[i + 1].lower() if parts[i + 1] else None
        rest, flags, problems = _take_flags(parts[i + 3])
        rest, marks = _take_marks(rest)
        if placed in FLAG_LEVEL:
            flags.insert(0, (placed, 'behaviour', (parts[i + 2] or '').strip()))
        level = LEVEL_NAME[max([0 if placed == 'skip' else 1] + [FLAG_LEVEL[f[0]] for f in flags])]
        marks += [('invalid', None, problem) for problem in problems]
        items.append((parts[i], level, flags, _prose(rest), marks))
    say, strays = _take_marks(parts[0])
    say, loose, _ = _take_flags(say)
    if strays or loose:
        # A mark or flag before the first placeholder belongs to no hunk: reported, not shown.
        items.insert(0, (None, None, [], '', [('invalid', None, 'a %s comment stood before any placeholder and was ignored'
                                               % ('focus/dim' if strays else 'flag'))]))
    return {'title': _title(title) if title else '', 'say': _prose(say), 'items': items}


def _norm(line):
    return ' '.join(line.split())


MOVED_MIN = 3    # moved lines a run needs before the script dims it; the marker's hint uses the same floor
GAP = '[...]'   # alone on a line inside a block: "from the lines above to the lines below"


def _find(quoted, body, lo=0, hint=None, nearest=False):
    """Where a quoted block starts in the body (0-based), searching from `lo`, or (None,
    why). Two passes: the block as quoted, then with a leading diff column stripped. Only
    the second pass tolerates a worker copying the +/- column; trying both at once made a
    YAML "- item" match the body line "item" as well. Several matches take the one nearest
    the `hint`, or with `nearest` the first one from `lo`, which is how the tail of a
    `[...]` range finds the `end` that closes its run."""
    n = len(quoted)
    exact = [{'\\'} if q.strip().startswith('\\') else {_norm(q), _norm(html.unescape(q))} for q in quoted]
    stripped = [{_norm(q[1:]), _norm(html.unescape(q[1:]))} if q[:1] in '+- ' and not q.strip().startswith('\\') else set(forms)
                for q, forms in zip(quoted, exact)]
    def windows(forms):
        return [w for w in range(lo, len(body) - n + 1)
                if all(body[w + k] in forms[k] for k in range(n))]
    starts = windows(exact) or windows(stripped)
    if not starts:
        return None, 'quoted block not found (%d line%s, starts "%s")' % (n, '' if n == 1 else 's', quoted[0].strip()[:40])
    if len(starts) > 1 and not nearest:
        if hint is None:
            return None, 'quoted block matches %d times at lines %s and carries no @N; dropped' % (
                len(starts), ', '.join(str(w + 1) for w in starts))
        return min(starts, key=lambda w: abs(w + 1 - hint)), None
    return starts[0], None


def resolve_marks(h, marks):
    """Turn quoted blocks into hunk-relative line ranges: {'focus': [(a, b)], 'dim': [...]}.
    Body lines are compared without their diff prefix and with whitespace collapsed; a
    quoted line may carry the prefix or not. A block that matches once is that range. A
    block that matches several times takes the match nearest the `@N` hint, or is dropped
    when there is no hint. A block that matches nowhere is dropped. A block with a `[...]`
    line runs from the lines above it to the lines below it, the tail being the first match
    below the head. Lines git found moved from elsewhere (h.moved) are dimmed without any
    mark. Dropped marks are returned as messages so the assembler can report them."""
    # The "\\ No newline at end of file" marker is a body line too; it is matched by any
    # quoted line that starts with a backslash, since nobody types it out exactly.
    body = ['\\' if l.startswith('\\') else _norm(l[1:]) for l in h.body[1:]]
    ranges, problems = {'focus': [], 'dim': []}, []
    for kind, hint, block in marks:
        if kind == 'invalid':
            problems.append('%s: %s' % (h.id, block))
            continue
        quoted = [l for l in block.split('\n')]
        while quoted and not quoted[0].strip():
            quoted.pop(0)
        while quoted and not quoted[-1].strip():
            quoted.pop()
        gaps = [i for i, q in enumerate(quoted) if q.strip() == GAP]
        head, tail = quoted, None
        if gaps:
            head, tail = quoted[:gaps[0]], quoted[gaps[-1] + 1:]
            while head and not head[-1].strip():
                head.pop()
            while tail and not tail[0].strip():
                tail.pop(0)
        if not head or (gaps and not tail):
            problems.append('%s in %s: empty block%s' % (kind, h.id, ' on one side of %s' % GAP if gaps else ''))
            continue
        if len(quoted) >= len(body) and len(body) > 0 and not gaps:
            problems.append('%s in %s: the quoted block covers the whole hunk; a mark needs unmarked lines beside it, dropped'
                            % (kind, h.id))
            continue
        w, why = _find(head, body, hint=hint)
        if why:
            problems.append('%s in %s: %s' % (kind, h.id, why))
            continue
        last = w + len(head) - 1
        if tail is not None:
            w2, why = _find(tail, body, lo=w + len(head), nearest=True)
            if why:
                problems.append('%s in %s: after %s, %s' % (kind, h.id, GAP, why))
                continue
            last = w2 + len(tail) - 1
        if last - w + 1 >= len(body):
            problems.append('%s in %s: the block covers the whole hunk; a mark needs unmarked lines beside it, dropped'
                            % (kind, h.id))
            continue
        ranges[kind].append((w + 1, last + 1))
    # Where a dim range overlaps a focus range, focus wins: the dimmed part is trimmed.
    focused = set()
    for a, b in ranges['focus']:
        focused.update(range(a, b + 1))
    if focused and ranges['dim']:
        ranges['dim'], cut = _trim(ranges['dim'], focused)
        if cut:
            problems.append('%s: a dim block overlaps a focus block; focus wins on the shared lines' % h.id)
    # Moved code is dimmed by the script: nothing in those lines is new to the reader. git
    # marks the identical lines only, so a blank line between two moved runs is bridged; a
    # changed line inside a moved block stays undimmed, which is exactly the line to read.
    # Like a worker's dim, a run of one or two moved lines is not worth a mark.
    moved, runs = sorted(getattr(h, 'moved', ())), []
    for n in moved:
        if runs and (n == runs[-1][1] + 1 or all(body[k - 1] == '' for k in range(runs[-1][1] + 1, n))):
            runs[-1] = (runs[-1][0], n, runs[-1][2] + 1)
        else:
            runs.append((n, n, 1))
    ranges['dim'].extend((a, b) for a, b, count in runs if count >= MOVED_MIN)
    if focused and moved:
        ranges['dim'], _ = _trim(ranges['dim'], focused)
    return ranges, problems


def _trim(dims, focused):
    """Cut the focused lines out of the dim ranges; (ranges, whether anything was cut)."""
    trimmed, cut = [], False
    for a, b in dims:
        run = None
        for line in range(a, b + 1):
            if line in focused:
                cut = True
                if run: trimmed.append(run); run = None
            elif run: run = (run[0], line)
            else: run = (line, line)
        if run: trimmed.append(run)
    return trimmed, cut


# A chapter's key concepts: `<!-- concepts: ... -->`, one "`Name`: explanation" per line.
# The page underlines the name wherever it stands in the chapter's code and code spans,
# and a click opens the explanation.
CONCEPTS = re.compile(r'<!--\s*concepts\s*:(.*?)-->', re.S | re.I)
CONCEPT_LINE = re.compile(r'^\s*`?([^\s`]+?)`?(?:\s*\(\s*`?([^\s`()]+)`?\s*\))?\s*:\s+(.*)$')

# Languages whose files can refer to each other's names. A concept is underlined only in
# files of its own family: a Ruby method in Ruby and in the templates that call it, never
# in a stylesheet that happens to use the same word.
FAMILIES = [
    {'ruby', 'erb', 'haml'},
    {'javascript', 'jsx', 'typescript', 'tsx', 'coffeescript'},
    {'css', 'scss', 'less'},
    {'markup', 'erb', 'haml', 'handlebars', 'twig', 'liquid'},
    {'c', 'cpp'},
]


EXTENSION = re.compile(r'^\.?[A-Za-z0-9]+$')


def where_defined(where):
    """A concept's parenthesis holds its defining file's path, or only a file extension
    when the path is not worth finding. -> (the path or None, a path to derive the
    language from)."""
    if EXTENSION.match(where) and (where.startswith('.') or where.lower() in BY_SUFFIX):
        return None, 'x.' + where.lstrip('.')
    return where, where


def family(path):
    """-> the languages a concept defined in `path` is underlined in."""
    lang = language_of(path, [])
    langs = {lang}
    for f in FAMILIES:
        if lang in f:
            langs |= f
    return langs


def _concepts(raw):
    """-> (raw without concept comments, [(name, explanation)], problems)."""
    found, problems = [], []
    for block in CONCEPTS.findall(raw):
        for line in block.strip().splitlines():
            if not line.strip():
                continue
            m = CONCEPT_LINE.match(line)
            if m:
                found.append([m.group(1), m.group(3).strip(), m.group(2)])
            elif found and line[:1].isspace():
                found[-1][1] += ' ' + line.strip()   # an indented line continues the explanation
            else:
                problems.append('a concepts line has no "name: explanation" form and was ignored: %s' % line.strip()[:60])
    concepts, seen = [], set()
    for name, text, path in found:
        if name not in seen and text:
            seen.add(name)
            concepts.append((name, text, path))
            if not path:
                problems.append('concept `%s` names no file extension, so it is underlined in files of every language' % name)
    return CONCEPTS.sub('', raw), concepts, problems


def concept_pattern(name):
    """A name matches as a whole identifier, as the page's matcher does."""
    return re.compile(r'(?<![\w$])%s(?![\w$])' % re.escape(name))


def _chapter(title, raw):
    raw, concepts, concept_problems = _concepts(raw)
    problems = []
    parts = H3.split(raw)
    beats = []
    intro = parts[0]
    # Hunks placed before the first <h3> become an untitled beat; the prose before
    # the first of them stays the chapter's introduction.
    m = PLACEHOLDER.search(intro)
    if m:
        beats.append(_beat('', intro[m.start():]))
        intro = intro[:m.start()]
    for i in range(1, len(parts), 2):
        beats.append(_beat(parts[i], parts[i + 1]))
    intro, strays = _take_marks(intro)
    if strays:
        problems.append('a focus/dim comment stood before any placeholder and was ignored')
    return {'title': _title(title), 'intro': _prose(intro), 'beats': beats, 'problems': problems,
            'concepts': concepts, 'concept_problems': concept_problems}


# Fixed lines under the intro's fixed headings, emitted here so they read identically on
# every tour and the orchestrator writes only the paragraphs. Keyed by heading text.
BYLINES = {
    'the minimal solution':
        'The smallest patch that gets by: least blast radius, possibly incomplete, possibly not pretty.',
    'the maximal solution':
        'The thorough fix: solves the problem completely, restructuring whatever stands in the way.',
    'the evaporating solution':
        'Make the problem not arise here at all, by changing something elsewhere.',
}
HEADING = re.compile(r'(<h([234])[^>]*>(.*?)</h\2>)', re.S | re.I)


ROW = re.compile(r'<tr[^>]*>(.*?)</tr>', re.S | re.I)
CELL = re.compile(r'(<t[dh]\b[^>]*>.*?</t[dh]>)', re.S | re.I)


def _arrow_column(summary_html):
    """A before/after table is written with two cells per row; the page shows an arrow
    between them, as a column of its own so the two sides stay aligned."""
    def row(m):
        cells = CELL.findall(m.group(1))
        if len(cells) != 2:
            return m.group(0)
        arrow = '<th class="arrow"></th>' if cells[0].lower().startswith('<th') else '<td class="arrow">→</td>'
        return m.group(0).replace(m.group(1), cells[0] + arrow + cells[1], 1)
    return ROW.sub(row, summary_html)


def _with_bylines(summary_html):
    def add(m):
        key = re.sub(r'<[^>]+>', '', m.group(3)).strip().lower().rstrip('.')
        line = BYLINES.get(key)
        return m.group(1) + ('\n<p class="byline">%s</p>' % line if line else '')
    return _spectrum_rows(_arrow_column(HEADING.sub(add, summary_html)))


# The summary's fixed <h2> sections, laid out under the title: the problem as a paragraph of
# its own, set larger, since it is the one part whose job is to make the reader care; the
# rest as tabs, pairing what goes together, with the reading guide as the last tab. Any
# other section joins the first tab, so nothing a summary holds is lost.
H2_SPLIT = re.compile(r'(<h2[^>]*>.*?</h2>)', re.S | re.I)
TABS = [('changes', 'Changes'), ('approach', 'Approach'), ('reading', 'How to read')]


def _heading_key(heading):
    return re.sub(r'<[^>]+>', '', heading).strip().lower().rstrip('.')


def summary_head(summary_html):
    parts = H2_SPLIT.split(summary_html or '')
    problem, panels = [parts[0]], {'changes': [], 'approach': []}
    for i in range(1, len(parts), 2):
        key, body = _heading_key(parts[i]), parts[i + 1]
        if key == 'the problem':
            problem.append(body)
        elif key == 'what changes':
            panels['changes'].append(body)
        elif key == 'how it was built':
            panels['approach'].append('<h3>How it was built</h3>' + body)
        else:
            panels['changes'].append(parts[i] + body)
    panels['reading'] = ['<div class="legend">%s</div>\n%s' % (
        ''.join('<div class="row"><span class="sq l%d"></span><b>%s</b><span>%s</span></div>' % row for row in LEGEND),
        marks_example())]
    out = []
    if ''.join(problem).strip():
        out.append('<div class="problem">%s</div>' % ''.join(problem).strip())
    tabs = [(key, label) for key, label in TABS if ''.join(panels[key]).strip()]
    out.append('<div class="tabs"><div class="tablist" role="tablist" aria-label="About this change">%s</div>%s</div>' % (
        ''.join('<button type="button" role="tab" id="tab-%s" aria-controls="panel-%s" aria-selected="%s">%s</button>'
                % (key, key, 'true' if n == 0 else 'false', label) for n, (key, label) in enumerate(tabs)),
        ''.join('<section class="panel" id="panel-%s" role="tabpanel" aria-labelledby="tab-%s"><h2 class="panel-title">%s</h2>%s</section>'
                % (key, key, label, '\n'.join(panels[key]).strip()) for key, label in tabs)))
    return '<div class="summary">%s</div>' % '\n'.join(out)


# The reading modes, as three cards under the summary. report.js fills each card's count
# and wires the choice; without JavaScript they are a plain description.
MODES = [
    ('deep', 'Deep dive', 'Nearly all code and tests. Only the mechanical parts, like lockfiles and renames, stay folded.'),
    ('review', 'Review', 'All the code. Tests only where something needs your attention.'),
    ('triage', 'Triage', 'Only what needs your judgement: decisions, debts and risks. Everything routine stays folded.'),
]


def ways():
    return ('<section class="ways"><h2>Ways to read this tour</h2><div class="modes" role="group" aria-label="Reading mode">%s</div></section>'
            % ''.join('<button class="mode" type="button" data-mode="%s"><b>%s</b><span class="what">%s</span><span class="count"></span></button>'
                      % mode for mode in MODES))


SPECTRUM_H3 = re.compile(r'<h3[^>]*>\s*alternatives\s*</h3>', re.I)
H4_SPLIT = re.compile(r'(<h4[^>]*>.*?</h4>)', re.S | re.I)
BYLINE_P = re.compile(r'^\s*(<p class="byline">.*?</p>)', re.S)
# The two fixed labels inside a solution's paragraph. Each label and the text after it, up
# to the next label or the end of the paragraph, is wrapped so the page can tint it.
WEIGHS = re.compile(r'(<(?:strong|b)>\s*(buys|costs)\s*:?\s*</(?:strong|b)>.*?)(?=\s*<(?:strong|b)>\s*(?:buys|costs)\s*:?\s*</(?:strong|b)>|\s*</p>)', re.I | re.S)


def _spectrum_rows(summary_html):
    """Lay the spectrum's four blocks out as rows of two columns: label and byline on the
    left, the orchestrator's prose on the right."""
    m = SPECTRUM_H3.search(summary_html)
    if not m:
        return summary_html
    head = summary_html[:m.end()]
    rest = summary_html[m.end():]
    nxt = re.search(r'<h[23]\b', rest, re.I)
    section, tail = (rest[:nxt.start()], rest[nxt.start():]) if nxt else (rest, '')
    parts = H4_SPLIT.split(section)
    if len(parts) < 3:
        return summary_html
    rows = []
    for i in range(1, len(parts), 2):
        heading, body = parts[i], parts[i + 1]
        bm = BYLINE_P.match(body)
        byline, prose = (bm.group(1), body[bm.end():]) if bm else ('', body)
        prose = WEIGHS.sub(lambda w: '<span class="%s">%s</span>' % (w.group(2).lower(), w.group(1)), prose)
        rows.append('<div class="row"><div class="lbl">%s\n%s</div><div class="prose">%s</div></div>'
                    % (heading, byline, prose.strip()))
    return head + parts[0] + '<div class="spectrum">\n' + '\n'.join(rows) + '\n</div>\n' + tail


def parse_fragments(texts):
    """-> (title html, summary html, chapters). `texts` are fragment bodies in page order."""
    title, summary, chapters = '', [], []
    _MARKS.clear()
    del _PROBLEMS[:]
    del _CONCEPT_PROBLEMS[:]
    for text in texts:
        text = _extract_marks(WRAPPERS.sub('', text))
        m = H2.search(text)
        head = text[:m.start()] if m else text
        if CONCEPTS.search(head) and not PLACEHOLDER.search(head):
            _CONCEPT_PROBLEMS.append('a concepts comment stood outside any chapter and was ignored')
            text = CONCEPTS.sub('', head) + text[len(head):]
        m = H1.search(text)
        if m:
            # The fragment with the <h1> is the intro. Everything else in it is the tour
            # summary, whatever headings it uses; only fragments without an <h1> hold
            # chapters.
            if not title:
                title = m.group(1).strip()
            rest, strays = _take_marks(text[:m.start()] + text[m.end():])
            if strays:
                _PROBLEMS.append('a focus/dim comment stood in the intro fragment and was ignored')
            if rest.strip():
                summary.append(_with_bylines(_prose(rest)))
            continue
        parts = H2.split(text)
        lead = parts[0]
        if PLACEHOLDER.search(lead):
            # A fragment that forgot its <h2> is still a topic.
            chapters.append(_chapter('Topic %d' % (len(chapters) + 1), lead))
        elif lead.strip():
            summary.append(_prose(lead))
        for i in range(1, len(parts), 2):
            chapters.append(_chapter(parts[i], parts[i + 1]))
    return title, '\n'.join(summary), chapters


# ------------------------------------------------------------------- figures

def _binary(h):
    head = '\n'.join(h.header)
    return 'GIT binary patch' in head or '\nBinary files ' in head


# ------------------------------------------------------------------ grow buttons
# A reader can grow a hunk's context, like on GitHub. The lines outside a hunk are
# unchanged, so the file at the toured tip holds exactly what a grow button reveals: the
# assembler embeds every changed file once, and each hunk carries its range in it.

NEW_RANGE = re.compile(r'@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@')
STARTS = re.compile(r'@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@')

# A test file, told by its path alone, so every script and the page agree without
# anyone reading the code: a directory named like a test tree anywhere in the path, or a
# file name in one of the common test spellings.
TEST_DIRS = {'spec', 'specs', 'test', 'tests', '__tests__', 'features'}
TEST_NAME = re.compile(r'(_spec|_test|\.spec|\.test)\.[^/]+$|^test_[^/]+\.py$')


def is_test(path):
    parts = path.split('/')
    return any(d in TEST_DIRS for d in parts[:-1]) or bool(TEST_NAME.search(parts[-1]))
SOURCE_MAX = 1024 * 1024      # a larger file is not embedded; its hunks cannot grow
_SOURCES = {}                 # path -> file text, set by render()


def new_range(h):
    """The hunk's lines in the new file, (first, last), 1-based and inclusive. A hunk that
    only deletes shows no new lines: (n + 1, n), which still says where it sits."""
    m = NEW_RANGE.match(h.body[0]) if h.body else None
    if not m:
        return None
    start, count = int(m.group(1)), int(m.group(2)) if m.group(2) is not None else 1
    return (start, start + count - 1) if count else (start + 1, start)


def growable(h):
    """Only a changed text file has lines around its hunks; an added or deleted file's one
    hunk is the whole file already."""
    return bool(h.body) and not _binary(h) and _kind(h) in ('changed', 'moved', 'mode')


def source_files(hunks, root):
    """{path: text} for every growable file, read from `root`, the toured code."""
    out = {}
    for h in hunks:
        if h.path in out or not growable(h):
            continue
        path = os.path.join(root, h.path)
        try:
            if os.path.getsize(path) > SOURCE_MAX:
                continue
            with open(path, encoding='utf-8', errors='replace') as f:
                out[h.path] = f.read()
        except OSError:
            continue
    return out


def changed_lines(h):
    """The hunk's added and removed lines, placed in the new file: [n, '+', null, id] for
    an added line n, [n, '-', text, id] for a removed line that stood before new line n.
    Context lines are left out: they are in the file already."""
    m = NEW_RANGE.match(h.body[0]) if h.body else None
    if not m:
        return []
    start, count = int(m.group(1)), int(m.group(2)) if m.group(2) is not None else 1
    n, out = (start if count else start + 1), []
    for line in h.body[1:]:
        if line.startswith('+'):
            out.append([n, '+', None, h.id])
            n += 1
        elif line.startswith('-'):
            out.append([n, '-', line[1:], h.id])
        elif not line.startswith('\\'):
            n += 1
    return out


def embedded_sources(hunks, sources):
    """One tag per file: its text as a JSON string, and the changed lines of all its
    hunks, so lines grown into another hunk's region show as that hunk's diff does. `<\/`
    is JSON's own escape for `</`, so no file content can end the tag."""
    tags = []
    for path in sorted(sources):
        changes = [c for h in hunks if h.path == path and growable(h) for c in changed_lines(h)]
        tags.append('<script type="embedded-source-file" data-path="%s" data-changes="%s">%s</script>'
                    % (html.escape(path, quote=True), html.escape(json.dumps(changes), quote=True),
                       json.dumps(sources[path]).replace('</', '<\\/')))
    return '\n'.join(tags)


def _kind(h):
    """How the file changed: added, deleted, moved, mode, or changed. Independent of
    whether it is binary; a binary file can be any of these."""
    head = '\n'.join(h.header)
    if '\nnew file mode' in head:
        return 'added'
    if '\ndeleted file mode' in head:
        return 'deleted'
    if '\nrename from ' in head:
        return 'moved'
    if '\nold mode ' in head:
        return 'mode'
    return 'changed'


NO_BODY = {
    'binary': 'A binary file. A diff of bytes tells a reviewer nothing, so it is named, not shown.',
    'added': 'A new empty file.',
    'deleted': 'An empty file, deleted.',
    'moved': 'Renamed, with no change to its contents.',
    'mode': 'The file mode changed, with no change to its contents.',
    'changed': 'A change with no diff body.',
}


def _key(h):
    return hashlib.md5(('\n'.join(h.body) or (h.path + '\n'.join(h.header))).encode('utf-8')).hexdigest()[:10]


def figure(h, ident, level, flags=(), note='', ranges=None):
    """One hunk: its sentence with the level badge in front, a line per flag saying why,
    then the diff card. The whole thing is one figure with the level as its left edge, so
    the hunks of a beat form a vertical line striped by attention level."""
    kind = _kind(h)
    binary = _binary(h)
    add = sum(1 for l in h.body[1:] if l.startswith('+'))
    rem = sum(1 for l in h.body[1:] if l.startswith('-'))
    where = html.escape(h.path)
    if h.line is not None:
        where += ':%d' % h.line
    if add or rem:
        where += ' · <span class="sz">%s%s</span>' % ('+%d ' % add if add else '', '−%d' % rem if rem else '')
    # The kind of file change sits with the path and the size, where the eye reads the
    # hunk's facts; the tools area on the right is for controls only.
    if kind in ('added', 'deleted', 'moved'):
        where += ' <span class="tag %s">%s</span>' % (kind, kind)
    if binary:
        where += ' <span class="tag binary">binary</span>'
    name = level or 'plain'
    badge = '<span class="lvl">%s</span>' % (level if level else 'read')
    # The badge opens the hunk's sentence, so the level is the first thing the eye meets
    # and the sentence reads as "FISHY: what this hunk is about".
    note = note or '<p></p>'
    note = re.sub(r'<p\b[^>]*>', lambda m: m.group(0) + badge, note, count=1)
    attrs = ''
    grow = new_range(h) if h.path in _SOURCES else None
    if grow:
        attrs += ' data-path="%s" data-from="%d" data-to="%d"' % (html.escape(h.path, quote=True), grow[0], grow[1])
    for mark in ('focus', 'dim'):
        if ranges and ranges.get(mark):
            attrs += ' data-%s="%s"' % (mark, ','.join('%d-%d' % r for r in ranges[mark]))
    # The copy target, and where the hunk's lines start in the old and the new file, so a
    # click on a line can name its own number.
    attrs += ' data-loc="%s"' % html.escape('%s:%d' % (h.path, h.line) if h.line else h.path, quote=True)
    starts = STARTS.match(h.body[0]) if h.body else None
    if starts:
        attrs += ' data-old="%s" data-new="%s"' % starts.groups()
    if is_test(h.path):
        attrs += ' data-test="1"'
    out = ['<figure class="hunk lvl-%s%s" id="%s" data-key="%s" data-level="%d"%s>'
           % (name, ' file' if not h.body else '', ident, _key(h), LEVELS[level], attrs),
           '<div class="note">%s</div>' % note]
    for flag_level, family, why in flags:
        # A heat explanation is plain text inside a comment, so code names come in backticks;
        # they become code spans after escaping, so nothing else in it can turn into markup.
        text = re.sub(r'`([^`]+)`', r'<code>\1</code>', html.escape(why)) if why else 'please check this change'
        out.append('<p class="flag %s %s"><b>%s:</b> %s</p>' % (flag_level, family, FLAG_LABEL[(flag_level, family)], text))
    out.append('<div class="card">')
    out.append('<figcaption><span class="where">%s</span><span class="tools"></span></figcaption>' % where)
    if h.body:
        # The @@ line is not shown: its numbers are in the header bar already. Git's
        # function context after the second @@, the nearest declaration above the hunk,
        # is code and stays in the code column, set apart so it reads as "somewhere
        # above", not as the line before the first context line.
        m = re.match(r'@@ [^@]*@@ ?(.*)$', h.body[0])
        decl = m.group(1).rstrip() if m and m.group(1).strip() else ''
        if decl or grow:
            out.append('<div class="ctx"><span class="label">%s</span></div>' % html.escape(decl))
        out.append('<pre class="diff"><code class="language-diff-%s diff-highlight">%s\n</code></pre>'
                   % (language_of(h.path, h.body), html.escape('\n'.join(h.body[1:]))))
    else:
        out.append('<div class="binary">%s</div>' % NO_BODY['binary' if binary else kind])
    out.append('</div>')
    out.append('</figure>')
    return '\n'.join(out)


# ---------------------------------------------------------------------- page

# The legend, in the summary's "How to read" tab: the level's square on the left, what it
# asks of the reader and which flag labels it carries on the right.
LEGEND = [
    (0, 'skip', 'Nothing to decide or fear. Trust the sentence.'),
    (1, 'read', 'Ordinary code. One attentive pass. A Nit says what reads a little worse.'),
    (2, 'note', 'Decide: a decision to make. Debt: a shortcut to weigh.'),
    (3, 'fishy', 'Weird: something does not add up. Tar pit: a burden that cannot stay.'),
    (4, 'hot', 'Costly if wrong: read every line, however it looks.'),
]


# The line marks, explained by example: a fixed mini hunk, the same on every tour, with each
# group of lines labelled beside it. Static markup in the page's own line classes, so it
# needs no highlighting and hovering the faded lines lifts them like in any hunk.
MARKS_EXAMPLE = [
    ('dim', [(' ', 'def initialize(user, deck)'), (' ', '  @user = user'), (' ', '  @deck = deck'), (' ', 'end')],
     'Skippable', 'Its name or shape says what is there. Hover to read it.'),
    ('', [(' ', ''), (' ', 'def allowed?'), ('-', '  @deck.public?'), ('+', '  return true if @user.admin?')],
     'Normal', 'What you need to understand the change.'),
    ('focus', [('+', '  @deck.public? &amp;&amp; !@user.suspended?')],
     'Must see', 'Read these if you read nothing else.'),
    ('', [(' ', 'end')], '', ''),
]


def marks_example():
    rows = []
    for cls, lines, name, text in MARKS_EXAMPLE:
        code = ''.join('<span class="ln%s"><span class="token %s"><span class="token prefix %s">%s</span>%s</span></span>'
                       % (' ' + cls if cls else '', tok, tok, sign, line)
                       for sign, line in lines
                       for tok in [{'+': 'inserted', '-': 'deleted', ' ': 'unchanged'}[sign]])
        rows.append('<div class="code"><pre class="diff"><code class="language-diff highlighted">%s</code></pre></div>'
                    '<div class="say">%s</div>' % (code, '<b>%s</b> %s' % (name, text) if name else ''))
    return '<h3 class="marks-title">Inside a hunk</h3>\n<div class="marks-demo">%s</div>' % ''.join(rows)


def _git(*args):
    try:
        out = subprocess.run(['git'] + list(args), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        return out.stdout.decode('utf-8', 'replace').strip()
    except OSError:
        return ''


def _swap(page, mark, content):
    a, b = '<!--%s-->' % mark, '<!--/%s-->' % mark
    i, j = page.index(a), page.index(b)
    return page[:i + len(a)] + content + page[j:]


def _read(name):
    with open(os.path.join(ASSETS, name), encoding='utf-8') as f:
        return f.read()


def render(hunks, texts, git_args, out_path='', sources=None):
    """-> (page html, report dict with placed / missing / unknown / duplicate ids).
    `sources` is {path: text} of the toured files, for the grow buttons."""
    _SOURCES.clear()
    _SOURCES.update(sources or {})
    title, summary, chapters = parse_fragments(texts)
    by_id = dict((h.id, h) for h in hunks)
    seen, unknown, dupes, mark_problems = {}, [], [], []
    concept_problems = list(_CONCEPT_PROBLEMS)

    def fig(hid, level, flags=(), note='', marks=()):
        if hid is None:
            # Not a hunk: a mark that stood where no hunk was. Report it and render nothing.
            mark_problems.extend(m[2] for m in marks)
            return ''
        if hid not in by_id:
            unknown.append(hid)
            return '<p class="missing"><strong>Unknown hunk %s</strong></p>' % html.escape(hid)
        n = seen.get(hid, 0) + 1
        seen[hid] = n
        if n > 1:
            dupes.append(hid)
        ranges, problems = resolve_marks(by_id[hid], marks)
        mark_problems.extend(problems)
        return figure(by_id[hid], hid if n == 1 else '%s-%d' % (hid, n), level, flags, note, ranges)

    mark_problems.extend(_PROBLEMS)
    body = []
    for n, ch in enumerate(chapters, 1):
        mark_problems.extend(ch.get('problems', []))
        body.append('<section class="chapter" id="topic-%d">' % n)
        body.append('<h2><span class="n">%d</span><span class="t">%s</span></h2>' % (n, ch['title']))
        if ch['intro']:
            body.append('<div class="intro">%s</div>' % ch['intro'])
        for beat in ch['beats']:
            body.append(_beat_html(beat, fig))
        concepts, problems = chapter_concepts(ch, by_id, n)
        concept_problems.extend(problems)
        if concepts:
            body.append(concepts)
        body.append('</section>')

    missing = [h for h in hunks if h.id not in seen]
    placed = len(seen)
    if missing:
        body.append('<section class="chapter" id="topic-%d">' % (len(chapters) + 1))
        body.append('<h2><span class="n">%d</span><span class="t">Unsorted hunks</span></h2>'
                    % (len(chapters) + 1))
        body.append('<div class="intro"><p>These hunks were not placed in any topic. '
                    'They are shown here so nothing is hidden.</p></div>')
        body.append('<section class="beat"><div class="say"></div><div class="show">%s</div></section>'
                    % '\n'.join(fig(h.id, None) for h in missing))
        body.append('</section>')

    top = _git('rev-parse', '--show-toplevel')
    repo = os.path.basename(top) if top else ''
    source = ' '.join(a for a in git_args if a) or 'working tree'
    # The uid scopes the reader's viewed marks in the browser to this one tour. It comes
    # from the output path: the working directory is minted per tour, so two tours never
    # share marks, while re-assembling the same tour keeps them.
    uid = hashlib.md5(os.path.abspath(out_path or 'diff-tour.html').encode('utf-8')).hexdigest()[:10]
    title = title or 'Diff tour'
    head = ['<p class="meta">%s</p>' % _meta(hunks, repo, source),
            '<h1>%s</h1>' % title,
            summary_head(summary),
            ways()]

    page = _read('layout.html')
    page = re.sub(r'<!--\s*\n  diff tour — the page shell.*?-->\n', '', page, count=1, flags=re.S)
    page = _swap(page, 'PRISM', '\n<script>%s</script>\n' % prism_bundle())
    page = _swap(page, 'CSS', '\n<style>\n%s</style>\n' % _read('report.css'))
    # The embedded files come first: report.js reads them when it runs.
    sources_html = embedded_sources(hunks, _SOURCES) + '\n' if _SOURCES else ''
    page = _swap(page, 'JS', '\n%s<script>\n%s</script>\n' % (sources_html, _read('report.js')))
    page = _swap(page, 'REPORT', '\n' + '\n\n'.join(head + body) + '\n')
    plain = html.escape(re.sub(r'<[^>]+>', '', title))
    page = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % plain, page, count=1)
    page = page.replace('data-uid="fixture"', 'data-uid="%s"' % uid, 1)
    return page, {'placed': placed, 'missing': missing, 'unknown': unknown, 'dupes': dupes,
                  'marks': mark_problems, 'concepts': concept_problems}


CODE_SPAN = re.compile(r'<code\b[^>]*>(.*?)</code>|`([^`]+)`', re.S | re.I)


def chapter_concepts(ch, by_id, n):
    """-> (the chapter's concept popovers, problems). A concept whose name stands nowhere
    in the chapter's hunks or code spans would underline nothing; it is dropped."""
    problems = list(ch.get('concept_problems', []))
    if not ch.get('concepts'):
        return '', problems
    code = []   # (language, text) of each hunk
    prose = [ch['intro']]
    for beat in ch['beats']:
        prose.append(beat['say'])
        for hid, level, flags, note, marks in beat['items']:
            prose += [note] + [flag[2] for flag in flags]
            if hid in by_id:
                h = by_id[hid]
                code.append((language_of(h.path, h.body), '\n'.join(l[1:] for l in h.body[1:])))
    spans = '\n'.join(html.unescape(a or b) for text in prose for a, b in CODE_SPAN.findall(text or ''))
    out = []
    for name, text, where in ch['concepts']:
        path, typed = where_defined(where) if where else (None, None)
        langs = family(typed) if typed else None
        haystack = '\n'.join([spans] + [t for lang, t in code if langs is None or lang in langs])
        if not concept_pattern(name).search(haystack):
            problems.append('concept `%s` in chapter %d stands nowhere in its hunks or code spans and was dropped' % (name, n))
            continue
        text = re.sub(r'`([^`]+)`', r'<code>\1</code>', html.escape(text))
        attrs = ' data-langs="%s"' % ' '.join(sorted(langs)) if langs else ''
        path = '<p class="path">%s</p>' % html.escape(path) if path else ''
        out.append('<div class="concept" popover id="concept-%d-%d" data-name="%s"%s><p class="name"><code>%s</code></p><p>%s</p>%s</div>'
                   % (n, len(out) + 1, html.escape(name, quote=True), attrs, html.escape(name), text, path))
    return ('<div class="concepts">%s</div>' % ''.join(out) if out else ''), problems


def _beat_html(beat, fig):
    say = []
    if beat['title']:
        say.append('<h3>%s</h3>' % beat['title'])
    if beat['say']:
        say.append(beat['say'])
    show = []
    for hid, level, flags, note, marks in beat['items']:
        show.append(fig(hid, level, flags, note, marks))
    show = [piece for piece in show if piece]   # a hunk-less problem item renders nothing
    if not show:
        return '<section class="beat solo"><div class="say">%s</div></section>' % '\n'.join(say)
    return ('<section class="beat"><div class="say">%s</div><div class="show">%s</div></section>'
            % ('\n'.join(say), '\n'.join(show)))


def _meta(hunks, repo, source):
    files = len(set(h.path for h in hunks))
    add = sum(1 for h in hunks for l in h.body[1:] if l.startswith('+'))
    rem = sum(1 for h in hunks for l in h.body[1:] if l.startswith('-'))
    bits = []
    if repo:
        bits.append('<b>%s</b>' % html.escape(repo))
    bits.append('<b>%d</b> file%s' % (files, '' if files == 1 else 's'))
    bits.append('<b class="added">+%s</b> <b class="removed">−%s</b>' % ('{:,}'.format(add), '{:,}'.format(rem)))
    bits.append('<b>%d</b> hunk%s' % (len(hunks), '' if len(hunks) == 1 else 's'))
    bits.append('<code>%s</code>' % html.escape(source))
    bits.append(datetime.date.today().isoformat())
    return ' · '.join(bits)
