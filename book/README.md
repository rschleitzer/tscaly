# The tscaly Book

Three books in one DocBook document, a set: *Installation*, the *User's
Guide* and the *Developer's Guide*. The chapter "How These Books Are Made"
of the Developer's Guide (`chapters/dev-books.xml`) says all of this in
full, with what must hold when the books are changed.

| | |
|---|---|
| `tscaly-book.xml` | the set: three books, every chapter an entity |
| `chapters/` | a file for each chapter and appendix, named by its ID |
| `src/` | the templates of the chapters that show commands and their output |
| `examples/` | the examples of the chapters, in directories named by the chapter's ID (`install-first-run`, and `install-first-run-js` for what needs a node); `lib/`, scripts they share; `run.sh` |
| `tools/` | `build.py`, `names.py`, `languages.py`, `set.sh` |
| `style/` | the two stylesheets of the books, a few lines over the outfit's |
| `docbook/` | a copy of the dazy outfit for DocBook (document type, stylesheets), where it is laid: it is not in the repository (`.gitignore`) |

All commands are run from the root of the repository.

## Setting the books

The engine is [dazzle](https://github.com/rschleitzer/dazzle): the `dazzle` on the PATH, or the
program `DAZZLE` names.

```sh
book/tools/set.sh pdf out                    # out/tscaly-install.pdf, tscaly-user.pdf, tscaly-developer.pdf
SET_PDFS=.. book/tools/set.sh html out/html  # the pages of all three books, index.html first
```

The books are set with the dazy outfit for DocBook, which is not in this
repository: with the copy in `book/docbook` where one is laid (below), else
with a [dazy](https://github.com/rschleitzer/dazy) checkout beside this
repository, or with the one `OUTFIT` names (its `docbook/outfit.py`).
Nothing is written into the tree. The
script says the pages and the fonts of each PDF and the number of pages of
HTML; of whatever else the engine says it shows the first lines, and
that is to be mended.

## Examples that run again

A command a book shows with its output is a file `examples/<directory>/<name>.cmd`,
and what it printed is recorded beside it in `expected/`. The script runs
them again with the compiler and holds what they give against what is
recorded:

```sh
TSCALY=./tscaly_exec book/examples/run.sh             # all; status 1 when something differs
TSCALY=./tscaly_exec book/examples/run.sh dev-books   # one chapter's
```

A directory says in its file `needs` what it needs beyond the compiler
(`node`, `go`, `reference`, `python3`, `scaly`) and is skipped by name
where that is not there; `TSCALY_REFERENCE` names the reference where it
is not the submodule. The head of `examples/run.sh` has the rest.

## Changing a chapter

A chapter with a template is changed in `src/`, never in `chapters/`:

```sh
TSCALY=./tscaly_exec book/examples/run.sh --record dev-books   # expected/ anew; read its diff
python3 book/tools/build.py dev-books                          # chapters/dev-books.xml from src/dev-books.xml
```

## The checks

```sh
python3 book/tools/build.py --check
cd book && xmllint --noout --valid tscaly-book.xml
```

The first needs only python3 (the second, the copy of the outfit in
`book/docbook`): every chapter is what its template gives;
what the Developer's Guide marks up as a file or a name of the sources is
one, every listing says its language, every chapter has the ID its file is
named after (`names.py`); a set in another language holds the IDs of the
English one (`languages.py`; none is written yet). The second asks a parser
whether the document is valid.

## The outfit

`docbook/` is a copy of the outfit, laid by `docbook/outfit.py` of a
[dazy](https://github.com/rschleitzer/dazy) checkout: `python3
docbook/outfit.py <this repository>/book/docbook` there lays it, and takes
a newer one. It is not kept in this repository (`.gitignore` has its line)
and not changed here. What these books want otherwise is said in `style/`.
