for f in ../../../packages/*/[0-9]*/*.scaly ../../../packages/*/[0-9]*/*/*.scaly; do head -n 1 "$f"; done | grep -c -x '; SPDX-License-Identifier: Apache-2.0'
