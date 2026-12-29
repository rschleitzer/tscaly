python3 ../lib/scenario.py run --bundled stock --noEmit false --target es2015 | sed -n '/^export function/,/^}/p'
