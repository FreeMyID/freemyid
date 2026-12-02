"""Textual themes. Neutrals from the terminal design system; the accent is Free My ID's."""

from __future__ import annotations

from textual.theme import Theme

from .render import DARK_PALETTE, LIGHT_PALETTE, Palette


def _theme(name: str, palette: Palette, *, dark: bool) -> Theme:
    return Theme(
        name=name,
        primary=palette.accent,
        secondary=palette.muted,
        warning=palette.warn,
        error=palette.crit,
        success=palette.ok,
        accent=palette.accent,
        foreground=palette.foreground,
        background=palette.background,
        surface=palette.surface,
        panel=palette.panel,
        dark=dark,
        variables={
            "footer-key-foreground": palette.accent,
            "block-cursor-background": palette.panel,
            "block-cursor-foreground": palette.foreground,
            "block-cursor-text-style": "none",
        },
    )


DARK = _theme("freemyid-dark", DARK_PALETTE, dark=True)
LIGHT = _theme("freemyid-light", LIGHT_PALETTE, dark=False)
