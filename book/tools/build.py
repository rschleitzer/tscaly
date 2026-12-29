#!/usr/bin/env python3
"""build.py [--check] [name ...] -- chapters from their templates:
src/<name>.xml -> chapters/<name>.xml, with every @@directive@@ replaced by
what the example files and the recorded outputs hold. The chapters are
those of the three books of the set, tscaly-book.xml; a chapter of the set
in another language is <language>/<name>, src/de/install-first-run.xml ->
chapters/de/install-first-run.xml, and takes from the same examples.

  @@cmd <dir>/<name>@@             the command line of examples/<dir>/<name>.cmd
  @@exp <dir>/<file>@@             what a command gave
                                   (examples/<dir>/expected/<file>)
  @@lines <dir>/<file> <a> <b>@@   lines a to b of that
  @@file <dir>/<file>@@            a file of the examples, whole
  @@flines <dir>/<file> <a> <b>@@  lines a to b of a file

A directive stands alone as the content of a programlisting or a screen;
what it brings is escaped (&, <, >) and loses the line ends at its end.
A chapter without a template -- one that shows no command -- is written by
hand in chapters/ and left alone. Index terms are written by hand, in a
template as in a chapter.

--check writes nothing and says which chapters are not what their templates
give (exit 1 if any). Asked of all chapters, --check then runs the checks
beside this script, which need no engine either: names.py (what the
Developer's Guide marks up as a file or a name of the sources is one) and
languages.py (a set in another language is the English one chapter by
chapter); what they say is shown, and a failure of theirs is one of this."""
import re, sys, os, glob, subprocess
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EX = os.path.join(S, 'examples')
OUT = os.path.join(S, 'chapters')

DIRECTIVE = r'@@(\w+) ([^@\n]+)@@'

class Wrong(Exception):
    pass

def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def read(*parts):
    path = os.path.join(EX, *parts)
    try:
        with open(path, encoding='utf-8') as f:
            return f.read()
    except OSError:
        raise Wrong('no file examples/' + '/'.join(parts))
    except UnicodeDecodeError:
        raise Wrong('examples/' + '/'.join(parts) + ' is not UTF-8')

def expected(arg):
    if '/' not in arg: raise Wrong('wants <dir>/<file>')
    d, f = arg.split('/', 1)
    return read(d, 'expected', f)

def some(text, a, b):
    lines = text.split('\n')
    a, b = int(a), int(b)
    if not 1 <= a <= b <= len(text.rstrip('\n').split('\n')):
        raise Wrong(f'lines {a} to {b} of {len(text.rstrip(chr(10)).split(chr(10)))}')
    return '\n'.join(lines[a - 1:b])

def directive(m):
    kind, arg = m.group(1), m.group(2).strip()
    try:
        if kind == 'cmd':
            return esc(read(arg + '.cmd').rstrip('\n'))
        if kind == 'exp':
            return esc(expected(arg).rstrip('\n'))
        if kind == 'file':
            return esc(read(arg).rstrip('\n'))
        if kind in ('lines', 'flines'):
            parts = arg.split()
            if len(parts) != 3 or not (parts[1].isdigit() and parts[2].isdigit()):
                raise Wrong('wants <dir>/<file> <a> <b>')
            return esc(some(expected(parts[0]) if kind == 'lines' else read(parts[0]), parts[1], parts[2]))
        raise Wrong('is no directive (cmd, exp, lines, file, flines)')
    except Wrong as e:
        raise Wrong(f'@@{kind} {arg}@@: {e}')

def built(name):
    with open(f'{S}/src/{name}.xml', encoding='utf-8') as f:
        t = f.read()
    # (what a directive brings is not read again: a file shown may hold
    # at signs of its own)
    rest = re.sub(DIRECTIVE, '', t)
    if '@@' in rest:
        line = next(l for l in rest.split('\n') if '@@' in l)
        raise Wrong('a directive that is not understood: ' + line.strip()[:120])
    return re.sub(DIRECTIVE, directive, t)

if __name__ == '__main__':
    args = sys.argv[1:]
    check = '--check' in args
    given = [a[:-4] if a.endswith('.xml') else a for a in args if a != '--check']
    # (the templates of the English chapters, then those of each other language)
    names = given or ([os.path.basename(p)[:-4] for p in sorted(glob.glob(S + '/src/*.xml'))]
                      + [os.path.relpath(p, S + '/src')[:-4].replace(os.sep, '/') for p in sorted(glob.glob(S + '/src/*/*.xml'))])
    other = 0
    for name in names:
        if not os.path.exists(f'{S}/src/{name}.xml'):
            print(f'{name}: no template src/{name}.xml'); other += 1; continue
        try:
            t = built(name)
        except Wrong as e:
            print(f'src/{name}.xml: {e}'); other += 1; continue
        if check:
            try:
                with open(f'{OUT}/{name}.xml', encoding='utf-8') as f:
                    same = f.read() == t
            except OSError:
                same = False
            print(name, 'as its template gives it' if same else 'IS NOT what its template gives')
            other += not same
            continue
        os.makedirs(os.path.dirname(f'{OUT}/{name}.xml'), exist_ok=True)
        with open(f'{OUT}/{name}.xml', 'w', encoding='utf-8') as f:
            f.write(t)
        words = len(re.sub(r'<[^>]+>', ' ', t).split())
        print(name, words, 'words')
    if check and not given:
        for script in ('names.py', 'languages.py'):
            held = subprocess.run([sys.executable, '-I', os.path.join(S, 'tools', script)], capture_output=True, text=True)
            print((held.stdout + held.stderr).rstrip('\n'))
            other += held.returncode != 0
    if other:
        raise SystemExit(1)
