#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""
scenario.py -- a script of The tscaly Book, not of the port.

tscaly_exec has no file system of the machine: it replays a scenarios file,
a virtual tree of files and the steps of a command line, and prints what each
step left. This script writes such a file from files on disk, and reads the
program's answer.

  scenario.py make [options] STEP [+ STEP ...]
      writes the scenarios file to the standard output
      --name KEY          the scenario's key (default: scenario)
      --cwd PATH          the virtual current directory
                          (default: /home/src/workspaces/project)
      --case 0|1          file names without or with regard to case
      --root ROOT         a Windows-style root, e.g. c:/
      --env NAME=VALUE    an environment variable of the scenario (repeatable)
      --lib FILE          the text every default library file gets (deflib)
      --libs DIR          the real default libraries: every lib*.d.ts of DIR,
                          named by its path on disk (file-as), read by
                          tscaly_exec when first asked for
      --bundled           --libs with the directory of the reference, where
                          the repository this script lies in has it:
                          packages/tscaly/_submodules/typescript-go/
                          internal/bundled/libs
    STEP is  [--delete PATH] [--touch PATH] [--link PATH=TARGET] DIR [ARG ...]
      DIR                 every file under this directory is written into the
                          virtual tree, below the virtual current directory;
                          - for no files
      ARG ...             the arguments of the command line of this step
                          (none: a command line without arguments), or the
                          one word --cycle: a watching command's next round
      --delete, --touch, --link (repeatable) are applied after the files; a
      relative PATH is below the virtual current directory

  scenario.py show [--all] [--names] [--out DIR] [--cwd PATH] [ANSWER]
      reads what tscaly_exec --batch printed (a file, or the standard input)
      and prints for every step its exit status, the text the command wrote,
      and the files it wrote or deleted
      --all               the other blocks of the answer too, as they are
      --names             of a written file its name only, not its text
      --out DIR           the written files also as files below DIR, by their
                          path below the virtual current directory
      --cwd PATH          the virtual current directory, where it is not the
                          usual one (for --out and the names printed)

  scenario.py run [options] STEP [+ STEP ...]
      make, tscaly_exec --batch and show in one: the scenario goes to a
      temporary file, the tscaly_exec on the PATH replays it (with a stack of
      64 MB where the system allows), and the answer is shown. It takes the
      options of make and of show, and does two usual things that make leaves
      to its caller: without --lib, --libs and --bundled every default library
      file gets the text of small-lib.d.ts beside this script, and the
      scenario's environment has NO_COLOR=1, so the command writes plain text
      --color             no NO_COLOR

