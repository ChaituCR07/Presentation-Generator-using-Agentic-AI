"""
Unit test for python-pptx presentation builder visual engine.
"""

from pathlib import Path
from tools.pptx_tools import pptx_renderer
from schemas.pydantic_models import PresentationContent, SlideContent, BulletPoint, SlideLayoutType

def test_pptx_renderer_build(tmp_path):
    output_file = str(tmp_path / "test_output.pptx")
    
    slides = [
        SlideContent(
            slide_id=1,
            title="Executive Presentation Title",
            subtitle="Subtitle Document Analysis",
            layout_type=SlideLayoutType.TITLE
        ),
        SlideContent(
            slide_id=2,
            title="Key Financial Metrics",
            layout_type=SlideLayoutType.STAT_CALLOUT,
            stat_number="$14.2M",
            stat_label="ARR Revenue Benchmark",
            bullets=[BulletPoint(header="Growth Rate", description="Increased by 34% year over year.")]
        ),
        SlideContent(
            slide_id=3,
            title="Strategic Recommendations",
            layout_type=SlideLayoutType.CONCLUSION,
            bullets=[BulletPoint(header="Action Item 1", description="Deploy multi-agent architecture.")]
        )
    ]

    content = PresentationContent(
        presentation_title="Test Presentation",
        subtitle="Visual Engine Verification",
        slides=slides
    )

    result_path = pptx_renderer.build_presentation(content, "modern_dark", output_file)
    assert Path(result_path).exists()
    assert Path(result_path).stat().st_size > 0
