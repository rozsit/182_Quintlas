"""Color sets of the dark and light themes."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ThemeColors:
    background: str
    surface: str
    surface_alt: str
    border: str
    text: str
    text_muted: str
    accent: str
    accent_hover: str
    accent_text: str
    selection: str
    success: str
    warning: str
    error: str
    map_sea: str
    map_land: str
    map_border: str
    map_target: str
    map_target_border: str


DARK = ThemeColors(
    background="#15161C",
    surface="#1E2028",
    surface_alt="#252833",
    border="#2E3240",
    text="#E7E8EC",
    text_muted="#9AA0AE",
    accent="#7C5CFF",
    accent_hover="#9179FF",
    accent_text="#FFFFFF",
    selection="#3A2F7A",
    success="#2FBF71",
    warning="#E5A93B",
    error="#E5484D",
    map_sea="#131A2A",
    map_land="#3A4052",
    map_border="#7A8299",
    map_target="#8A6DFF",
    map_target_border="#D9D0FF",
)

LIGHT = ThemeColors(
    background="#F5F6FA",
    surface="#FFFFFF",
    surface_alt="#F0F2F7",
    border="#DCE0EA",
    text="#1C1E26",
    text_muted="#626A7A",
    accent="#6A4CF5",
    accent_hover="#5A3DE0",
    accent_text="#FFFFFF",
    selection="#E3DDFF",
    success="#1E9E5A",
    warning="#B7791F",
    error="#D93036",
    map_sea="#CFE0F0",
    map_land="#FBFAF5",
    map_border="#8C93A3",
    map_target="#6A4CF5",
    map_target_border="#35209E",
)

THEMES: dict[str, ThemeColors] = {"dark": DARK, "light": LIGHT}
