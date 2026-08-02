"""
PowerPoint visual rendering engine built on top of python-pptx.
Renders high-quality 16:9 widescreen slides with dynamic layouts, cards, callouts, and themes.
"""

from pathlib import Path
from typing import Dict, Any, List, Optional
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor

from config.themes import ThemeStyle, get_theme
from schemas.pydantic_models import SlideContent, PresentationContent, SlideLayoutType, BulletPoint

class PPTXRenderer:
    def __init__(self):
        # 16:9 Widescreen dimensions: 13.33 x 7.5 inches
        self.slide_width = Inches(13.333)
        self.slide_height = Inches(7.5)

    def _rgb(self, color_cfg) -> RGBColor:
        return RGBColor(color_cfg.r, color_cfg.g, color_cfg.b)

    def build_presentation(self, content: PresentationContent, theme_name: str, output_path: str) -> str:
        theme = get_theme(theme_name)
        prs = Presentation()
        prs.slide_width = self.slide_width
        prs.slide_height = self.slide_height

        blank_slide_layout = prs.slide_layouts[6] # blank layout

        # 1. Render Title Slide
        title_slide = prs.slides.add_slide(blank_slide_layout)
        self._render_title_slide(title_slide, content.presentation_title, content.subtitle, theme)

        # 2. Render each slide according to layout type
        for slide_data in content.slides:
            slide = prs.slides.add_slide(blank_slide_layout)
            self._apply_background(slide, theme)

            if slide_data.layout_type == SlideLayoutType.TITLE:
                self._render_title_slide(slide, slide_data.title, slide_data.subtitle or "", theme)
            elif slide_data.layout_type == SlideLayoutType.SPLIT_2COL:
                self._render_split_2col_slide(slide, slide_data, theme)
            elif slide_data.layout_type == SlideLayoutType.GRID_3CARD:
                self._render_grid_3card_slide(slide, slide_data, theme)
            elif slide_data.layout_type == SlideLayoutType.STAT_CALLOUT:
                self._render_stat_callout_slide(slide, slide_data, theme)
            elif slide_data.layout_type == SlideLayoutType.TIMELINE:
                self._render_timeline_slide(slide, slide_data, theme)
            elif slide_data.layout_type == SlideLayoutType.CONCLUSION:
                self._render_conclusion_slide(slide, slide_data, theme)
            else: # Default Agenda / Standard Bullet Card Slide
                self._render_standard_bullet_slide(slide, slide_data, theme)

            # Add speaker notes if available
            if slide_data.speaker_notes:
                notes_slide = slide.notes_slide
                notes_slide.notes_text_frame.text = slide_data.speaker_notes

        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        prs.save(output_path)
        return output_path

    def _apply_background(self, slide, theme: ThemeStyle):
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = self._rgb(theme.bg_color)

    def _add_header(self, slide, title: str, subtitle: Optional[str], theme: ThemeStyle):
        # Category/Accent Badge Bar
        badge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.5), Inches(0.4), Inches(0.08))
        badge.fill.solid()
        badge.fill.fore_color.rgb = self._rgb(theme.accent_color)
        badge.line.color.rgb = self._rgb(theme.accent_color)

        # Title Box
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.65), Inches(11.7), Inches(0.9))
        tf = title_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = theme.font_title
        p.font.size = Pt(28)
        p.font.bold = True
        p.font.color.rgb = self._rgb(theme.primary_text)

        if subtitle:
            p2 = tf.add_paragraph()
            p2.text = subtitle
            p2.font.name = theme.font_body
            p2.font.size = Pt(14)
            p2.font.color.rgb = self._rgb(theme.secondary_text)
            p2.space_before = Pt(4)

    def _render_title_slide(self, slide, title: str, subtitle: str, theme: ThemeStyle):
        self._apply_background(slide, theme)

        # Subtle Decorative Accent Box
        dec_box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.4), Inches(7.5))
        dec_box.fill.solid()
        dec_box.fill.fore_color.rgb = self._rgb(theme.accent_color)
        dec_box.line.color.rgb = self._rgb(theme.accent_color)

        # Title Card
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.2), Inches(1.8), Inches(10.9), Inches(4.0))
        card.fill.solid()
        card.fill.fore_color.rgb = self._rgb(theme.card_bg_color)
        card.line.color.rgb = self._rgb(theme.card_border_color)
        card.line.width = Pt(1.5)

        tf = card.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.6)
        tf.margin_top = Inches(0.8)

        p = tf.paragraphs[0]
        p.text = title
        p.font.name = theme.font_title
        p.font.size = Pt(38)
        p.font.bold = True
        p.font.color.rgb = self._rgb(theme.primary_text)

        if subtitle:
            p2 = tf.add_paragraph()
            p2.text = subtitle
            p2.font.name = theme.font_body
            p2.font.size = Pt(18)
            p2.font.color.rgb = self._rgb(theme.secondary_text)
            p2.space_before = Pt(16)

        # Footer Badge
        footer_box = slide.shapes.add_textbox(Inches(1.2), Inches(6.5), Inches(10.9), Inches(0.5))
        fp = footer_box.text_frame.paragraphs[0]
        fp.text = "Generated by AI Presentation Agent"
        fp.font.name = theme.font_body
        fp.font.size = Pt(12)
        fp.font.color.rgb = self._rgb(theme.accent_color)

    def _render_standard_bullet_slide(self, slide, slide_data: SlideContent, theme: ThemeStyle):
        self._add_header(slide, slide_data.title, slide_data.subtitle, theme)

        bullets = slide_data.bullets or []
        num_bullets = max(1, len(bullets))
        
        card_top = Inches(1.8)
        card_height = Inches(5.0 / min(num_bullets, 4)) - Inches(0.15)
        
        for idx, bullet in enumerate(bullets[:4]):
            top_pos = Inches(1.8) + idx * (card_height + Inches(0.15))
            card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), top_pos, Inches(11.7), card_height)
            card.fill.solid()
            card.fill.fore_color.rgb = self._rgb(theme.card_bg_color)
            card.line.color.rgb = self._rgb(theme.card_border_color)

            tf = card.text_frame
            tf.word_wrap = True
            tf.margin_left = Inches(0.3)
            tf.margin_top = Inches(0.15)
            
            p = tf.paragraphs[0]
            p.text = bullet.header
            p.font.name = theme.font_title
            p.font.size = Pt(16)
            p.font.bold = True
            p.font.color.rgb = self._rgb(theme.accent_color)

            if bullet.description:
                p2 = tf.add_paragraph()
                p2.text = bullet.description
                p2.font.name = theme.font_body
                p2.font.size = Pt(13)
                p2.font.color.rgb = self._rgb(theme.primary_text)
                p2.space_before = Pt(4)

    def _render_split_2col_slide(self, slide, slide_data: SlideContent, theme: ThemeStyle):
        self._add_header(slide, slide_data.title, slide_data.subtitle, theme)

        col_width = Inches(5.7)
        top_pos = Inches(1.8)
        height = Inches(5.0)

        # Left Column Card
        left_card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), top_pos, col_width, height)
        left_card.fill.solid()
        left_card.fill.fore_color.rgb = self._rgb(theme.card_bg_color)
        left_card.line.color.rgb = self._rgb(theme.accent_color)
        left_card.line.width = Pt(1.5)

        ltf = left_card.text_frame
        ltf.word_wrap = True
        ltf.margin_left = ltf.margin_top = Inches(0.3)
        
        lp = ltf.paragraphs[0]
        lp.text = slide_data.left_column_title or "Key Perspective A"
        lp.font.name = theme.font_title
        lp.font.size = Pt(18)
        lp.font.bold = True
        lp.font.color.rgb = self._rgb(theme.accent_color)

        for b in slide_data.left_bullets or slide_data.bullets[:2]:
            bp = ltf.add_paragraph()
            bp.text = f"• {b.header}: {b.description}"
            bp.font.name = theme.font_body
            bp.font.size = Pt(13)
            bp.font.color.rgb = self._rgb(theme.primary_text)
            bp.space_before = Pt(10)

        # Right Column Card
        right_card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), top_pos, col_width, height)
        right_card.fill.solid()
        right_card.fill.fore_color.rgb = self._rgb(theme.card_bg_color)
        right_card.line.color.rgb = self._rgb(theme.card_border_color)
        right_card.line.width = Pt(1.5)

        rtf = right_card.text_frame
        rtf.word_wrap = True
        rtf.margin_left = rtf.margin_top = Inches(0.3)

        rp = rtf.paragraphs[0]
        rp.text = slide_data.right_column_title or "Key Perspective B"
        rp.font.name = theme.font_title
        rp.font.size = Pt(18)
        rp.font.bold = True
        rp.font.color.rgb = self._rgb(theme.accent_secondary)

        for b in slide_data.right_bullets or slide_data.bullets[2:]:
            bp = rtf.add_paragraph()
            bp.text = f"• {b.header}: {b.description}"
            bp.font.name = theme.font_body
            bp.font.size = Pt(13)
            bp.font.color.rgb = self._rgb(theme.primary_text)
            bp.space_before = Pt(10)

    def _render_grid_3card_slide(self, slide, slide_data: SlideContent, theme: ThemeStyle):
        self._add_header(slide, slide_data.title, slide_data.subtitle, theme)

        bullets = slide_data.bullets or []
        num_cards = min(3, max(1, len(bullets)))
        card_width = Inches(3.7)
        gap = Inches(0.3)
        top_pos = Inches(1.8)
        height = Inches(5.0)

        for i in range(num_cards):
            left_pos = Inches(0.8) + i * (card_width + gap)
            card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left_pos, top_pos, card_width, height)
            card.fill.solid()
            card.fill.fore_color.rgb = self._rgb(theme.card_bg_color)
            card.line.color.rgb = self._rgb(theme.card_border_color)

            tf = card.text_frame
            tf.word_wrap = True
            tf.margin_left = tf.margin_top = Inches(0.3)

            # Number badge
            p_num = tf.paragraphs[0]
            p_num.text = f"0{i+1}"
            p_num.font.name = theme.font_title
            p_num.font.size = Pt(22)
            p_num.font.bold = True
            p_num.font.color.rgb = self._rgb(theme.accent_color)

            bullet = bullets[i]
            p_title = tf.add_paragraph()
            p_title.text = bullet.header
            p_title.font.name = theme.font_title
            p_title.font.size = Pt(16)
            p_title.font.bold = True
            p_title.font.color.rgb = self._rgb(theme.primary_text)
            p_title.space_before = Pt(8)

            p_desc = tf.add_paragraph()
            p_desc.text = bullet.description
            p_desc.font.name = theme.font_body
            p_desc.font.size = Pt(13)
            p_desc.font.color.rgb = self._rgb(theme.secondary_text)
            p_desc.space_before = Pt(8)

    def _render_stat_callout_slide(self, slide, slide_data: SlideContent, theme: ThemeStyle):
        self._add_header(slide, slide_data.title, slide_data.subtitle, theme)

        # Big Stat Box Left
        stat_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.8), Inches(4.5), Inches(5.0))
        stat_box.fill.solid()
        stat_box.fill.fore_color.rgb = self._rgb(theme.card_bg_color)
        stat_box.line.color.rgb = self._rgb(theme.accent_color)
        stat_box.line.width = Pt(2.0)

        stf = stat_box.text_frame
        stf.word_wrap = True
        stf.margin_top = Inches(1.2)
        
        sp1 = stf.paragraphs[0]
        sp1.alignment = PP_ALIGN.CENTER
        sp1.text = slide_data.stat_number or "85%"
        sp1.font.name = theme.font_title
        sp1.font.size = Pt(54)
        sp1.font.bold = True
        sp1.font.color.rgb = self._rgb(theme.accent_color)

        sp2 = stf.add_paragraph()
        sp2.alignment = PP_ALIGN.CENTER
        sp2.text = slide_data.stat_label or "Key Benchmark Metric"
        sp2.font.name = theme.font_body
        sp2.font.size = Pt(16)
        sp2.font.color.rgb = self._rgb(theme.secondary_text)
        sp2.space_before = Pt(12)

        # Right Bullets Card
        detail_card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(5.6), Inches(1.8), Inches(6.9), Inches(5.0))
        detail_card.fill.solid()
        detail_card.fill.fore_color.rgb = self._rgb(theme.card_bg_color)
        detail_card.line.color.rgb = self._rgb(theme.card_border_color)

        dtf = detail_card.text_frame
        dtf.word_wrap = True
        dtf.margin_left = dtf.margin_top = Inches(0.4)

        dp = dtf.paragraphs[0]
        dp.text = "Context & Strategic Impact"
        dp.font.name = theme.font_title
        dp.font.size = Pt(18)
        dp.font.bold = True
        dp.font.color.rgb = self._rgb(theme.primary_text)

        for b in slide_data.bullets or []:
            bp = dtf.add_paragraph()
            bp.text = f"• {b.header}: {b.description}"
            bp.font.name = theme.font_body
            bp.font.size = Pt(13)
            bp.font.color.rgb = self._rgb(theme.secondary_text)
            bp.space_before = Pt(10)

    def _render_timeline_slide(self, slide, slide_data: SlideContent, theme: ThemeStyle):
        self._add_header(slide, slide_data.title, slide_data.subtitle, theme)

        bullets = slide_data.bullets or []
        count = min(4, max(1, len(bullets)))
        step_width = Inches(11.7 / count) - Inches(0.15)
        top_pos = Inches(2.2)

        for i in range(count):
            left_pos = Inches(0.8) + i * (step_width + Inches(0.15))
            
            # Step Card
            card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left_pos, top_pos, step_width, Inches(4.5))
            card.fill.solid()
            card.fill.fore_color.rgb = self._rgb(theme.card_bg_color)
            card.line.color.rgb = self._rgb(theme.card_border_color)

            tf = card.text_frame
            tf.word_wrap = True
            tf.margin_left = tf.margin_top = Inches(0.2)

            p_phase = tf.paragraphs[0]
            p_phase.text = f"PHASE 0{i+1}"
            p_phase.font.name = theme.font_title
            p_phase.font.size = Pt(12)
            p_phase.font.bold = True
            p_phase.font.color.rgb = self._rgb(theme.accent_color)

            b = bullets[i]
            p_title = tf.add_paragraph()
            p_title.text = b.header
            p_title.font.name = theme.font_title
            p_title.font.size = Pt(15)
            p_title.font.bold = True
            p_title.font.color.rgb = self._rgb(theme.primary_text)
            p_title.space_before = Pt(6)

            p_desc = tf.add_paragraph()
            p_desc.text = b.description
            p_desc.font.name = theme.font_body
            p_desc.font.size = Pt(12)
            p_desc.font.color.rgb = self._rgb(theme.secondary_text)
            p_desc.space_before = Pt(6)

    def _render_conclusion_slide(self, slide, slide_data: SlideContent, theme: ThemeStyle):
        self._add_header(slide, slide_data.title, slide_data.subtitle or "Summary & Actionable Next Steps", theme)

        # Highlight Card
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.8), Inches(11.7), Inches(5.0))
        card.fill.solid()
        card.fill.fore_color.rgb = self._rgb(theme.card_bg_color)
        card.line.color.rgb = self._rgb(theme.accent_color)
        card.line.width = Pt(2.0)

        tf = card.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = Inches(0.4)

        p = tf.paragraphs[0]
        p.text = "Key Executive Takeaways"
        p.font.name = theme.font_title
        p.font.size = Pt(20)
        p.font.bold = True
        p.font.color.rgb = self._rgb(theme.accent_color)

        for b in slide_data.bullets or []:
            bp = tf.add_paragraph()
            bp.text = f"✔  {b.header}: {b.description}"
            bp.font.name = theme.font_body
            bp.font.size = Pt(14)
            bp.font.color.rgb = self._rgb(theme.primary_text)
            bp.space_before = Pt(12)

pptx_renderer = PPTXRenderer()
