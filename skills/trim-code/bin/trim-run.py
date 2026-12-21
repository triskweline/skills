#!/usr/bin/env python3
"""Snapshots, patches and undo for a trim-code run.

  trim-run.py init <diff-slug> [--base <rev>]
      Make the run directory, named <today>-<diff-slug> (so leave the date out of the slug),
      take the `start` snapshot and print the directory's path.
      With --base, also write diff.patch: the change from <rev>'s tree to `start`, new
      files included, for the passes.
  trim-run.py before <run> <code>
      Snapshot the working tree before applying the idea <code>, e.g. R7.
  trim-run.py after <run> <code> <idea-slug>
      Snapshot it after the idea is applied and its tests pass, and write its patch.
  trim-run.py undo <run> <code>
      Reverse an applied idea, or one still in progress. If later changes touched the
      same lines, merge, leave conflict markers and list the files that have them.
  trim-run.py check <run>
      Say for each applied idea whether it can still be undone on its own, and if not,
      which later ideas are in the way, or that work outside the run touched its lines.
  trim-run.py status [<run>]
      List the ideas of a run: applied, in progress or undone. Without <run>, list this
      repository's runs, newest first.

A snapshot is a tree id in a file, written with a temporary index inside the run
directory, so the human's index and branches stay alone and new files are included.
Every git command runs from the repository root, wherever the script is called from.
Needs only python3 and git.
"""

import datetime
import os
import re
import shutil
import subprocess
import sys

CODE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9._-]*$')


def die(message):
    sys.stderr.write('trim-run: %s\n' % message)
    sys.exit(2)


def git(root, *args, index=None, check=True):
    env = dict(os.environ)
    if index:
        env['GIT_INDEX_FILE'] = index
    result = subprocess.run(('git',) + args, cwd=root, env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, universal_newlines=True)
    if check and result.returncode != 0:
        die('git %s failed:\n%s' % (' '.join(args), result.stderr.strip()))
    return result


def repo_root():
    result = subprocess.run(['git', 'rev-parse', '--show-toplevel'], stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, universal_newlines=True)
    if result.returncode != 0:
        die('not inside a git repository')
    return result.stdout.strip()


def run_parents(root):
    """Where this repository's runs go: tmp/trim-code/ if git ignores it, else /tmp."""
    inside = os.path.join(root, 'tmp', 'trim-code')
    ignored = git(root, 'check-ignore', '-q', 'tmp/trim-code/x', check=False).returncode == 0
    outside = os.path.join('/tmp', 'trim-code')
    return (inside, '') if ignored else (outside, os.path.basename(root) + '-')


def snapshot(root, run, name):
    index = os.path.join(run, 'index')
    git(root, 'add', '-A', index=index)
    tree = git(root, 'write-tree', index=index).stdout.strip()
    with open(os.path.join(run, name), 'w') as f:
        f.write(tree + '\n')
    return tree


def read_tree(run, name):
    path = os.path.join(run, name)
    if not os.path.isfile(path):
        return None
    with open(path) as f:
        return f.read().strip()


def write_patch(root, a, b, path):
    patch = git(root, 'diff-tree', '-p', '--binary', a, b).stdout
    with open(path, 'w') as f:
        f.write(patch)


def open_run(arg):
    run = os.path.abspath(arg)
    if not os.path.isfile(os.path.join(run, 'start')):
        die('%s is not a trim-code run directory (no start snapshot)' % run)
    return run


def code_arg(code):
    if not CODE.match(code):
        die('not an idea code: %r' % code)
    return code


def patch_of(run, code):
    for name in sorted(os.listdir(run)):
        if name.startswith(code + '-') and name.endswith('.patch'):
            return os.path.join(run, name)
    return None


def ideas(run):
    """Each idea code with its state, in the order the ideas were started."""
    found = []
    for name in os.listdir(run):
        if name.endswith('.before'):
            code = name[:-len('.before')]
            found.append((os.path.getmtime(os.path.join(run, name)), code))
    result = []
    for _, code in sorted(found):
        if os.path.exists(os.path.join(run, code + '.undone')):
            state = 'undone'
        elif os.path.exists(os.path.join(run, code + '.after')):
            state = 'applied'
        else:
            state = 'in progress'
        result.append((code, state))
    return result


