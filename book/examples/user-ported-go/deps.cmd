(cd ../../../packages/tscaly/_submodules/typescript-go && go list -deps ./internal/execute) | grep typescript-go/internal/ | sed 's|.*/internal/||' | sort | tr '\n' ' '
