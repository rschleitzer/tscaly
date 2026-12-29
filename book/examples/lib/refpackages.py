#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""
refpackages.py -- a script of The tscaly Book, not of the port.

The reference's packages held against the port's sources, by NAME: for every
directory of internal/ in the reference (microsoft/typescript-go, the
submodule), its Go files without the tests, their lines, the functions they
define, how many of those have a function or a procedure of the same name in
the port (fooBar there, foo_bar here), and the port's file that defines most
of them.

  refpackages.py              one line for each directory of internal/
  refpackages.py PACKAGE      one line for each Go file of internal/PACKAGE
                              (PACKAGE may be a path: execute/build)

It is the measure of packages/tscaly/tests/coverage.sh, taken over every
package, and it is wrong in both directions as that one is: a name the port
folded into its caller, or wrote with a prefix, is not counted, and a name as
common as `string` or `visit` is counted wherever it stands. A low number is
a place to look, never a proof; a directory with no file of the port behind
it shows as a handful of such common names spread over many files.

Python 3, standard library only; it reads and writes no file but those named.
"""
import collections
import glob
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
REFERENCE = os.environ.get("TSCALY_REFERENCE") or os.path.join(
    ROOT, "packages", "tscaly", "_submodules", "typescript-go")
INTERNAL = os.path.join(REFERENCE, "internal")
PORT = ("tsbase", "tscaly", "tsdriver")

GO_FUNCTION = re.compile(r"^func (?:\([^)]*\)\s*)?([A-Za-z_][A-Za-z0-9_]*)[\[(]", re.M)
PORT_ROUTINE = re.compile(r"^\s*(?:function|procedure)\s+([a-z_][a-z0-9_]*)", re.M)


def snake(name):
    s = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", name)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s).lower()


def version_dir(package):
    d = os.path.join(ROOT, "packages", package)
    versions = [v for v in os.listdir(d) if v[:1].isdigit()]
    versions.sort(key=lambda v: tuple(int(x) for x in v.split(".")))
    return os.path.join(d, versions[-1])


def port_routines():
    """name -> the files of the port that define it"""
    where = collections.defaultdict(set)
    for package in PORT:
        d = version_dir(package)
        for f in sorted(glob.glob(os.path.join(d, "*.scaly")) + glob.glob(os.path.join(d, package, "*.scaly"))):
            text = io.open(f, encoding="utf-8").read()
            for name in PORT_ROUTINE.findall(text):
                where[name].add(os.path.basename(f))
    return where


def go_files(directory):
    found = []
    for root, dirs, names in os.walk(directory):
        dirs.sort()
        for name in sorted(names):
            if name.endswith(".go") and not name.endswith("_test.go"):
                found.append(os.path.join(root, name))
    return found


def measure(files, where):
    lines = functions = named = 0
    homes = collections.Counter()
    for f in files:
        text = io.open(f, encoding="utf-8", errors="replace").read()
        lines += text.count("\n")
        for name in GO_FUNCTION.findall(text):
            functions += 1
            at = where.get(snake(name))
            if at:
                named += 1
                for home in at:
                    homes[home] += 1
    home = "-"
    if homes:
        best = max(homes.values())
        home = sorted(h for h, n in homes.items() if n == best)[0]
    return lines, functions, named, home


def main():
    if not os.path.isdir(INTERNAL):
        sys.stderr.write("refpackages.py: no reference at " + REFERENCE + "\n")
        return 2
    where = port_routines()
    rows = []
    if len(sys.argv) > 1:
        directory = os.path.join(INTERNAL, sys.argv[1])
        if not os.path.isdir(directory):
            sys.stderr.write("refpackages.py: no directory internal/" + sys.argv[1] + "\n")
            return 2
        for f in go_files(directory):
            rows.append((os.path.relpath(f, directory).replace(os.sep, "/"), 1) + measure([f], where))
    else:
        for name in sorted(os.listdir(INTERNAL)):
            directory = os.path.join(INTERNAL, name)
            if os.path.isdir(directory):
                files = go_files(directory)
                rows.append((name, len(files)) + measure(files, where))
    width = max(len(r[0]) for r in rows)
    print("%-*s %5s %7s %9s %6s  %s" % (width, "", "files", "lines", "functions", "named", "mostly in"))
    total = [0, 0, 0, 0]
    for name, files, lines, functions, named, home in rows:
        print("%-*s %5d %7d %9d %6d  %s" % (width, name, files, lines, functions, named, home))
        for i, v in enumerate((files, lines, functions, named)):
            total[i] += v
    print("%-*s %5d %7d %9d %6d" % (width, "all", total[0], total[1], total[2], total[3]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
