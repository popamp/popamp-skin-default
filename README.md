# Popamp Default

# ⚠️ This skin was generated automatically

## It needs a designer's edits to make it simpler

The pictures were written by a program, not drawn by a designer, so the
files are more complicated than the skin needs. Fork it and redraw it.

Popamp's own skin, the one the player starts with and where every other
skin takes what it leaves out. It is a complete example of the
[vector skin format](https://github.com/popamp/popamp/blob/main/docs/skin-format.md).

## Its files

- `skin.toml`: the windows, their elements and the colour sets.
- `main.svg`, `equalizer.svg`, `playlist.svg`: the pieces of the main
  window, the equalizer and the playlist, each piece once, under a comment
  naming the element that shows it: the windows' panels and displays.
- `controls/`: the controls, one file each, with all their states:
  `transport.svg` (Previous, Play, Pause, Stop, Next, Open),
  `toggles.svg` (Shuffle, Repeat, EQ, PL), `volume.svg`, `balance.svg`,
  `position.svg`, `eq-slider.svg` and `eq-buttons.svg` (ON, AUTO,
  PRESETS). Every window and view that shows a control takes it from here,
  so it is drawn once; its size is the one the bar view needs (an even
  height, to sit in the bar's middle), and the other windows are laid out
  to fit it.
- `title/`: the shared title bar, its buttons and the windows' names.
- `bar/`, `ml/`, `plugin/`: the bar view's panel and its Main Menu and
  Close, the media library and the frame of plug-in windows.
- `text.svg`, `numbers.svg`: the lettering and the play time's digits.

Besides the classic windows it has a bar view of the main window (the main
menu's Toolbar mode), a media library window with its own title, and
seventeen colour sets in the main menu's Colours: five that tint the
metal (Slate, Graphite, Plum, Pine and Wine) and twelve made from Base16
schemes (Gruvbox, Solarized, Nord, Dracula, Monokai, One Dark,
Catppuccin, Tokyo Night, Everforest, Rosé Pine, Kanagawa and Gotham),
which colour the display, the lettering, the lamps and the playlist as
well. The level meters (the equalizer's sliders and the spectrum) stay
green to red in every set.

The SVG files and `skin.toml` are written by `tools/gen.py`
(`python3 -I -B tools/gen.py`). Every window is put together from the
same parts in `tools/parts.py`: one panel and edge, one title strip with
one set of title buttons, where only the window's name differs, one kind
of button, well and thumb. The main window, the equalizer and the
playlist are drawn in memory on sheets in the classic layout, and
`tools/atlas.py` copies into `main.svg`, `equalizer.svg` and
`playlist.svg` only the pieces that `skin.toml` names. `text.svg` and `numbers.svg`, the lettering, are drawn
by hand and the script reads its letters from `text.svg`.

![Popamp Default: main window, equalizer and playlist in the tinted colour sets, and the bar below](preview.png)

![Popamp Default in the twelve Base16 colour sets](preview-base16.png)

`tools/base16.py` holds the Base16 schemes and `base16_set` in
`tools/kit.py` turns one into a colour set; another scheme from
[tinted-theming/schemes](https://github.com/tinted-theming/schemes) is one
entry in its `SCHEMES`.

A vector skin for [Popamp](https://github.com/popamp/popamp), skin format
version 1. All artwork is the skin's own; the Base16 colours are credited below.

## Change it

This repository is an ordinary skin. Fork it, then clone your fork into
Popamp's skins folder:

```sh
git clone https://github.com/<you>/popamp-skin-default ~/.local/share/popamp/skins/my-default
```

Give it a name of its own in `skin.toml` (`name = "..."`), and pick it in
the main menu's skin list. Popamp reloads the skin when a file changes.
`Cargo.toml` and `src/` are not part of the skin and Popamp does not read
them. An archive for the [skin gallery](https://popamp.app) holds only
`skin.toml`, the SVG files, the README and the licenses.

## How Popamp builds it in

The skin is also a small Rust crate that gives the player the files'
bytes. Popamp depends on it:

```toml
popamp-skin-default = { git = "https://github.com/popamp/popamp-skin-default", branch = "main" }
```

Popamp's `Cargo.lock` pins the commit, so a change here reaches the player
after `cargo update -p popamp-skin-default` there. A new SVG file goes
into the list in [src/lib.rs](src/lib.rs); `cargo test` says when one is
missing.

## License

Licensed under either of [Apache License 2.0](LICENSE-APACHE) or
[MIT license](LICENSE-MIT) at your option.

The Base16 schemes' colours are from
[tinted-theming/schemes](https://github.com/tinted-theming/schemes), MIT
licence ([LICENSE-BASE16](LICENSE-BASE16)); each scheme's author is named
in `tools/base16.py`.
