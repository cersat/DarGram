#!/usr/bin/env bash
# Shows the ccache statistics of this run and writes misses=<number> to the step outputs,
# so the workflow saves the cache only when something new was compiled.

if ! command -v ccache > /dev/null 2>&1; then
	echo "ccache is not installed, nothing to show."
	exit 0
fi

ccache --show-stats --verbose || true
stats=$(ccache --print-stats 2> /dev/null || true)
get() { printf '%s\n' "$stats" | awk -v k="$1" '$1 == k { n = $2 } END { print n + 0 }'; }
misses=$(get cache_miss)
hits=$(( $(get direct_cache_hit) + $(get preprocessed_cache_hit) ))
echo "Compiles: $hits from the cache, $misses compiled."
if [ $(( hits + misses )) -eq 0 ]; then
	echo "::warning::ccache saw no compiles: the build stopped before compiling, or it ran without the cache."
fi
echo "misses=$misses" >> "$GITHUB_OUTPUT"
