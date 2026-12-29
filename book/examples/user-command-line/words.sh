#!/bin/sh
# words.sh -- a script of The tscaly Book: it writes a scenarios file by
# hand that holds the words of the format but file and cycle. (The lengths
# are counted in characters here; the texts are ASCII, so that is their
# length in bytes.)
tab=$(printf '\t')
us=$(printf '\037')
lib=../lib/small-lib.d.ts
one='import { two } from "./Two";
export const one: number = two - 1;
'
cat <<END
==== TSCALY-SCENARIO words
cwd c:/work
case 0
root c:/
env NO_COLOR${tab}1
deflib $(wc -c < $lib | tr -d ' ')
$(cat $lib)

step 0
write ${#one} c:/work/one.ts
$one
file-as c:/work/two.ts${tab}two.ts
link c:/work/again.ts${tab}c:/work/one.ts
run one.ts${us}--listFiles${us}--noEmit
step 1
touch c:/work/one.ts
delete c:/work/two.ts
run one.ts${us}--listFiles${us}--noEmit
step 2
unsupported rewrite c:/work/one.ts
==== TSCALY-END
END
