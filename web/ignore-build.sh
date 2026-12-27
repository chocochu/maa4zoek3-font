#!/bin/sh
# Vercel skips a build on exit 0. Build if there's no previous deploy or Git can't compare it.
test -n "$VERCEL_GIT_PREVIOUS_SHA" || exit 1
git diff --quiet "$VERCEL_GIT_PREVIOUS_SHA" HEAD -- \
  web docs fonts examples/web.html licenses LICENSE-MIT LICENSE-APACHE \
  project.inlang package.json bun.lock bunfig.toml tsconfig.json \
  vercel.json .vercelignore || exit 1
