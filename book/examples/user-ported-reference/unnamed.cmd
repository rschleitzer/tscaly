for p in $(ls ../../../packages/tscaly/_submodules/typescript-go/internal); do grep -rqE "internal/$p\b|\b$p\.[A-Z]|\b$p/[a-z_]+\.go" ../../../packages/ts*/[0-9]*/ || echo $p; done | tr '\n' ' '
