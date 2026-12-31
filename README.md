# tscaly

A port of the TypeScript compiler — [microsoft/typescript-go](https://github.com/microsoft/typescript-go),
TypeScript 7 — from Go to [Scaly](https://scaly.io).

Scaly is a language with region-based memory management the compiler infers,
functions it checks to be pure, and loops that run in parallel because of
both. Everything written in Scaly before this was also designed in Scaly.
tscaly is the test on foreign ground: a large program nobody here designed,
with a garbage collector and goroutines in its bones, a golden-master suite
that makes conformance measurable, and published numbers to be measured
against.

What is ported: scanner, parser, binder, checker, the transformers, the
emitter with declaration emit, and the command-line driver. The language
service is not.

## Build

Install Scaly (`curl -fsSL https://scaly.io/install.sh | sh`, or see
[scaly.io/download](https://scaly.io/download/)), then from this directory:

```sh
scaly build packages/tscaly/0.2.0/tscaly_exec.scaly --release -o tscaly_exec
```

The compiler finds the port's three packages — `tsbase`, `tscaly`,
`tsdriver` — in `packages/` here and the standard library in the
installation. The build takes about 40 seconds and 5.5 GB
of memory.

## Test

The tests compare the port with the reference, unit by unit, over the
reference's own corpus. They need the submodule and Go (to build the
reference's dump programs):

```sh
git submodule update --init packages/tscaly/_submodules/typescript-go
packages/tscaly/tests/run.sh
```

The runner compares the port with the reference unit by unit in seven yardsticks
(scanner, parser, jsdoc, binder, flow, checker, emit) at corpus stage 1.

Stage 2 adds the TypeScript project's own corpus, a submodule of the
submodule (603 MB, a shallow clone is enough):

```sh
git -C packages/tscaly/_submodules/typescript-go submodule update --init --depth 1 _submodules/TypeScript
TSCALY_STAGE=2 packages/tscaly/tests/run.sh
```

## Measure

[`packages/tscaly/tools/bench/`](packages/tscaly/tools/bench/README.md) checks
all of VS Code with tsc, tsgo and this port, and says what was measured,
when, and what it cost — memory included.

## Books

Three handbooks, in English and in German, a DocBook document each in
[`book/`](book/README.md):
*Installation* (what is needed, building the compiler, a first run, the
suite), the *User's Guide* (the program as it is, what is ported and what
is not, how its answers and its speed compare with the original's) and the
*Developer's Guide* (how the port is made, and what must hold when it is
changed). [dazzle](https://github.com/rschleitzer/dazzle) sets them, with
the outfit for DocBook of a [dazy](https://github.com/rschleitzer/dazy)
checkout beside this repository (or the one `OUTFIT` names, its
`docbook/outfit.py`):

```sh
book/tools/set.sh pdf out                    # out/tscaly-install.pdf, tscaly-user.pdf, tscaly-developer.pdf
SET_PDFS=.. book/tools/set.sh html out/html  # the pages of all three, index.html first
book/tools/set.sh pdf out de                 # the German books, into out/de
```

The commands the books show with their output are examples, and a script
runs them again with the compiler built above and holds what they give
against what the books show:

```sh
TSCALY=./tscaly_exec book/examples/run.sh
```

## Layout and license

The sources are in `packages/tscaly/0.2.0/`; origin, the pinned upstream
commit and the statement of changes are in
[`packages/tscaly/README.md`](packages/tscaly/README.md).

Apache License 2.0, like the original: see [`LICENSE`](LICENSE) and
[`packages/tscaly/NOTICE.txt`](packages/tscaly/NOTICE.txt).
