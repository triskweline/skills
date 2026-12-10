#!/usr/bin/env python3
"""Number the hunks of a git diff, set up a tour, and assemble one from fragments.

  difftour.py --setup <target>
      Resolve a tour target (dirty, staged, uncommitted, branch, <range>, <commit>,
      <branch>, <PR/MR number>, <PR/MR URL>), create the working directory with its
      topic folders, and write the numbered diff into it. Fetches origin first (read-only:
      no local branch and no file is touched) so a branch is compared against origin's
      default branch, not a stale local one. Prints WORK=, ARGS= (to paste into --assemble),
      BASE= and TIP= (which refs are compared and how the local branches relate to origin),
      SRC= (where to read code outside the diff: a copy of the toured tip inside the working
      directory, or the repository itself for the working-tree targets),
      the commit list, the stat, TOPICS= (the folder names), DIFF=, and, when a commit tour
      may not show what the human expects (the local branch is behind its pushed state, or
      origin could not be reached), an ASK: line with OPTION: lines under it, the question
      the human answers before the tour is built; an option may end in
      `=> --setup <target>`, the command that implements it.
      Exit 3 with one line saying what went wrong when the target cannot be resolved.

  difftour.py --cleanup <working dir>
      Remove the copy of the toured code that --setup made in the working directory, and
      nothing else: it acts only on a folder the setup marked as its own copy. The last step
      of a tour, after every assemble. Does nothing for dirty and uncommitted, which read
      the repository itself.

  difftour.py --assemble OUT.html [--untracked] -- <git diff args> ++ FRAGMENT|DIR...
      Lay the fragments out, in order (a directory means every .html under it, in
      path order, minus OUT.html itself), as one self-contained HTML page: sidebar,
      two-column beats, syntax highlighting. Every `<!-- hunk h17 -->` placeholder
      becomes the real hunk, escaped; `<!-- hunk h17 fishy: why -->` marks it fishy.
      Hunks nobody placed are appended in an "Unsorted hunks" chapter and listed on
      stderr, so the page always shows every hunk. Exit status is 0 either way;
      2 on a broken invocation. The layout itself lives in difftour_html.py.

  difftour.py [--untracked] -- <git diff args>
      Print the diff with a marker line before every hunk:  ### h17  path:line
      This is what --setup writes to diff.txt. Read that file, not `git diff`.

  difftour.py --ids [--untracked] -- <git diff args>
      Only the marker lines. For tests and for checking a tour by hand.

  difftour.py --only h17,h20 [--untracked] -- <git diff args>
      Only those hunks, with their file headers. For a worker that lost a hunk from
      its context, and for tests.

`--untracked` adds files git does not track yet, as additions. --setup passes it for
the `dirty` and `uncommitted` targets, where `git diff` alone would miss them.

A file with no text hunk (binary, mode change, pure rename) gets one marker of its
own, so it is shown too.

Standard library only. Works on Python 3.10+.
"""

import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import difftour_html  # noqa: E402

class Hunk:
    def __init__(self, hid, path, line, header, body):
        self.id = hid
        self.path = path
        self.line = line          # starting line in the new file, or None
        self.header = header      # the file's diff header lines
        self.body = body          # the hunk lines, starting with the @@ line
        self.moved = set()        # 1-based body line numbers git found moved from elsewhere

    def marker(self):
        where = self.path if self.line is None else '%s:%d' % (self.path, self.line)
        note = '' if self.body else '  (no text hunk: binary, mode or rename)'
        if len(self.moved) >= difftour_html.MOVED_MIN:   # a line or two relocated is not worth attention
            note += '  (moved: %d of %d lines)' % (len(self.moved), len(self.body) - 1)
        return '### %s  %s%s' % (self.id, where, note)

    def text(self):
        return '\n'.join(self.header + [self.marker()] + self.body) + '\n'


def run_git(args):
    cmd = ['git', 'diff', '--no-color', '--no-ext-diff'] + args
    out = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if out.returncode not in (0, 1):
        sys.stderr.write(out.stderr.decode('utf-8', 'replace'))
        sys.exit(2)
    return out.stdout.decode('utf-8', 'replace')


