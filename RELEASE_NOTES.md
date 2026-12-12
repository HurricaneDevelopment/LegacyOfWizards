## Legacy of Wizards 0.1.6 — release pipeline fix

**The game is still under development.** No gameplay changes in this
build. The real cause of every previous Windows build failure (v0.1.0
through v0.1.5) was a wrong relative path in the NSIS script: NSIS
resolves `File` paths against the `.nsi` script's own folder, not the
compiler's working directory, so it was looking for the PyInstaller
output in the wrong place. Windows Defender was never the problem.

### What's in this build
- Character creation (name, gender, blood status) and a Sorting Hat scene
  that places you into one of the four houses.
- Turn-based life simulation at a magical boarding school: 1 turn = 2
  weeks, a full year is 26 turns, and the story runs across 7 years.
- Core stats (Health, Happiness, Intelligence, Magical Power, Fame), a
  magic-point economy, and money (purse + Gringotts vault).
- Branching life events, including chance-based outcomes and duels with
  rivals.
- Each house's own 11-step focus tree plus a shared focus tree that lets
  your choices shape the school's history.
- Turn-based dueling (attack / shield / trick) and early Quidditch
  (reserve, tryouts, practice matches).
- Achievements, autosave, and manual save/load.

### Known limitations
- The interface is Hungarian-only for now.
- Several planned systems — full lessons and grading, the yearly
  mystery subplot, a recurring rival storyline, live Quidditch matches —
  are not implemented yet.
- No custom house-crest artwork is bundled; the game draws simple crests
  when no image is provided.

See [CHANGELOG.md](CHANGELOG.md) for the complete, versioned history.
