#!/usr/bin/env bash
# Reads the DarGram version from the VERSION file and checks it.
# Usage: dargram-version.sh <path to the DarGram checkout>
# Writes DARGRAM_VERSION (X.Y.Z) and DARGRAM_VERSION_CODE (Android versionCode base) to GITHUB_ENV.
set -euo pipefail

root="${1:-.}"
version=$(tr -d ' \t\r\n' < "$root/VERSION")
if ! [[ "$version" =~ ^(0|[1-9][0-9]*)\.(0|[1-9][0-9]{0,2})\.(0|[1-9][0-9]{0,2})$ ]]; then
	echo "::error file=VERSION::VERSION must be X.Y.Z (minor and patch below 1000), got '$version'."
	exit 1
fi
major=${BASH_REMATCH[1]}
minor=${BASH_REMATCH[2]}
patch=${BASH_REMATCH[3]}
# Android: versionCode = this * 10 + flavor digit, and Google Play allows at most 2100000000.
if (( major > 209 )); then
	echo "::error file=VERSION::The major version must be 209 or lower, got $major."
	exit 1
fi
code=$(( major * 1000000 + minor * 1000 + patch ))

echo "DarGram $version (versionCode base $code)"
if [[ -n "${GITHUB_ENV:-}" ]]; then
	echo "DARGRAM_VERSION=$version" >> "$GITHUB_ENV"
	echo "DARGRAM_VERSION_CODE=$code" >> "$GITHUB_ENV"
fi