Python 3, standard library only.
"""
import os
import sys

CWD = "/home/src/workspaces/project"
LIB = "home/src/tslibs/TS/Lib"
SEPARATOR = "\x1f"
HERE = os.path.dirname(os.path.abspath(__file__))
BUNDLED = os.path.normpath(os.path.join(HERE, "..", "..", "..", "packages", "tscaly", "_submodules",
                                        "typescript-go", "internal", "bundled", "libs"))


def fail(text):
    sys.stderr.write("scenario.py: " + text + "\n")
    sys.exit(2)


def virtual(cwd, path):
    if path.startswith("/") or (len(path) > 1 and path[1] == ":"):
        return path
    return cwd.rstrip("/") + "/" + path


def files_below(directory):
    found = []
    for root, dirs, names in os.walk(directory):
        dirs.sort()
        for name in sorted(names):
            disk = os.path.join(root, name)
            found.append((os.path.relpath(disk, directory).replace(os.sep, "/"), disk))
    found.sort()
    return found


def make(args, write=None):
    name, cwd, case, root, lib, libs = "scenario", CWD, None, None, None, None
    env = []
    if write is None:
        write = sys.stdout.buffer.write
    while args and args[0].startswith("--") and args[0] not in ("--delete", "--touch", "--link"):
        option = args.pop(0)
        if option == "--bundled":
            libs = BUNDLED
            if not os.path.isdir(libs):
                fail("--bundled: the reference is not there (%s)" % libs)
            continue
        if not args:
            fail(option + " needs a value")
        value = args.pop(0)
        if option == "--name":
            name = value
        elif option == "--cwd":
            cwd = value
        elif option == "--case":
            case = value
        elif option == "--root":
            root = value
        elif option == "--env":
            env.append(value.split("=", 1) if "=" in value else [value, ""])
        elif option == "--lib":
            lib = value
        elif option == "--libs":
            libs = value
        else:
            fail("unknown option " + option)
    steps = [[]]
    for a in args:
        if a == "+":
            steps.append([])
        else:
            steps[-1].append(a)
    out = [b"==== TSCALY-SCENARIO " + name.encode() + b"\n"]
    out.append(b"cwd " + cwd.encode() + b"\n")
    if case is not None:
        out.append(b"case " + case.encode() + b"\n")
    if root is not None:
        out.append(b"root " + root.encode() + b"\n")
    for n, v in env:
        out.append(b"env " + n.encode() + b"\t" + v.encode() + b"\n")
    if lib is not None:
        with open(lib, "rb") as f:
            text = f.read()
        out.append(b"deflib %d\n" % len(text) + text + b"\n")
    for index, step in enumerate(steps):
        edits = []
        while step and step[0] in ("--delete", "--touch", "--link"):
            if len(step) < 2:
                fail(step[0] + " needs a path")
            edits.append((step[0], step[1]))
            step = step[2:]
        if not step:
            fail("step %d: a directory (or -) is needed" % index)
        directory, arguments = step[0], step[1:]
        out.append(b"step %d\n" % index)
        if index == 0 and libs is not None:
            for lib_name in sorted(os.listdir(libs)):
                if lib_name.startswith("lib") and lib_name.endswith(".d.ts"):
                    at = (root or "/") + LIB + "/" + lib_name
                    disk = os.path.abspath(os.path.join(libs, lib_name))
                    out.append(b"file-as " + at.encode() + b"\t" + disk.encode() + b"\n")
        if directory != "-":
            if not os.path.isdir(directory):
                fail("step %d: no directory %s" % (index, directory))
            for relative, disk in files_below(directory):
                with open(disk, "rb") as f:
                    text = f.read()
                out.append(b"write %d %s\n" % (len(text), virtual(cwd, relative).encode()))
                out.append(text + b"\n")
        for word, path in edits:
            if word == "--delete":
                out.append(b"delete " + virtual(cwd, path).encode() + b"\n")
            elif word == "--touch":
                out.append(b"touch " + virtual(cwd, path).encode() + b"\n")
            else:
                if "=" not in path:
                    fail("--link needs PATH=TARGET")
                link, target = path.split("=", 1)
                out.append(b"link " + virtual(cwd, link).encode() + b"\t" + virtual(cwd, target).encode() + b"\n")
        if arguments == ["--cycle"]:
            out.append(b"cycle\n")
        else:
            out.append(b"run " + SEPARATOR.join(arguments).encode() + b"\n")
    out.append(b"==== TSCALY-END\n")
    write(b"".join(out))


def read_tree(data, pos):
    """the tree at pos: {path: (written, text)}, and the position behind it"""
    tree = {}
    while pos < len(data) and not data.startswith(b"==== ", pos):
        end = data.index(b"\n", pos)
        line = data[pos:end]
        pos = end + 1
        if line.startswith(b"F "):
            _, _, written, length, path = line.split(b" ", 4)
            n = int(length)
            tree[path.decode()] = (written == b"1", data[pos:pos + n])
            pos += n + 1
        elif line.startswith(b"L "):
            tree[line.split(b" ", 2)[2].decode()] = (False, None)
        elif line.startswith(b"S "):
            tree[line[2:].split(b"\t", 1)[0].decode()] = (False, None)
    return tree, pos


def show(args):
    everything, names, out_dir, cwd, source = False, False, None, CWD, None
    while args:
        a = args.pop(0)
        if a == "--all":
            everything = True
        elif a == "--names":
            names = True
        elif a == "--out" and args:
            out_dir = args.pop(0)
        elif a == "--cwd" and args:
            cwd = args.pop(0)
        elif a.startswith("--"):
            fail("unknown option " + a)
        else:
            source = a
    if source is None:
        data = sys.stdin.buffer.read()
    else:
        with open(source, "rb") as f:
            data = f.read()
    w = sys.stdout.buffer.write
    prefix = cwd.rstrip("/") + "/"

    def short(path):
        return path[len(prefix):] if path.startswith(prefix) else path

    key, step, pre, pos = "", "", {}, 0
    while pos < len(data):
        end = data.find(b"\n", pos)
        if end < 0:
            end = len(data)
        line = data[pos:end].decode("utf-8", "replace")
        pos = end + 1
        if line.startswith("==== TSCALY-SCENARIO "):
            key = line[len("==== TSCALY-SCENARIO "):]
        elif line.startswith("==== TSCALY-STEP "):
            step = line[len("==== TSCALY-STEP "):]
            w(("== %s, step %s\n" % (key, step)).encode())
        elif line == "==== PRE":
            pre, pos = read_tree(data, pos)
        elif line.startswith("==== EXIT "):
            w(("exit status: %s\n" % line[len("==== EXIT "):]).encode())
        elif line.startswith("==== UNPORTED "):
            w(("UNPORTED: %s\n" % line[len("==== UNPORTED "):]).encode())
        elif line.startswith("==== OUTPUT "):
            n = int(line.split(" ")[2])
            text = data[pos:pos + n]
            pos += n + 1
            w(text)
            if text and not text.endswith(b"\n"):
                w(b"\n")
        elif line == "==== POST":
            post, pos = read_tree(data, pos)
            for path in sorted(post):
                written, text = post[path]
                if not written or text is None:
                    continue
                w(("-- wrote %s\n" % short(path)).encode())
                if not names:
                    w(text)
                    if text and not text.endswith(b"\n"):
                        w(b"\n")
                if out_dir is not None:
                    target = os.path.join(out_dir, short(path).lstrip("/"))
                    os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
                    with open(target, "wb") as f:
                        f.write(text)
            for path in sorted(pre):
                if path not in post:
                    w(("-- deleted %s\n" % short(path)).encode())
        elif line.startswith("==== ") and line != "==== TSCALY-END":
            # WATCH, PROGRAMS, SHADOW-FILE, SHADOW-OUTPUT: a count, then the text
            words = line.split(" ")
            if len(words) > 2 and words[2].isdigit():
                n = int(words[2])
                if everything:
                    w((line + "\n").encode())
                    w(data[pos:pos + n] + b"\n")
                pos += n + 1
            elif everything:
                w((line + "\n").encode())


def run(args):
    import subprocess
    import tempfile
    making, showing, color, cwd = [], [], False, None
    while args and args[0].startswith("--") and args[0] not in ("--delete", "--touch", "--link"):
        option = args.pop(0)
        if option == "--color":
            color = True
        elif option == "--bundled":
            making.append(option)
        elif option in ("--all", "--names"):
            showing.append(option)
        elif not args:
            fail(option + " needs a value")
        elif option == "--out":
            showing += [option, args.pop(0)]
        else:
            if option == "--cwd":
                cwd = args[0]
            making += [option, args.pop(0)]
    if cwd is not None:
        showing += ["--cwd", cwd]
    if "--lib" not in making and "--libs" not in making and "--bundled" not in making:
        making += ["--lib", os.path.join(HERE, "small-lib.d.ts")]
    if not color:
        making += ["--env", "NO_COLOR=1"]
    with tempfile.TemporaryDirectory() as scratch:
        scenario = os.path.join(scratch, "scenario")
        answer = os.path.join(scratch, "answer")
        with open(scenario, "wb") as f:
            make(making + args, f.write)
        with open(answer, "wb") as f:
            status = subprocess.call(["sh", "-c", 'ulimit -s 65520 2>/dev/null; exec tscaly_exec --batch "$0"', scenario], stdout=f)
        show(showing + [answer])
    if status != 0:
        fail("tscaly_exec ended with status %d" % status)


def main():
    args = sys.argv[1:]
    if args and args[0] == "make":
        make(args[1:])
    elif args and args[0] == "show":
        show(args[1:])
    elif args and args[0] == "run":
        run(args[1:])
    else:
        sys.stderr.write(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main()
