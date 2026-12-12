# Legacy of Wizards

> **This game is still under development.** Features, balance, and content
> are incomplete and will change frequently. Expect bugs and missing
> content.

Legacy of Wizards is a life-simulation game set at a magical British boarding
school, combining BitLife-style life events and decisions with Hearts of
Iron-style focus trees that let your choices rewrite the school's history.
The game is written in Python using the standard `tkinter` GUI toolkit, and
its interface text is in Hungarian.

This is an unofficial, non-commercial fan project. It is not affiliated
with, endorsed by, or connected to J.K. Rowling, Warner Bros., or any
rightsholder of the Harry Potter franchise.

## Running from source

Requirements:

- Python 3.9+
- `tkinter` (usually bundled with Python; on Debian/Ubuntu install
  `python3-tk`)
- [Pillow](https://pypi.org/project/Pillow/) (optional — only used to load
  custom house-crest images from `kepek/`; the game falls back to drawn
  crests if it is missing)

```bash
pip install -r requirements.txt   # optional, installs Pillow
python3 legacy_of_wizards.py
```

Save files are written to `mentesek/mentes.json` (autosave) and can also be
exported/imported manually from the in-game menu.

## Installing a package

Packaged builds are produced automatically by CI for every tagged release
and published on the [Releases](../../releases) page:

- **Linux:** `.deb` (Debian/Ubuntu) and `.rpm` (Fedora/openSUSE/RHEL)
  packages. They install a `legacyofwizards` launcher and a desktop entry.
- **Windows:** an NSIS-based installer (`LegacyOfWizardsSetup-<version>.exe`).

## Building packages locally

See [`packaging/`](packaging/) for the Linux package layout and the
Windows NSIS script. The same steps run in
[`.github/workflows/release.yml`](.github/workflows/release.yml).

## License

The source code is released under the [MIT License](LICENSE). Harry Potter
and all related names and marks are trademarks of their respective owners
and are used here only in reference to the project's inspiration.