# git's own move detection: a block of at least 20 alphanumeric characters that was removed
# in one place and added in another, within a file or across files, re-indented or not. We
# ask for two colours nothing else in the output uses and read them back per line.
MOVED_SGR = ('\x1b[1;35m', '\x1b[1;36m')


def moved_flags(args, plain):
    """One flag per line of `plain` (the uncoloured diff for the same args): True where git
    paints the line as moved. None when the coloured output does not line up."""
    cmd = ['git', '-c', 'color.diff.oldMoved=bold magenta', '-c', 'color.diff.newMoved=bold cyan',
           'diff', '--color=always', '--no-ext-diff', '--color-moved=blocks',
           '--color-moved-ws=allow-indentation-change'] + args
    out = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if out.returncode not in (0, 1):
        return None
    lines = out.stdout.decode('utf-8', 'replace').split('\n')
    if len(lines) != len(plain.split('\n')):
        return None
    return [any(s in l for s in MOVED_SGR) for l in lines]


def with_untracked(text, flags):
    """Append the untracked files' diff, padding the moved flags: nothing moves into or out
    of a file git does not track yet."""
    text += untracked_diff()
    if flags is not None:
        flags = flags + [False] * (len(text.split('\n')) - len(flags))
    return text, flags


def untracked_diff():
    ls = subprocess.run(['git', 'ls-files', '--others', '--exclude-standard'],
                        stdout=subprocess.PIPE, check=True)
    parts = []
    for path in ls.stdout.decode('utf-8', 'replace').splitlines():
        # A tour living in the repository's tmp/ must never number its own files.
        if not path or '/diff-tour.' in '/' + path:
            continue
        out = subprocess.run(['git', 'diff', '--no-color', '--no-ext-diff', '--no-index',
                              '--', '/dev/null', path], stdout=subprocess.PIPE)
        text = out.stdout.decode('utf-8', 'replace')
        # Make the header look like an ordinary addition so the parser sees one path.
        text = text.replace('diff --git a//dev/null b/', 'diff --git a/%s b/' % path, 1)
        parts.append(text)
    return ''.join(parts)


def parse(diff_text, moved=None):
    """Split a unified diff into numbered Hunks, in the order they appear. `moved` is the
    per-line flag list from moved_flags(), or None."""
    hunks, header, body, path, line = [], [], None, None, None
    n = [0]
    moved_lines = set()

    def path_of(header_lines):
        for h in header_lines:
            if h.startswith('+++ b/'):
                return h[6:]
            if h.startswith('rename to '):
                return h[10:]
        for h in header_lines:
            if h.startswith('--- a/'):
                return h[6:]
        m = re.match(r'diff --git a/(.*?) b/(.*)$', header_lines[0])
        return m.group(2) if m else header_lines[0]

    def flush_hunk():
        if body is not None:
            n[0] += 1
            hunks.append(Hunk('h%d' % n[0], path, line, header, body))
            hunks[-1].moved = set(moved_lines)
            moved_lines.clear()

    def flush_file():
        if header and body is None:          # a file with no text hunk at all
            n[0] += 1
            hunks.append(Hunk('h%d' % n[0], path, None, header, []))

    for i, raw in enumerate(diff_text.split('\n')):
        if raw.startswith('diff --git '):
            flush_hunk(); flush_file()
            header, body, path, line = [raw], None, None, None
            continue
        if header is None:
            continue                          # noise before the first file
        if raw.startswith('@@'):
            flush_hunk()
            if path is None:
                path = path_of(header)
            m = re.match(r'@@ -\S+ \+(\d+)', raw)
            line = int(m.group(1)) if m else None
            body = [raw]
            continue
        if body is None:
            header.append(raw)
        else:
            body.append(raw)
            if moved and moved[i]:
                moved_lines.add(len(body) - 1)
    flush_hunk(); flush_file()
    for h in hunks:                            # drop the trailing blank from split()
        while h.body and h.body[-1] == '':
            h.body.pop()
        while h.header and h.header[-1] == '':
            h.header.pop()
        if h.path is None:
            h.path = path_of(h.header)
    return hunks


