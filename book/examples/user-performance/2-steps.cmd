grep -v '^file' small.scenario | sed 's|^cwd .*/project$|cwd <the project on this machine>|' | tr '\037' ' '
