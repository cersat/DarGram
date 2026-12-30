#!/usr/bin/env bash
# Puts files into the GitHub release v<DarGram version>, shared by Android and Desktop.
# Usage: publish-release.sh <DarGram checkout> <regexp of the files this build depends on> <file>...
# Needs DARGRAM_VERSION (from dargram-version.sh) and GH_TOKEN with contents: write.
# Several jobs run this at the same time, whoever is first creates the release.
set -euo pipefail

workflows="$1/.github/workflows"
depends=$2
shift 2
files=()
for file in "$@"; do
	if [[ -f "$file" ]]; then
		files+=("$file")
	fi
done
if [[ ${#files[@]} -eq 0 ]]; then
	echo "::error::Nothing was built, nothing to publish."
	exit 1
fi
tag="v$DARGRAM_VERSION"

# GITHUB_TOKEN may not create a tag on a commit that changes a workflow file
# unless a branch points at it (HTTP 403). So when the branch has moved on, tag its
# head instead: a newer push that changes this build would have cancelled
# this run, so the head builds the same app.
target="$GITHUB_SHA"
head=$(gh api "repos/$GITHUB_REPOSITORY/commits/$GITHUB_REF_NAME" --jq .sha | tr -d '\r')
if [[ "$head" != "$GITHUB_SHA" ]]; then
	changed=$(gh api "repos/$GITHUB_REPOSITORY/compare/$GITHUB_SHA...$head" --jq '.files[].filename' | tr -d '\r')
	if grep -qE "$depends" <<< "$changed"; then
		echo "::error::$GITHUB_REF_NAME has newer changes of this build, its own run publishes the release."
		exit 1
	fi
	echo "$GITHUB_REF_NAME moved on to $head without changes of this build, tagging it."
	target="$head"
fi

exists() {
	gh release view "$tag" --repo "$GITHUB_REPOSITORY" > /dev/null 2>&1
}
upstream() {
	sed -n "s/^  UPSTREAM_VERSION: '\(.*\)'.*/\1/p" "$workflows/$1.yml" | tr -d '\r'
}
notes() {
	local file="DarGram-$DARGRAM_VERSION"
	cat <<-END
		DarGram $DARGRAM_VERSION для Android (на основе Telegram $(upstream android)), Linux, Windows и macOS (на основе Telegram Desktop $(upstream desktop)).

		Какой файл скачать:

		- **Android, телефон или планшет:** \`$file-Android.apk\`
		- **Windows:** \`$file-Windows-x64.zip\`, для 32-битной системы \`x86\`, для процессора ARM \`arm64\`
		- **macOS, Intel и Apple Silicon:** \`$file-macOS.zip\`
		- **Linux:** \`$file-Linux-x64.tar.xz\`

		Остальные файлы Android обычно не нужны: \`GooglePlay\` это сборка для Google Play (\`.aab\` на телефон не ставится), \`Huawei\` для Huawei AppGallery, \`Beta\` ставится отдельным приложением «DarGram Beta».

		Файлы появляются здесь по мере сборки. Коммит $GITHUB_SHA.
	END
}
if ! exists; then
	# Created without files: with files gh makes a draft first, and two jobs could make two drafts.
	notes | gh release create "$tag" \
		--repo "$GITHUB_REPOSITORY" \
		--target "$target" \
		--title "DarGram $DARGRAM_VERSION" \
		--notes-file - ||
		{ sleep 5; exists; }
fi

# The same version again (a re-run, or a change to the build only) replaces the files.
# The tag stays on the commit it was made for. A change to the app raises VERSION.
for attempt in 1 2 3; do
	if gh release upload "$tag" "${files[@]}" --repo "$GITHUB_REPOSITORY" --clobber; then
		printf 'Published to %s: %s\n' "$tag" "${files[*]}"
		exit 0
	fi
	echo "Upload failed (attempt $attempt)."
	sleep 15
done
exit 1