def expand_fragments(args, out_path):
    """A directory stands for every .html file under it, in path order, so the intro
    (00-intro.html) comes first and topic-NN/fragment.html follow in reading order.
    The output file is skipped, so re-assembling into the same directory is safe, and so
    is the setup's copy of the toured code, which holds whatever HTML the repository has."""
    skip = os.path.abspath(out_path) if out_path else None
    files = []
    for a in args:
        if os.path.isdir(a):
            found = []
            for root, dirs, names in os.walk(a):
                if os.path.abspath(root) == os.path.abspath(a) and SRC_DIR in dirs:
                    dirs.remove(SRC_DIR)
                dirs.sort()
                for n in sorted(names):
                    if n.endswith('.html'):
                        found.append(os.path.join(root, n))
            files.extend(sorted(found))
        else:
            files.append(a)
    return [f for f in files if os.path.abspath(f) != skip]


def grow_sources(out_path, hunks, git_args):
    """The toured files for the grow buttons: from the setup's copy when there is one, from
    the working tree for a tour of it, and none otherwise, so a page is never grown from
    code other than the toured one."""
    work = os.path.dirname(os.path.abspath(out_path))
    if os.path.isfile(os.path.join(work, SRC_MARKER)):
        return difftour_html.source_files(hunks, os.path.join(work, SRC_DIR))
    if git_args in ([], ['HEAD']):
        top = git_out('rev-parse', '--show-toplevel')
        return difftour_html.source_files(hunks, top) if top else {}
    return {}


def assemble(out_path, hunks, fragments, git_args):
    texts = []
    for frag in fragments:
        with open(frag, encoding='utf-8') as f:
            texts.append(f.read())
    page, report = difftour_html.render(hunks, texts, git_args, out_path, grow_sources(out_path, hunks, git_args))
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(page)
    missing, unknown, dupes = report['missing'], report['unknown'], report['dupes']
    if missing:
        sys.stderr.write('%d hunk(s) were not placed and were appended as "Unsorted hunks": %s\n'
                         % (len(missing), ' '.join(h.id for h in missing)))
    if unknown:
        sys.stderr.write('%d placeholder(s) name a hunk that does not exist: %s\n'
                         % (len(unknown), ' '.join(unknown)))
    if dupes:
        sys.stderr.write('%d hunk(s) were placed more than once (fine if shared between topics): %s\n'
                         % (len(dupes), ' '.join(dupes)))
    for problem in report.get('marks', []):
        sys.stderr.write('line mark: %s\n' % problem)
    for problem in report.get('concepts', []):
        sys.stderr.write('concept: %s\n' % problem)
    # A file:// URL, not a path: terminals make it clickable, and the orchestrator hands
    # this line to the human verbatim.
    from urllib.request import pathname2url
    print('file://%s  (%d hunks, %d placed by fragments, %d appended)'
          % (pathname2url(os.path.abspath(out_path)), len(hunks), report['placed'], len(missing)))


def full_text(hunks):
    """The numbered read: file headers once, then a marker line and the body per hunk."""
    out, last_header = [], None
    for h in hunks:
        if h.header is not last_header:
            out.append('\n'.join(h.header))
            last_header = h.header
        out.append('\n'.join([h.marker()] + h.body))
    return '\n'.join(out) + ('\n' if out else '')


class SetupError(Exception):
    pass


