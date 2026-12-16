#!/usr/bin/env bash
# Deletes the saved caches whose key starts with $1, except $KEEP, the one this run saved.
# Keeps one compiler cache per platform, so they do not push the library caches out of the 10 GB limit.

prefix=$1
for attempt in 1 2 3 4 5 6; do
	if gh api "repos/$GITHUB_REPOSITORY/actions/caches?key=$KEEP" --jq '.actions_caches[].key' | tr -d '\r' | grep -qx "$KEEP"; then
		gh api "repos/$GITHUB_REPOSITORY/actions/caches?key=$prefix&per_page=100" \
			--jq ".actions_caches[] | select(.key != \"$KEEP\") | .id" | tr -d '\r' |
			while read -r id; do
				gh api -X DELETE "repos/$GITHUB_REPOSITORY/actions/caches/$id" > /dev/null && echo "Deleted cache $id."
			done
		exit 0
	fi
	sleep 20
done
echo "The cache of this run is not listed yet, nothing deleted."
