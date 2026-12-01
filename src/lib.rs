//! Popamp's default skin, for the player to compile in.
//!
//! The skin is the `skin.toml` and the SVG files at the top of this
//! repository; this crate only hands their bytes to the player.

macro_rules! files {
    ($($f:literal),*) => { &[$(($f, include_bytes!(concat!("../", $f)) as &[u8])),*] };
}

/// Every file of the skin: its name inside the skin and its bytes.
pub const FILES: &[(&str, &[u8])] = files!(
    "skin.toml",
    "main.svg",
    "equalizer.svg",
    "playlist.svg",
    "text.svg",
    "numbers.svg",
    "bar/left.svg",
    "bar/mid.svg",
    "bar/right.svg",
    "bar/menu.svg",
    "bar/close.svg",
    "controls/transport.svg",
    "controls/toggles.svg",
    "controls/volume.svg",
    "controls/balance.svg",
    "controls/position.svg",
    "controls/eq-slider.svg",
    "controls/eq-buttons.svg",
    "ml/strip-left.svg",
    "ml/strip-mid.svg",
    "ml/strip-right.svg",
    "ml/bottom-left.svg",
    "ml/bottom-mid.svg",
    "ml/bottom-right.svg",
    "title/left.svg",
    "title/fill.svg",
    "title/right.svg",
    "title/plain.svg",
    "title/close.svg",
    "title/max.svg",
    "title/plain-left.svg",
    "title/min.svg",
    "title/shade.svg",
    "title/unshade.svg",
    "title/menu.svg",
    "title/name-main.svg",
    "title/name-eq.svg",
    "title/name-playlist.svg",
    "title/name-library.svg",
    "title/letters.svg",
    "title/letters-dull.svg",
    "plugin/under-left.svg",
    "plugin/under-mid.svg",
    "plugin/under-right.svg",
    "plugin/left.svg",
    "plugin/right.svg",
    "plugin/bottom-left.svg",
    "plugin/bottom-mid.svg",
    "plugin/bottom-right.svg"
);

#[cfg(test)]
mod tests {
    use super::FILES;

    /// A picture added to the skin but not to `FILES` would be missing
    /// from the player.
    #[test]
    fn every_picture_in_the_folder_is_listed() {
        let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR"));
        let mut on_disk: Vec<String> = ["", "bar", "controls", "ml", "plugin", "title"]
            .iter()
            .flat_map(|dir| std::fs::read_dir(root.join(dir)).unwrap().map(move |e| (dir, e.unwrap().file_name())))
            .map(|(dir, name)| std::path::Path::new(dir).join(name).to_string_lossy().into_owned())
            .filter(|n| n.ends_with(".svg") || n == "skin.toml")
            .collect();
        let mut listed: Vec<String> = FILES.iter().map(|(n, _)| n.to_string()).collect();
        on_disk.sort();
        listed.sort();
        assert_eq!(on_disk, listed);
    }

    /// `skin.toml` names its pictures as `"<name>.svg"`.
    #[test]
    fn every_picture_skin_toml_names_is_listed() {
        let toml = std::str::from_utf8(FILES[0].1).unwrap();
        let named: Vec<&str> = toml.split('"').filter(|s| s.ends_with(".svg")).collect();
        assert!(!named.is_empty());
        for name in named {
            assert!(FILES.iter().any(|(n, _)| *n == name), "{name} is not in FILES");
        }
    }
}
