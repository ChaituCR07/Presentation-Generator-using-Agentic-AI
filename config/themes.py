"""
Design system color palettes, fonts, and layout presets for PowerPoint rendering.
Provides 5 themes: Modern Dark, Corporate Navy, Emerald Tech, Warm Minimalist, and Cyber Neon.
"""

from typing import Dict, Any, List
from pydantic import BaseModel, Field

class RGBColorConfig(BaseModel):
    r: int
    g: int
    b: int

    def to_tuple(self):
        return (self.r, self.g, self.b)

class ThemeStyle(BaseModel):
    name: str
    display_name: str
    description: str
    bg_color: RGBColorConfig
    card_bg_color: RGBColorConfig
    card_border_color: RGBColorConfig
    primary_text: RGBColorConfig
    secondary_text: RGBColorConfig
    accent_color: RGBColorConfig
    accent_secondary: RGBColorConfig
    font_title: str
    font_body: str
    is_dark: bool

THEMES: Dict[str, ThemeStyle] = {
    "modern_dark": ThemeStyle(
        name="modern_dark",
        display_name="Modern Dark Tech",
        description="Sleek obsidian background with cyan & electric blue accents for modern tech pitch decks.",
        bg_color=RGBColorConfig(r=15, g=23, b=42),       # #0f172a (Deep Slate)
        card_bg_color=RGBColorConfig(r=30, g=41, b=59),  # #1e293b
        card_border_color=RGBColorConfig(r=51, g=65, b=85), # #334155
        primary_text=RGBColorConfig(r=248, g=250, b=252), # White / Off-white
        secondary_text=RGBColorConfig(r=148, g=163, b=184), # Muted slate
        accent_color=RGBColorConfig(r=56, g=189, b=248),  # Vibrant Cyan
        accent_secondary=RGBColorConfig(r=129, g=140, b=248), # Indigo
        font_title="Arial",
        font_body="Calibri",
        is_dark=True
    ),
    "corporate_navy": ThemeStyle(
        name="corporate_navy",
        display_name="Corporate Navy",
        description="Professional deep royal navy with coral accent for executive presentations.",
        bg_color=RGBColorConfig(r=10, g=25, b=47),      # #0a192f
        card_bg_color=RGBColorConfig(r=23, g=42, b=69), # #172a45
        card_border_color=RGBColorConfig(r=38, g=62, b=96),
        primary_text=RGBColorConfig(r=255, g=255, b=255),
        secondary_text=RGBColorConfig(r=168, g=178, b=209),
        accent_color=RGBColorConfig(r=249, g=115, b=22), # Coral Orange
        accent_secondary=RGBColorConfig(r=59, g=130, b=246), # Electric Blue
        font_title="Georgia",
        font_body="Calibri",
        is_dark=True
    ),
    "emerald_tech": ThemeStyle(
        name="emerald_tech",
        display_name="Emerald Innovation",
        description="Rich forest dark green background with crisp mint accents for modern sustainability & health decks.",
        bg_color=RGBColorConfig(r=6, g=34, b=27),       # #06221b
        card_bg_color=RGBColorConfig(r=18, g=53, b=43), # #12352b
        card_border_color=RGBColorConfig(r=34, g=80, b=66),
        primary_text=RGBColorConfig(r=240, g=253, b=244),
        secondary_text=RGBColorConfig(r=134, g=239, b=172),
        accent_color=RGBColorConfig(r=52, g=211, b=153), # Mint Green
        accent_secondary=RGBColorConfig(r=251, g=191, b=36), # Gold
        font_title="Trebuchet MS",
        font_body="Calibri",
        is_dark=True
    ),
    "warm_minimalist": ThemeStyle(
        name="warm_minimalist",
        display_name="Warm Minimalist",
        description="Clean off-white cream canvas with terracotta & sage green accents for elegant clarity.",
        bg_color=RGBColorConfig(r=250, g=248, b=245),   # Soft Cream
        card_bg_color=RGBColorConfig(r=255, g=255, b=255), # Pure White Card
        card_border_color=RGBColorConfig(r=229, g=225, b=216),
        primary_text=RGBColorConfig(r=28, g=25, b=23),  # Soft Black
        secondary_text=RGBColorConfig(r=120, g=113, b=108), # Warm Grey
        accent_color=RGBColorConfig(r=194, g=65, b=12), # Terracotta
        accent_secondary=RGBColorConfig(r=21, g=128, b=61), # Forest Sage
        font_title="Georgia",
        font_body="Calibri",
        is_dark=False
    ),
    "cyber_neon": ThemeStyle(
        name="cyber_neon",
        display_name="Cyber Neon",
        description="Futuristic deep violet background with neon pink & cyan accents.",
        bg_color=RGBColorConfig(r=19, g=14, b=38),      # Deep Violet
        card_bg_color=RGBColorConfig(r=35, g=27, b=66),
        card_border_color=RGBColorConfig(r=68, g=51, b=122),
        primary_text=RGBColorConfig(r=255, g=255, b=255),
        secondary_text=RGBColorConfig(r=196, g=181, b=253),
        accent_color=RGBColorConfig(r=236, g=72, b=153), # Neon Pink
        accent_secondary=RGBColorConfig(r=6, g=182, b=212), # Neon Blue
        font_title="Trebuchet MS",
        font_body="Calibri",
        is_dark=True
    )
}

def get_theme(theme_name: str) -> ThemeStyle:
    return THEMES.get(theme_name, THEMES["modern_dark"])
