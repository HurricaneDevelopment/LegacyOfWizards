# Project instructions for Claude

- Whenever creating or updating a release (tag, GitHub Release, or the
  `release.yml` workflow's generated notes), always write nice, clear,
  meaningful release notes: summarize what actually changed for players
  (new features, balance changes, fixes), not just a list of commits.
  Keep the "still under development" note until the game is feature-complete.
- Release notes mechanics: before tagging a new version, update
  `CHANGELOG.md` (full versioned history, Keep a Changelog style) and
  overwrite `RELEASE_NOTES.md` with just the new version's notes. The
  `release.yml` workflow publishes the GitHub Release body straight from
  `RELEASE_NOTES.md`, so it must always reflect the version being tagged.
