#!/bin/sh
# The one way to push main. Runs the same gate as .githooks/pre-push first, so a
# push works even when the hook is not installed in this clone.
#
#   sh tools/push.sh                      # git push
#   sh tools/push.sh <remote> HEAD:main   # any arguments go to git push
set -u
cd "$(git rev-parse --show-toplevel)" || exit 1
sh .githooks/pre-push || exit 1
exec git push "$@"