def git_out(*args, ok=(0,)):
    """stdout of a git command, or None when it exits with a code not in `ok`."""
    r = subprocess.run(['git'] + list(args), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode not in ok:
        return None
    return r.stdout.decode('utf-8', 'replace').strip()


def fetch_remote(remote):
    """Refresh a remote's remote-tracking refs, and for origin its HEAD. Read-only for
    everything the human owns: no local branch, tag or file changes, and no credential
    prompt to hang on. -> None, or the reason the fetch did not happen."""
    if git_out('remote', 'get-url', remote) is None:
        return 'no remote named %s' % remote
    env = dict(os.environ, GIT_TERMINAL_PROMPT='0')
    try:
        r = subprocess.run(['git', 'fetch', '-q', '--no-tags', remote],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, timeout=90)
        if r.returncode == 0 and remote == 'origin':
            # origin/HEAD is not refreshed by a fetch; ask, so a renamed default branch is seen.
            subprocess.run(['git', 'remote', 'set-head', 'origin', '-a'],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, timeout=90)
    except subprocess.TimeoutExpired:
        return 'git fetch %s took longer than 90 seconds' % remote
    if r.returncode != 0:
        reason = r.stderr.decode('utf-8', 'replace').strip().splitlines()
        return 'git fetch %s failed: %s' % (remote, reason[-1] if reason else 'exit %d' % r.returncode)
    return None


def counts(a, b):
    """(commits in a but not b, commits in b but not a), or None."""
    out = git_out('rev-list', '--left-right', '--count', '%s...%s' % (a, b))
    if not out or len(out.split()) != 2:
        return None
    x, y = out.split()
    return int(x), int(y)


def local_branch(name):
    return git_out('show-ref', '--verify', '-q', 'refs/heads/' + name) is not None


def tip_status(name):
    """How a local branch relates to its upstream: {'upstream', 'remote_upstream', 'ahead',
    'behind'} or {}. An upstream on a remote other than origin is fetched first, so a fork
    workflow gets the same fresh comparison."""
    full = git_out('rev-parse', '--symbolic-full-name', name + '@{u}')
    up = git_out('rev-parse', '--abbrev-ref', '--symbolic-full-name', name + '@{u}')
    if not full or not up:
        return {}
    info = {'upstream': up, 'remote_upstream': full.startswith('refs/remotes/')}
    if info['remote_upstream']:
        remote = git_out('config', 'branch.%s.remote' % name)
        if remote and remote not in ('origin', '.'):
            info['upstream_fetch_failed'] = fetch_remote(remote)
    ab = counts(name, up)
    if ab:
        info['ahead'], info['behind'] = ab
    return info


def default_branch():
    head = git_out('symbolic-ref', '-q', 'refs/remotes/origin/HEAD')
    if head:
        return head.replace('refs/remotes/', '', 1)
    for name in ('origin/main', 'origin/master', 'main', 'master'):
        if git_out('rev-parse', '--verify', '-q', name + '^{commit}'):
            return name
    raise SetupError('cannot find the default branch: no origin/HEAD, and no main or master')


def is_branch(name):
    return bool(git_out('show-ref', '--verify', '-q', 'refs/heads/' + name) is not None
                or git_out('show-ref', '--verify', '-q', 'refs/remotes/' + name) is not None
                or git_out('show-ref', '--verify', '-q', 'refs/remotes/origin/' + name) is not None)


def branch_range(tip, label):
    base = default_branch()
    if git_out('rev-parse', tip + '^{commit}') == git_out('rev-parse', base + '^{commit}'):
        raise SetupError('%s is the default branch (%s); there is no branch point to diff against' % (label, base))
    merge_base = git_out('merge-base', base, tip)
    if not merge_base:
        raise SetupError('no merge base between %s and %s' % (label, base))
    return '%s..%s' % (merge_base[:12], tip)


def fetch_pr(number, kind=None):
    """Fetch a pull or merge request head into a local ref and return the ref name.
    `kind` is 'pull' or 'merge-requests' when the URL said which; None asks the remote."""
    candidates = ['refs/pull/%s/head' % number, 'refs/merge-requests/%s/head' % number]
    if kind == 'pull':
        candidates = candidates[:1]
    elif kind == 'merge-requests':
        candidates = candidates[1:]
    if git_out('remote', 'get-url', 'origin') is None:
        raise SetupError('no remote named origin, so PR/MR %s cannot be fetched' % number)
    listed = git_out('ls-remote', 'origin', *candidates)
    if listed is None:
        raise SetupError('git ls-remote origin failed; is the remote reachable?')
    found = [line.split('\t')[1] for line in listed.splitlines() if '\t' in line]
    local = 'refs/diff-tour/pr-%s' % number
    if found:
        if git_out('fetch', '-q', 'origin', '%s:%s' % (found[0], local)) is None:
            raise SetupError('fetching %s from origin failed' % found[0])
        return local
    # Neither forge ref exists. gh or glab may still know the source branch.
    for tool, args, key in (('gh', ['pr', 'view', number, '--json', 'headRefName', '-q', '.headRefName'], None),
                            ('glab', ['mr', 'view', number, '-F', 'json'], 'source_branch')):
        if shutil.which(tool) is None:
            continue
        r = subprocess.run([tool] + args, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if r.returncode != 0:
            continue
        text = r.stdout.decode('utf-8', 'replace').strip()
        if key:
            m = re.search(r'"%s"\s*:\s*"([^"]+)"' % key, text)
            text = m.group(1) if m else ''
        if text and git_out('fetch', '-q', 'origin', '%s:%s' % (text, local)) is not None:
            return local
    raise SetupError('PR/MR %s: origin lists neither refs/pull/%s/head nor refs/merge-requests/%s/head, '
                     'and gh/glab could not name its branch. Fetch its branch yourself, then run --setup <branch>.'
                     % (number, number, number))


def resolve_target(target):
    """-> (untracked, git diff args, log range or None, info). `info` describes the tip for
    the human's question: kind ('tree', 'branch', 'pr', 'commit', 'range'), 'tip', and for a
    local branch its 'upstream' with 'ahead'/'behind' counts."""
    t = target.strip()
    if t == 'dirty':
        return True, [], None, {'kind': 'tree'}
    if t == 'staged':
        return False, ['--cached'], None, {'kind': 'tree'}
    if t == 'uncommitted':
        return True, ['HEAD'], None, {'kind': 'tree'}
    if t == 'branch':
        rng = branch_range('HEAD', 'HEAD')
        name = git_out('symbolic-ref', '--short', '-q', 'HEAD')
        info = {'kind': 'branch', 'tip': name or 'HEAD', 'local': True}
        if name:
            info.update(tip_status(name))
        return False, [rng], rng, info
    m = re.search(r'/(pull|pulls)/(\d+)', t) if '://' in t else None
    if m:
        ref = fetch_pr(m.group(2), 'pull')
        rng = branch_range(ref, 'PR ' + m.group(2))
        return False, [rng], rng, {'kind': 'pr', 'tip': 'PR ' + m.group(2)}
    m = re.search(r'/merge_requests/(\d+)', t) if '://' in t else None
    if m:
        ref = fetch_pr(m.group(1), 'merge-requests')
        rng = branch_range(ref, 'MR ' + m.group(1))
        return False, [rng], rng, {'kind': 'pr', 'tip': 'MR ' + m.group(1)}
    if '://' in t:
        raise SetupError('URL %s is not a GitHub pull request or GitLab merge request URL' % t)
    if '..' in t:
        if git_out('rev-list', '-n', '1', t) is None:
            raise SetupError('git does not understand the range %s' % t)
        return False, [t], t, {'kind': 'range', 'tip': t}
    if t.isdigit() and not is_branch(t) and git_out('rev-parse', '--verify', '-q', t + '^{commit}') is None:
        ref = fetch_pr(t)
        rng = branch_range(ref, 'PR/MR ' + t)
        return False, [rng], rng, {'kind': 'pr', 'tip': 'PR/MR ' + t}
    if is_branch(t):
        rng = branch_range(t, 'branch ' + t)
        info = {'kind': 'branch', 'tip': t, 'local': local_branch(t)}
        if info['local']:
            info.update(tip_status(t))
        return False, [rng], rng, info
    if git_out('rev-parse', '--verify', '-q', t + '^{commit}') is not None:
        rng = '%s~1..%s' % (t, t)
        if git_out('rev-parse', '--verify', '-q', t + '~1^{commit}') is None:
            raise SetupError('%s has no parent to diff against' % t)
        return False, [rng], rng, {'kind': 'commit', 'tip': t}
    import difflib
    names = (git_out('branch', '-a', '--format=%(refname:short)') or '').split()
    close = difflib.get_close_matches(t, names, n=5, cutoff=0.5)
    hint = ('; similar branches: ' + ', '.join(close)) if close else ''
    raise SetupError('%s is not a branch, commit, range, PR/MR number or URL here%s' % (t, hint))


# The copy of the toured code that agents read outside the diff. It lives in a folder of
# this fixed name inside the working directory, and a marker file next to it records that
# the setup made it. Cleanup deletes the folder only when the marker is there and names
# exactly that folder, so a tour whose SRC is the repository itself can never touch it.
SRC_DIR = 'src'
SRC_MARKER = '.src-copy'


def tip_of(log_range):
    """The right-hand side of a range, which is the code the tour describes."""
    tip = log_range.split('..')[-1].lstrip('.')
    return tip or 'HEAD'


def make_source_copy(work, target, log_range, top):
    """-> (SRC path, note). Commit tours get a snapshot of their tip, `staged` gets a snapshot
    of the index, `dirty` and `uncommitted` read the working tree, which is their code."""
    t = target.strip()
    if t in ('dirty', 'uncommitted'):
        return top, 'the working tree, which is what this tour shows'
    dest = os.path.join(work, SRC_DIR)
    os.makedirs(dest)
    try:
        if t == 'staged':
            what = 'the index'
            r = subprocess.run(['git', '-C', top, 'checkout-index', '-a', '--prefix=%s/' % dest],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
            ok = r.returncode == 0
        else:
            tip = tip_of(log_range)
            what = tip
            archive = subprocess.Popen(['git', 'archive', '--format=tar', tip], stdout=subprocess.PIPE,
                                       stderr=subprocess.PIPE)
            untar = subprocess.run(['tar', '-x', '-C', dest], stdin=archive.stdout,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
            archive.stdout.close()
            ok = archive.wait(timeout=120) == 0 and untar.returncode == 0
    except (subprocess.TimeoutExpired, OSError):
        ok = False
    with open(os.path.join(work, SRC_MARKER), 'w', encoding='utf-8') as f:
        f.write(os.path.realpath(dest) + '\n')
    if not ok:
        return None, 'the copy of %s could not be made; read outside code with git show' % what
    return dest, 'a copy of %s' % what


def remove_source_copy(work):
    """Delete the copy the setup made in `work`, and only that. Every condition must hold:
    the marker exists and names `work`/src exactly, that folder is inside `work`, and it
    holds no git repository. Anything else leaves the disk untouched."""
    work = os.path.realpath(work)
    marker = os.path.join(work, SRC_MARKER)
    dest = os.path.realpath(os.path.join(work, SRC_DIR))
    if not os.path.isfile(marker):
        return
    with open(marker, encoding='utf-8') as f:
        named = f.read().strip()
    if named != dest or os.path.dirname(dest) != work or not os.path.basename(work).startswith('diff-tour.'):
        return
    if os.path.lexists(os.path.join(dest, '.git')) or os.path.islink(dest):
        return
    if os.path.isdir(dest):
        shutil.rmtree(dest)
    os.remove(marker)


def setup(target):
    import tempfile
    if git_out('rev-parse', '--show-toplevel') is None:
        raise SetupError('not inside a git repository')
    # Working-tree targets and explicit ranges never look at origin; everything else does.
    t = target.strip()
    fetch_failed = None if t in ('dirty', 'staged', 'uncommitted') or '..' in t else fetch_remote('origin')
    untracked, args, log_range, info = resolve_target(target)
    text = run_git(args)
    flags = moved_flags(args, text)
    if untracked:
        text, flags = with_untracked(text, flags)
    hunks = parse(text, flags)
    if not hunks:
        raise SetupError('the diff for %s is empty; nothing to tour' % target)
    # A repository with a tmp/ folder (Rails apps have one) keeps its tours there, so
    # they sit next to the code they describe; otherwise the system temp dir. mkdtemp
    # makes the folder name unique per tour, so generations never collide.
    top = git_out('rev-parse', '--show-toplevel')
    local_tmp = os.path.join(top, 'tmp')
    work = tempfile.mkdtemp(prefix='diff-tour.', dir=local_tmp if os.path.isdir(local_tmp) else None)
    for n in range(1, 13):
        os.makedirs(os.path.join(work, 'topic-%02d' % n))
    diff_path = os.path.join(work, 'diff.txt')
    body = full_text(hunks)
    with open(diff_path, 'w', encoding='utf-8') as f:
        f.write(body)
    src, src_note = make_source_copy(work, target, log_range, top)
    print('WORK=%s' % work)
    print(('ARGS=%s-- %s' % ('--untracked ' if untracked else '', ' '.join(args))).rstrip())
    base = default_branch() if info['kind'] in ('branch', 'pr') else None
    if base:
        print('BASE=%s  (%s)' % (base, describe_base(base, fetch_failed)))
    if info['kind'] == 'branch':
        print('TIP=%s  (%s)' % (info['tip'], describe_tip(info)))
    print('SRC=%s  (%s)' % (src or '(none)', src_note))
    print('COMMITS:')
    log = git_out('log', '--oneline', '--no-decorate', log_range) if log_range else None
    if log_range:
        print(log or '(none)')
    else:
        print('(none: working tree)')
    print('STAT:')
    print(git_out('diff', '--stat', *args) or '(no stat)')
    print('TOPICS=%s' % ' '.join('topic-%02d' % n for n in range(1, 13)))
    print('DIFF=%s  (%d lines, %d hunks)' % (diff_path, body.count('\n'), len(hunks)))
    if log_range:
        for line in question(info, base, len(log.splitlines()) if log else 0, fetch_failed):
            print(line)


def describe_base(base, fetch_failed):
    """The parenthesis after BASE=: whether origin was asked, and where the local default
    branch stands against it."""
    if not base.startswith('origin/'):
        return 'local; %s' % (fetch_failed or 'no origin counterpart')
    note = 'fetched now' if not fetch_failed else 'NOT fetched, may be stale: %s' % fetch_failed
    name = base[len('origin/'):]
    if not local_branch(name):
        return '%s; no local %s' % (note, name)
    ab = counts(name, base)
    if not ab:
        return '%s; how local %s relates to it is unknown' % (note, name)
    if ab == (0, 0):
        return '%s; local %s is in sync' % (note, name)
    ahead, behind = ab
    parts = (['local %s is %d ahead' % (name, ahead)] if ahead else []) + \
            (['local %s is %d behind' % (name, behind)] if behind else [])
    return note + '; ' + ' and '.join(parts)


def describe_tip(info):
    """The parenthesis after TIP=: local or remote, and the upstream relation."""
    if not info.get('local'):
        return 'remote-tracking branch; no local branch of that name'
    if not info.get('upstream'):
        return 'local; no upstream configured'
    ahead, behind = info.get('ahead', 0), info.get('behind', 0)
    if not info.get('remote_upstream'):
        return 'local; tracks the local branch %s, %d ahead and %d behind it' % (info['upstream'], ahead, behind)
    if info.get('upstream_fetch_failed'):
        return 'local; %s NOT fetched (%s), %d ahead of and %d behind what is known of it' % (
            info['upstream'], info['upstream_fetch_failed'], ahead, behind)
    if not ahead and not behind:
        return 'local; in sync with %s' % info['upstream']
    return 'local; %d ahead of and %d behind %s' % (ahead, behind, info['upstream'])


def question(info, base, n, fetch_failed):
    """The ASK: line and its OPTION: lines for a tour of `n` commits. The orchestrator relays
    them to the human and runs whatever the chosen option names after `=>`; it composes
    nothing itself. Only a remote upstream yields the "tour the pushed state" option: a
    branch tracking a local branch has no pushed state to offer.

    No question when nothing is off: most of the time the human knows what they asked
    for, and a confirmation only costs them time. Unpushed commits alone are normal work
    in progress, and a repository without an origin remote has nothing to be stale
    against."""
    up = info.get('upstream') if info.get('remote_upstream') else None
    unreachable = fetch_failed and not fetch_failed.startswith('no remote named')
    if not (info.get('behind', 0) and up) and not unreachable:
        return []
    commits = 'this commit' if n == 1 else 'these %d commits' % n
    what = {'branch': 'on %s' % info.get('tip'), 'pr': 'of %s' % info.get('tip'),
            'commit': 'at %s' % info.get('tip'), 'range': 'in %s' % info.get('tip')}[info['kind']]
    ask = 'Tour %s %s%s?' % (commits, what, ' against %s' % base if base else '')
    ahead, behind = info.get('ahead', 0), info.get('behind', 0)
    if info['kind'] == 'branch' and info.get('local') and up:
        if ahead and behind:
            ask += ' Your branch is %d ahead of and %d behind %s.' % (ahead, behind, up)
        elif behind:
            ask += ' Your branch is %d behind %s.' % (behind, up)
        elif ahead:
            ask += ' That includes %d unpushed commit%s.' % (ahead, '' if ahead == 1 else 's')
    if fetch_failed and fetch_failed.startswith('no remote named'):
        ask += ' There is no origin remote, so the base is a local branch.'
    elif fetch_failed:
        ask += ' origin could not be reached (%s); the base may be stale.' % fetch_failed
    lines = ['ASK: ' + ask]
    desc = 'the local branch as it is' if info.get('local') and info['kind'] == 'branch' else 'as listed above'
    if ahead and up:
        desc += ', including %d unpushed commit%s' % (ahead, '' if ahead == 1 else 's')
    lines.append('OPTION: Tour %s | %s' % (commits, desc))
    if behind and up:
        lines.append('OPTION: Tour %s instead | the pushed state, %d commit%s you do not have locally => --setup %s'
                     % (up, behind, '' if behind == 1 else 's', up))
    stop = 'pull or rebase first, then start the tour again' if behind and up else 'nothing is generated'
    lines.append('OPTION: Stop | ' + stop)
    return lines


def main(argv):
    mode, arg, untracked = 'full', None, False
    args = list(argv)
    if args[:1] == ['--setup']:
        if len(args) != 2:
            sys.stderr.write('usage: difftour.py --setup <target>\n')
            return 2
        try:
            setup(args[1])
        except SetupError as e:
            sys.stderr.write('difftour: %s\n' % e)
            return 3
        return 0
    if args[:1] == ['--cleanup']:
        if len(args) != 2:
            sys.stderr.write('usage: difftour.py --cleanup <working dir>\n')
            return 2
        remove_source_copy(args[1])
        return 0
    if '--' not in args:
        sys.stderr.write(__doc__)
        return 2
    opts, rest = args[:args.index('--')], args[args.index('--') + 1:]
    i = 0
    while i < len(opts):
        o = opts[i]
        if o == '--untracked':
            untracked = True
        elif o == '--ids':
            mode = 'ids'
        elif o in ('--only', '--assemble'):
            mode, arg = o[2:], opts[i + 1]
            i += 1
        else:
            sys.stderr.write('unknown option %s\n' % o)
            return 2
        i += 1
    fragments = []
    if '++' in rest:
        rest, fragments = rest[:rest.index('++')], rest[rest.index('++') + 1:]
        fragments = expand_fragments(fragments, arg if mode == 'assemble' else None)

    text = run_git(rest)
    flags = moved_flags(rest, text)
    if untracked:
        text, flags = with_untracked(text, flags)
    hunks = parse(text, flags)

    if mode == 'ids':
        for h in hunks:
            print(h.marker())
    elif mode == 'only':
        wanted = set(arg.split(','))
        for h in hunks:
            if h.id in wanted:
                sys.stdout.write(h.text())
    elif mode == 'assemble':
        assemble(arg, hunks, fragments, rest)
    else:
        sys.stdout.write(full_text(hunks))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
