#!/usr/bin/env bash
# book/examples/run.sh -- run every example of The tscaly Book again and hold
# what the compiler gives against what the books show. (The book is a set of
# three -- Installation, the User's Guide, the Developer's Guide --, and the
# examples of all three lie here, a directory for a chapter, named by the
# chapter's ID; where some commands of a chapter need what the others do
# not, they have a directory of their own, named by the ID with a word
# behind it.)
#
#   book/examples/run.sh [--record] [directory ...]
#
#   TSCALY            the compiler (default: the tscaly_exec on the PATH,
#                     the name the README builds it under)
#   TSCALY_REFERENCE  the directory of the reference, microsoft/typescript-go
#                     at the commit the port follows (default: the submodule,
#                     packages/tscaly/_submodules/typescript-go of this
#                     tree). It is there only if it has files (go.mod); the
#                     commands find its directory under the same name
#   NODE              the node to run with (default: the one on the PATH)
#
# A directory holds the examples of one chapter:
#
#   <file>           a file the chapter shows, or one a command reads
#   name.cmd         one command line, as the book prints it. The commands
#                    of a directory are run by sh in the order of their
#                    names, in a scratch COPY of the directory, with the
#                    compiler on the PATH as tscaly_exec and nothing to
#                    read on the standard input. The copy lies
#                    in a tree like this repository's -- at
#                    book/examples/<directory>, with lib/ beside it and
#                    README.md, LICENSE and packages/ three levels up --,
#                    so a command names a script of the repository as a
#                    reader standing in the directory would:
#                    ../../../packages/tscaly/tools/bench/mkscenario.py.
#                    Of book/ the tree has, as copies, the set documents,
#                    tools/, style/ and, where the copy of the outfit is
#                    laid, docbook/ (so ../../tools/names.py runs there),
#                    and not the chapters and their templates.
#                    Where TSCALY_REFERENCE names another directory than
#                    the submodule's, the copy's tree has it at the
#                    submodule's place. Nothing else is set: a command
#                    that needs a deeper stack says so itself (ulimit -s),
#                    as a reader must
#   needs            optional: what the directory needs beyond the
#                    compiler, a word a line --
#                      node       a node that starts (to run what was
#                                 emitted)
#                      go         a Go toolchain
#                      reference  the reference (TSCALY_REFERENCE)
#                      python3    a python3
#                      scaly      an installed Scaly: the directory BUILDS
#                                 something, and is run only when it is
#                                 named on the command line.
#                    A directory whose need is not met is skipped by name
#   unkept           optional: shell patterns, one a line, of files a command
#                    writes that are neither recorded nor compared (a
#                    scenario with the text of the default libraries in it)
#   expected/        what the commands of the directory leave behind:
#     name.out       what name.cmd wrote to the standard output (no file:
#                    nothing)
#     name.err       what it wrote to the standard error (no file: nothing)
#     name.status    its exit status, where that is not 0
#     <file>         a file a command wrote, at the place it wrote it
#
# lib/ is no chapter's directory: it holds the scripts of the BOOK that
# examples share, and is laid beside every copy (../lib/<script>).
#
# --record writes expected/ anew from what the compiler gives now: for
# looking at with a diff after the compiler changed, not for making a
# failure go away. The exit status is 0 when everything run is as expected,
# 1 when something differs, 2 when there is nothing to run with.

HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
RECORD=
if [ "${1:-}" = "--record" ]; then RECORD=1; shift; fi

TSCALY="${TSCALY:-$(command -v tscaly_exec || true)}"
if [ -z "$TSCALY" ] || [ ! -x "$TSCALY" ] || [ -d "$TSCALY" ]; then
  echo "examples: no tscaly_exec on the PATH (or set TSCALY=<the compiler>)" >&2; exit 2
fi

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
mkdir "$WORK/bin"
ln -s "$(cd "$(dirname "$TSCALY")" && pwd)/$(basename "$TSCALY")" "$WORK/bin/tscaly_exec"

# a node is asked whether it starts, not whether one is found
NODE="${NODE:-$(command -v node || true)}"
if [ -n "$NODE" ] && { "$NODE" -e 0 > /dev/null 2>&1; } 2> /dev/null; then
  ln -s "$(cd "$(dirname "$NODE")" && pwd)/$(basename "$NODE")" "$WORK/bin/node"
else
  NODE=
fi
export PATH="$WORK/bin:$PATH"

# the reference: there only if it has files
REFERENCE="${TSCALY_REFERENCE:-$ROOT/packages/tscaly/_submodules/typescript-go}"
if [ -f "$REFERENCE/go.mod" ]; then
  REFERENCE="$(cd "$REFERENCE" && pwd)"
  export TSCALY_REFERENCE="$REFERENCE"
else
  REFERENCE=
  unset TSCALY_REFERENCE
fi

