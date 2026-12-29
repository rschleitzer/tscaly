grep -oE '^ +(function|procedure) [a-z]+_' ../../../packages/tscaly/0.2.0/tscaly/emitter.scaly | sed 's/.* //' | sort | uniq -c | sort -rn | sed -n 1,4p | sed 's/^ *//'
