# AI Presentation Generation Agent

A production-ready AI Presentation Generation System that automatically converts uploaded PDF documents into PowerPoint presentations (`.pptx`) using a **Multi-Agent Architecture orchestrated with LangGraph**, **Retrieval-Augmented Generation (RAG)**, **Model Context Protocol (MCP)** tools, and **LiteLLM**.

---

## 🌟 Key Features

1. **Multi-Agent Architecture (LangGraph)**:
   - **Document Processing Agent**: Extracts PDF text, headers, and metadata, chunking content into ChromaDB vector store.
   - **Planner Agent**: Synthesizes core themes into a slide outline with assigned layout types.
   - **Content Agent**: Writes crisp executive slide content and speaker notes using RAG context retrieval.
   - **Research Agent**: Verifies facts against source documents and attaches citations along with reference papers.
   - **Image & Diagram Agent**: Generates visual prompts and diagram recommendations.
   - **Design Agent**: Selects theme color palettes and validates layout constraints.
   - **Reviewer Agent**: Performs quality audit (conciseness, flow, duplication check, quality score).
   - **PowerPoint Agent**: Compiles visual slides using `python-pptx` visual rendering engine.

2. **Rich Visual Layouts & Themes**:
   - 5 Widescreen Themes: Modern Dark Tech, Corporate Navy, Emerald Innovation, Warm Minimalist, Cyber Neon.
   - Layout Types: Title, Agenda, 2-Column Comparison Split, 3-Card Grid, Key Stat Callout, Timeline Phase, and Conclusion Executive Takeaways.

3. **LiteLLM Multi-Model & Offline Fallback**:
   - Supports OpenAI (`gpt-4o`/`gpt-4o-mini`), Anthropic (`claude-3-5-sonnet`), Groq (`llama-3.3-70b`), and local Ollama (`llama3`).
   - Zero-downtime offline fallback capability when API keys are not present.

4. **REST API & Modern Glassmorphic Web UI**:
   - PDF upload & immediate indexing.
   - Interactive slide outline editor (add, remove, edit titles before building).
   - Real-time step progress visualizer across LangGraph agents.
   - Live slide preview cards and single slide regeneration.
   - Direct PowerPoint (`.pptx`) file download.

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Start Web Application
```bash
python main.py
```
Open your browser and navigate to: **`http://localhost:8000`**

### 3. Command Line Presentation Generation (CLI Mode)
Generate a PowerPoint presentation directly from a PDF file:
```bash
python main.py --pdf path/to/document.pdf --slides 7 --theme modern_dark
```

---

## 🧪 Running Automated Tests

Run the test suite covering RAG indexing, LangGraph agents, and PPTX rendering:
```bash
pytest tests/
```

---

## 📡 REST API Documentation

- `POST /api/upload`: Upload PDF file, parse text, index vectors.
- `POST /api/generate-outline`: Generate presentation outline.
- `POST /api/generate-presentation`: Trigger full presentation generation task.
- `GET /api/status/{task_id}`: Poll agent status and progress percentage.
- `POST /api/slides/regenerate`: Regenerate individual slide with custom prompt.
- `GET /api/presentations/{presentation_id}/download`: Download final `.pptx` file.
- `GET /api/themes`: Get list of supported presentation themes.