# the tree the copies lie in: what the repository has at its top, and the
# reference at the submodule's place
TREE="$WORK/tree"
mkdir -p "$TREE/book/examples" "$TREE/packages/tscaly/_submodules"
for e in "$ROOT"/*; do
  case "$(basename "$e")" in book|packages) ;; *) ln -s "$e" "$TREE/" ;; esac
done
for e in "$ROOT"/packages/*; do
  case "$(basename "$e")" in tscaly) ;; *) ln -s "$e" "$TREE/packages/" ;; esac
done
for e in "$ROOT"/packages/tscaly/*; do
  case "$(basename "$e")" in _submodules) ;; *) ln -s "$e" "$TREE/packages/tscaly/" ;; esac
done
[ -n "$REFERENCE" ] && ln -s "$REFERENCE" "$TREE/packages/tscaly/_submodules/typescript-go"
[ -d "$HERE/lib" ] && cp -R "$HERE/lib" "$TREE/book/examples/lib"
# (of the books: what sets and checks them, as copies -- a command that
# wrote there would else write into this tree)
for e in "$ROOT"/book/*.xml "$ROOT/book/tools" "$ROOT/book/style" "$ROOT/book/docbook"; do
  [ -e "$e" ] && cp -R "$e" "$TREE/book/"
done

NAMED=
if [ $# -gt 0 ]; then
  DIRS=("$@"); NAMED=1
else
  DIRS=()
  for d in "$HERE"/*/; do
    [ -d "$d" ] || continue
    [ "$(basename "$d")" = lib ] || DIRS+=("$(basename "$d")")
  done
fi

# met <word>: is what a directory needs there?
met() {
  case "$1" in
    node)      [ -n "$NODE" ] ;;
    go)        command -v go > /dev/null ;;
    reference) [ -n "$REFERENCE" ] ;;
    python3)   command -v python3 > /dev/null ;;
    scaly)     [ -n "$NAMED" ] && command -v scaly > /dev/null ;;
    *)         false ;;
  esac
}

failed=0; ran=0; skipped=
for name in "${DIRS[@]}"; do
  name="${name%/}"; name="${name##*/}"
  src="$HERE/$name"
  if [ ! -d "$src" ] || [ "$name" = lib ]; then
    echo "examples: no directory $name" >&2; exit 2
  fi
  lack=
  if [ -f "$src/needs" ]; then
    while IFS= read -r word || [ -n "$word" ]; do
      [ -n "$word" ] || continue
      if ! met "$word"; then
        if [ "$word" = scaly ] && [ -z "$NAMED" ]; then
          lack="$lack scaly: it builds, and is run only when named"
        else
          lack="$lack no $word"
        fi
      fi
    done < "$src/needs"
  fi
  if [ -n "$lack" ]; then
    echo "$name: SKIPPED ($(echo "$lack" | sed 's/^ //; s/ no /, no /g; s/ scaly:/, scaly:/g'))"
    skipped="$skipped $name"; continue
  fi
  run="$TREE/book/examples/$name"
  mkdir "$run"
  # the files of the example, without what is expected of it
  ( cd "$src" && find . -path ./expected -prune -o -type f -print ) | sed 's|^\./||' | sort > "$WORK/inputs"
  while IFS= read -r f; do
    mkdir -p "$run/$(dirname "$f")"; cp "$src/$f" "$run/$f"
  done < "$WORK/inputs"
  for cmd in "$src"/*.cmd; do
    [ -f "$cmd" ] || continue
    base="$(basename "$cmd" .cmd)"
    ( cd "$run" && sh "./$base.cmd" < /dev/null > "$base.out" 2> "$base.err" )
    status=$?
    [ -s "$run/$base.out" ] || rm -f "$run/$base.out"
    [ -s "$run/$base.err" ] || rm -f "$run/$base.err"
    [ $status = 0 ] || echo $status > "$run/$base.status"
    ran=$((ran + 1))
  done
  # what the commands left behind: every file that was not there before,
  # but those the directory says are not kept
  ( cd "$run" && find . -type f | sed 's|^\./||' | sort ) | comm -23 - "$WORK/inputs" > "$WORK/left"
  : > "$WORK/made"
  while IFS= read -r f; do
    keep=1
    if [ -f "$src/unkept" ]; then
      while IFS= read -r pattern || [ -n "$pattern" ]; do
        [ -n "$pattern" ] || continue
        # shellcheck disable=SC2254
        case "$f" in $pattern) keep= ;; esac
      done < "$src/unkept"
    fi
    [ -n "$keep" ] && echo "$f" >> "$WORK/made"
  done < "$WORK/left"
  if [ -n "$RECORD" ]; then
    rm -rf "$src/expected"
    while IFS= read -r f; do
      mkdir -p "$src/expected/$(dirname "$f")"; cp "$run/$f" "$src/expected/$f"
    done < "$WORK/made"
    echo "$name: recorded"
    continue
  fi
  ok=1
  while IFS= read -r f; do
    if [ ! -f "$src/expected/$f" ]; then
      echo "$name: $f was written and is not expected:"; sed 's/^/    /' "$run/$f" | head -20; ok=0
    elif ! diff -u -L "expected/$f" -L "$f" "$src/expected/$f" "$run/$f" > "$WORK/diff"; then
      echo "$name: $f differs:"; sed 's/^/    /' "$WORK/diff" | head -40; ok=0
    fi
  done < "$WORK/made"
  if [ -d "$src/expected" ]; then
    while IFS= read -r f; do
      if [ ! -f "$run/$f" ]; then echo "$name: $f was expected and not written"; ok=0; fi
    done < <( cd "$src/expected" && find . -type f | sed 's|^\./||' )
  fi
  if [ $ok = 1 ]; then echo "$name: ok"; else failed=$((failed + 1)); fi
done

[ -n "$RECORD" ] && exit 0
if [ $failed = 0 ]; then
  echo "examples: $ran commands, all as the books show them${skipped:+; skipped:$skipped}"
else
  echo "examples: FAIL ($failed directories)"; exit 1
fi
