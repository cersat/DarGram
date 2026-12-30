#!/usr/bin/env bash
# Puts the DarGram version into Telegram Desktop after patches/desktop.patch is applied.
# Usage: apply-version-desktop.sh <DarGram checkout> <tdesktop checkout>
# Needs DARGRAM_VERSION (from dargram-version.sh).
# The Telegram version number (AppVersion) stays as it is, because local data migrations depend on it.
set -euo pipefail

dargram=$(cd "$1" && pwd)
cd "$2"
: "${DARGRAM_VERSION:?DARGRAM_VERSION is not set}"
export DARGRAM_VERSION
export DARGRAM_VERSION_RC="${DARGRAM_VERSION//./,},0"

# About box, Settings and main menu: "DarGram version (Telegram x.y.z)". The update check compares it too.
git apply --whitespace=nowarn "$dargram/patches/version-desktop.patch"
version_file=Telegram/SourceFiles/dargram/dargram_update.cpp
perl -pi -e 's/\@DARGRAM_VERSION\@/$ENV{DARGRAM_VERSION}/g' "$version_file"

# Windows file properties.
rc=Telegram/Resources/winrc/Telegram.rc
perl -pi -e 's/^(\s*(?:FILEVERSION|PRODUCTVERSION)\s+)\d+,\d+,\d+,\d+/$1$ENV{DARGRAM_VERSION_RC}/; s/("(?:FileVersion|ProductVersion)",\s*")[\d.]+(")/$1$ENV{DARGRAM_VERSION}.0$2/' "$rc"

# macOS: the version shown in Finder and in the standard About window.
plist=Telegram/Telegram.plist
perl -0pi -e 's|(<key>CFBundleShortVersionString</key>\s*<string>)[^<]*(</string>)|$1$ENV{DARGRAM_VERSION}$2|' "$plist"

# Check that every place got the version.
fail=0
check() {
	local count
	count=$(grep -cE "$2" "$1" || true)
	if [[ "$count" != "$3" ]]; then
		echo "::error::$1: expected $3 line(s) matching '$2', found $count."
		fail=1
	fi
}
v=$(printf '%s' "$DARGRAM_VERSION" | sed 's/\./\\./g')
check "$version_file" '@DARGRAM_VERSION@' 0
check "$version_file" "u\"$v\"_q" 1
check Telegram/SourceFiles/boxes/about_box.cpp 'DarGram::Version\(\)' 1
check "$rc" "^[[:space:]]*(FILEVERSION|PRODUCTVERSION) ${DARGRAM_VERSION_RC}[[:space:]]*\$" 2
check "$rc" "\"(FileVersion|ProductVersion)\", \"$v\\.0\"" 2
check "$plist" "<string>$v</string>" 1
exit $fail
