#!/bin/sh
# targets.sh -- a script of The tscaly Book: one compilation for every value
# of --target; a line each: the value, what the step answered, the code of
# the first diagnostic if there is one, and how many lines the emitted
# modern.js has.
for target in es3 es5 es6 es2015 es2016 es2017 es2018 es2019 es2020 es2021 \
              es2022 es2023 es2024 es2025 esnext; do
    rm -rf built
    python3 ../lib/scenario.py run --out built targets modern.ts \
        --target $target > answer
    status=$(sed -n 's/^exit status: //p' answer)
    error=$(sed -n 's/^.*error \(TS[0-9]*\).*$/\1/p' answer | head -1)
    lines=$(cat built/modern.js 2> /dev/null | grep -c '')
    echo "$target: $status $error, $lines lines"
done
