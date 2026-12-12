# Changelog

All notable changes to Legacy of Wizards are documented here.
The game is still under development.

## [0.1.7] - 2026-12-12

No gameplay changes. v0.1.6 fixed the `File` path but missed that
`OutFile` has the exact same relative-path behavior: the installer exe
was being written to `packaging\windows\LegacyOfWizardsSetup-*.exe`
instead of the repo root, so the upload-artifact step found nothing and
v0.1.6's GitHub Release has no Windows installer attached.

### Fixed
- `packaging/windows/installer.nsi`: `OutFile` now also resolves via
  `..\..\` back to the repo root, matching where the release workflow's
  upload/publish steps look for it.

## [0.1.6] - 2026-12-12

No gameplay changes. Found the real root cause via the CI job logs (debug
listings confirmed the PyInstaller output was present and untouched right
up until NSIS ran — so it was never Windows Defender): NSIS resolves
relative `File` paths against the `.nsi` script's own directory
(`packaging\windows\`), not the compiler's working directory, so
`dist\LegacyOfWizards\*.*` was being looked up at
`packaging\windows\dist\...`, which never existed.

### Fixed
- `packaging/windows/installer.nsi`: reference the PyInstaller output as
  `..\..\dist\LegacyOfWizards\*.*`, relative to the script's own location.
- Removed the temporary debug-listing steps added while chasing the
  wrong hypothesis. Left the harmless Windows Defender exclusion step in
  place as cheap insurance, even though it wasn't the actual cause.

## [0.1.5] - 2026-12-12

No gameplay changes. `--onedir` reduced but didn't eliminate the Windows
Defender false-positive deletion from v0.1.4.

### Fixed
- Release pipeline: add a CI-runner-only Windows Defender exclusion for
  the build workspace before running PyInstaller, so the freshly built
  app is no longer quarantined before NSIS can package it.

## [0.1.4] - 2026-12-12

No gameplay changes. Found the real cause of the Windows build failures
via the job log: the PyInstaller `--onefile` bootloader was being built
successfully, then deleted moments later (Windows Defender's heuristics
flag and quarantine single-file PyInstaller executables on GitHub-hosted
runners), so NSIS could never find it.

### Fixed
- Release pipeline: build the Windows app with PyInstaller `--onedir`
  instead of `--onefile` (not flagged by Defender), and have NSIS package
  the resulting folder directly via `makensis.exe` (dropped the
  third-party action, which failed silently for the same underlying
  reason).

## [0.1.3] - 2026-12-12

No gameplay changes. v0.1.2 switched the Windows job to the
`joncloud/makensis-action` action but dropped the NSIS install step; that
action looks for an existing `makensis.exe`, it does not install NSIS
itself, so the build still failed.

### Fixed
- Release pipeline: keep installing NSIS via Chocolatey, then run it
  through `joncloud/makensis-action@v5.0`.

## [0.1.2] - 2026-12-12

No gameplay changes. v0.1.1's fix for the Windows job still couldn't
reliably find `makensis.exe` after a `choco install nsis`.

### Fixed
- Release pipeline: build the Windows installer with the
  `joncloud/makensis-action` GitHub Action, which installs and invokes
  NSIS itself, instead of hand-rolling the NSIS install/lookup.

## [0.1.1] - 2026-12-12

No gameplay changes. The v0.1.0 release build failed partway through
because the CI job couldn't find `makensis.exe` after installing NSIS, so
no Windows installer was published for that tag.

### Fixed
- Release pipeline: the Windows job now locates `makensis.exe` reliably
  (via `Get-Command`/`Get-ChildItem`) instead of assuming a hardcoded
  install path, and fails loudly on a real build error.

## [0.1.0] - 2026-12-12

First public build of the prototype.

### Added
- Character creation on a parchment sheet: name, gender, and blood status
  (Pure-blood / Half-blood / Muggle-born), each with its own starting
  bonuses and money.
- Sorting Hat scene and house selection (Gryffindor, Slytherin, Ravenclaw,
  Hufflepuff), each with a unique perk and its own 11-focus focus tree,
  plus a shared focus tree available to every house.
- Turn-based life simulation (1 turn = 2 weeks, 26 turns/year, 7 years),
  with stats (Health, Happiness, Intelligence, Magical Power, Fame),
  magic points, and money (purse + Gringotts vault).
- Life events with branching choices, including chance-based outcomes and
  rival duels.
- Turn-based dueling (attack / shield / trick, rock-paper-scissors style).
- Quidditch basics (reserve/tryouts, practice matches).
- Achievements, save/load, and autosave to `mentesek/mentes.json`.

### Known limitations
- Interface text is Hungarian only.
- Many planned systems (full elective lessons and grades, the mystery
  subplot, a recurring rival storyline, richer Quidditch matches) are not
  implemented yet.
- No custom house-crest artwork is bundled yet; the game draws simple
  crests when `kepek/*.png` files are absent.
