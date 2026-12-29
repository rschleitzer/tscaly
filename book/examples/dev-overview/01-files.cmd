for p in tsbase tscaly tsdriver; do echo "$p $(ls ../../../packages/$p/[0-9]*/$p/*.scaly | grep -c .)"; done
