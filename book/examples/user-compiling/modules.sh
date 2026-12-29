#!/bin/sh
# modules.sh -- a script of The tscaly Book: one compilation for every value
# of --module; a line each: the value, what the step answered, and the line
# of the emitted main.js that brings area in.
for module in commonjs es6 es2015 es2020 es2022 esnext node16 node18 node20 \
              nodenext preserve amd umd system none; do
    rm -rf built
    python3 ../lib/scenario.py run --out built modules main.ts \
        --module $module > answer
    status=$(sed -n -e 's/^exit status: //p' -e 's/^UNPORTED: /UNPORTED /p' answer)
    error=$(sed -n 's/^.*error \(TS[0-9]*\).*$/ \1/p' answer | head -1)
    line=$(grep -h '/area' built/main.js 2> /dev/null | head -1)
    echo "$module: $status$error: $line"
done