def cmd_init(args):
    if not args:
        die('usage: trim-run.py init <diff-slug> [--base <rev>]')
    slug, base = args[0], None
    if args[1:2] == ['--base'] and len(args) == 3:
        base = args[2]
    elif len(args) != 1:
        die('usage: trim-run.py init <diff-slug> [--base <rev>]')
    if not CODE.match(slug):
        die('not a slug: %r' % slug)
    root = repo_root()
    parent, prefix = run_parents(root)
    stem = os.path.join(parent, '%s%s-%s' % (prefix, datetime.date.today().isoformat(), slug))
    run, n = stem, 1
    while os.path.exists(run):
        n += 1
        run = '%s-%d' % (stem, n)
    os.makedirs(run)
    # Start from the human's index so unchanged files need no hashing; it is a copy.
    real_index = git(root, 'rev-parse', '--git-path', 'index').stdout.strip()
    real_index = os.path.join(root, real_index)
    if os.path.isfile(real_index):
        shutil.copyfile(real_index, os.path.join(run, 'index'))
    start = snapshot(root, run, 'start')
    if base:
        base_tree = git(root, 'rev-parse', '--verify', base + '^{tree}').stdout.strip()
        write_patch(root, base_tree, start, os.path.join(run, 'diff.patch'))
    print(run)


def cmd_before(args):
    if len(args) != 2:
        die('usage: trim-run.py before <run> <code>')
    run, code = open_run(args[0]), code_arg(args[1])
    root = repo_root()
    for stale in (code + '.after', code + '.undone'):
        if os.path.exists(os.path.join(run, stale)):
            os.remove(os.path.join(run, stale))
    old = patch_of(run, code)
    if old:
        os.remove(old)
    snapshot(root, run, code + '.before')
    print('%s: before taken' % code)


def cmd_after(args):
    if len(args) != 3:
        die('usage: trim-run.py after <run> <code> <idea-slug>')
    run, code, slug = open_run(args[0]), code_arg(args[1]), args[2]
    if not CODE.match(slug):
        die('not a slug: %r' % slug)
    root = repo_root()
    before = read_tree(run, code + '.before')
    if not before:
        die('%s has no before snapshot; take it before applying the idea' % code)
    after = snapshot(root, run, code + '.after')
    patch = os.path.join(run, '%s-%s.patch' % (code, slug))
    write_patch(root, before, after, patch)
    print(patch)


def cmd_undo(args):
    if len(args) != 2:
        die('usage: trim-run.py undo <run> <code>')
    run, code = open_run(args[0]), code_arg(args[1])
    root = repo_root()
    before = read_tree(run, code + '.before')
    if not before:
        die('%s has no before snapshot' % code)
    if os.path.exists(os.path.join(run, code + '.undone')):
        die('%s is already undone' % code)
    patch = patch_of(run, code)
    if not read_tree(run, code + '.after') or not patch:
        # Still in progress: reverse its whole difference from the before snapshot.
        now = snapshot(root, run, code + '.now')
        patch = os.path.join(run, '%s-in-progress.patch' % code)
        write_patch(root, before, now, patch)
    if os.path.getsize(patch) == 0:
        open(os.path.join(run, code + '.undone'), 'w').close()
        print('%s: undone, it had changed nothing' % code)
        return
    if git(root, 'apply', '-R', patch, check=False).returncode == 0:
        open(os.path.join(run, code + '.undone'), 'w').close()
        print('%s: undone' % code)
        return
    index = os.path.join(run, 'index')
    git(root, 'add', '-A', index=index)
    merge = git(root, 'apply', '-R', '--3way', patch, index=index, check=False)
    unmerged = git(root, 'ls-files', '-u', index=index).stdout.splitlines()
    files = sorted(set(line.split('\t', 1)[1] for line in unmerged if '\t' in line))
    if merge.returncode != 0 and not files:
        die('%s could not be undone mechanically, nothing changed. Undo it by hand, using %s '
            'as the description of what to undo:\n%s' % (code, patch, merge.stderr.strip()))
    open(os.path.join(run, code + '.undone'), 'w').close()
    if merge.returncode == 0:
        print('%s: undone with a merge, no conflicts' % code)
    else:
        print('%s: undone with conflicts; resolve the markers using %s as the description '
              'of what to undo' % (code, patch))
        for name in files:
            print('  conflict: %s' % name)
        sys.exit(1)


