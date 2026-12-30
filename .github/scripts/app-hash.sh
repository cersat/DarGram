#!/usr/bin/env bash
# Checks the APP_HASH secret, the api_hash of DarGram's App ID, given in the APP_HASH variable.
# Usage: app-hash.sh [tdesktop checkout]
# With a checkout, writes the hash into the only file that keeps it. ccache skips that file,
# so the hash does not get into the compiler cache. Android reads the variable in build.gradle.
# Without the secret (a fork, for example) the build goes on: the app asks for api_id and api_hash.
set -euo pipefail

hash=$(printf '%s' "${APP_HASH:-}" | tr -d '[:space:]' | tr 'A-F' 'a-f')
if [[ ! "$hash" =~ ^[0-9a-f]{32}$ ]]; then
	if [ -z "$hash" ]; then
		reason="No APP_HASH secret"
	else
		reason="The APP_HASH secret is not 32 characters 0-9, a-f"
	fi
	echo "::warning::$reason: this build has no shared App ID, it will ask for api_id and api_hash on first launch."
	exit 0
fi
echo "::add-mask::$hash"

if [ $# -gt 0 ]; then
	file=$1/Telegram/SourceFiles/dargram/dargram_shared_api.cpp
	export hash
	perl -pi -e 's/\@DARGRAM_APP_HASH\@/$ENV{hash}/' "$file"
	if grep -q '@DARGRAM_APP_HASH@' "$file" || ! grep -q 'ccache:disable' "$file"; then
		echo "::error::$file: could not write the api_hash safely."
		exit 1
	fi
fi
echo "The shared App ID is built in."