def in_the_way(root, run, code, patch, later):
    """Which later ideas block undoing `code` on its own: reverse them, newest first, in a
    scratch index holding the working tree, until `code`'s patch reverses cleanly there, then
    drop those that weren't needed after all. Returns their codes, or None if even reversing
    them all doesn't help: then work outside the run touched its lines. The working tree and
    the human's index stay alone."""
    index = os.path.join(run, 'check-index')

    def undoable_after(codes):
        if os.path.exists(index):
            os.remove(index)
        git(root, 'add', '-A', index=index)
        for other in codes:
            if git(root, 'apply', '-R', '--cached', patch_of(run, other),
                   index=index, check=False).returncode != 0:
                return False
        return git(root, 'apply', '-R', '--cached', '--check', patch,
                   index=index, check=False).returncode == 0

    try:
        git(root, 'add', '-A', index=index)
        reversed_codes = []
        for other in reversed(later):
            other_patch = patch_of(run, other)
            if not other_patch or git(root, 'apply', '-R', '--cached', other_patch,
                                      index=index, check=False).returncode != 0:
                continue
            reversed_codes.append(other)
            if git(root, 'apply', '-R', '--cached', '--check', patch,
                   index=index, check=False).returncode == 0:
                for other in list(reversed_codes):
                    rest = [c for c in reversed_codes if c != other]
                    if undoable_after(rest):
                        reversed_codes = rest
                return reversed_codes
        return None
    finally:
        if os.path.exists(index):
            os.remove(index)


def cmd_check(args):
    if len(args) != 1:
        die('usage: trim-run.py check <run>')
    run = open_run(args[0])
    root = repo_root()
    applied = [code for code, state in ideas(run) if state == 'applied']
    blocked = 0
    for i, code in enumerate(applied):
        patch = patch_of(run, code)
        if patch and git(root, 'apply', '-R', '--check', patch, check=False).returncode == 0:
            print('%s: can be undone on its own' % code)
            continue
        blocked += 1
        culprits = in_the_way(root, run, code, patch, applied[i + 1:]) if patch else None
        if culprits:
            print('%s: cannot be undone on its own: undo %s first' % (code, ', '.join(culprits)))
        else:
            print('%s: cannot be undone on its own: later work outside this run touched its lines' % code)
    sys.exit(1 if blocked else 0)


def cmd_status(args):
    if len(args) > 1:
        die('usage: trim-run.py status [<run>]')
    if not args:
        root = repo_root()
        parent, prefix = run_parents(root)
        runs = []
        if os.path.isdir(parent):
            for name in os.listdir(parent):
                path = os.path.join(parent, name)
                if name.startswith(prefix) and os.path.isfile(os.path.join(path, 'start')):
                    runs.append((os.path.getmtime(os.path.join(path, 'start')), path))
        if not runs:
            print('no trim-code runs for this repository in %s' % parent)
        for _, path in sorted(runs, reverse=True):
            print(path)
        return
    run = open_run(args[0])
    print('run: %s' % run)
    entries = ideas(run)
    if not entries:
        print('no ideas started yet')
    for code, state in entries:
        patch = patch_of(run, code) if state != 'in progress' else None
        print('%s: %s%s' % (code, state, '  ' + os.path.basename(patch) if patch else ''))


COMMANDS = {'init': cmd_init, 'before': cmd_before, 'after': cmd_after, 'undo': cmd_undo,
            'check': cmd_check, 'status': cmd_status}


def main(argv):
    if len(argv) < 2 or argv[1] not in COMMANDS:
        sys.stdout.write(__doc__)
        sys.exit(0 if len(argv) >= 2 and argv[1] in ('-h', '--help', 'help') else 2)
    COMMANDS[argv[1]](argv[2:])


if __name__ == '__main__':
    main(sys.argv)
