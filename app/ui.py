"""Source-grounded answer checker. Talks to the API only: python -m app.ui"""
import html
import os
from pathlib import Path
from zipfile import BadZipFile

from docx import Document
from docx.opc.exceptions import OpcError, PackageNotFoundError
from pypdf import PdfReader
from pypdf.errors import PdfReadError, PdfStreamError

os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")

import gradio as gr
import requests

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
MAX_SOURCE_CHARS = 50_000
MAX_UPLOAD_BYTES = 10 * 1024 * 1024

EXAMPLES = (
    ("Supported", "The Pacific Ocean is the largest ocean on Earth.",
     "The Pacific Ocean is the largest ocean on Earth."),
    ("Wrong number", "The Pacific Ocean covers about 165 million square kilometers.",
     "The Pacific Ocean covers 65 million square kilometers."),
    ("Invented fact", "The Pacific Ocean is the largest ocean on Earth.",
     "The Pacific Ocean has a hidden city built by ancient sailors."),
)


def _notice(text: str) -> str:
    return f'<div class="notice">{html.escape(text)}</div>'


def _source_card(source: str) -> str:
    return (
        '<details class="source-card"><summary>Source</summary>'
        f'<pre>{html.escape(source)}</pre></details>'
    )


class UploadProblem(Exception):
    pass


def _upload_summary(file_name: str, text: str, page_count: int | None) -> str:
    info = [f'<span class="upload-file-name">{html.escape(file_name)}</span>']
    if page_count is not None:
        info.append(f'<span>{page_count} pages</span>')
    info.append(f'<span>{len(text):,} characters</span>')
    limit_note = ""
    if len(text) > MAX_SOURCE_CHARS:
        choice = "Choose a page range below or trim the source" if page_count else "Trim the source"
        limit_note = (
            f'<p class="upload-warning">This exceeds the {MAX_SOURCE_CHARS:,}-character '
            f'API limit. {choice}; no text was cut off.</p>'
        )
    return (
        f'<div class="upload-chip"><span class="upload-chip-icon" aria-hidden="true">↥</span>'
        f'<span class="upload-chip-details"><b>{" · ".join(info)}</b>'
        f'<small>Text is ready in the source box for review and editing.</small></span></div>'
        f'{limit_note}'
    )


def extract_upload(file_path: str | None) -> tuple[str, str, list[str]]:
    if not file_path:
        return "", _notice("Choose a PDF, DOCX, or TXT file to upload."), []

    path = Path(str(file_path))
    text = ""
    page_texts: list[str] = []
    status = ""
    cleanup_failed = False
    try:
        if not path.is_file():
            raise UploadProblem("The uploaded file couldn't be opened.")
        if path.stat().st_size > MAX_UPLOAD_BYTES:
            raise UploadProblem("Files must be 10 MB or smaller.")

        suffix = path.suffix.casefold()
        if suffix == ".txt":
            text = path.read_text(encoding="utf-8-sig")
        elif suffix == ".docx":
            document = Document(str(path))
            parts = [paragraph.text for paragraph in document.paragraphs if paragraph.text]
            for table in document.tables:
                for row in table.rows:
                    cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                    if cells:
                        parts.append("\t".join(cells))
            text = "\n".join(parts)
        elif suffix == ".pdf":
            with path.open("rb") as pdf_file:
                reader = PdfReader(pdf_file)
                if reader.is_encrypted:
                    raise UploadProblem("Password-protected PDFs aren't supported.")
                page_texts = [page.extract_text() or "" for page in reader.pages]
            text = "\n".join(page_texts)
            if not text.strip():
                raise UploadProblem(
                    "No selectable text was found. This PDF may be scanned; OCR isn't "
                    "available. Try a text-based PDF or paste the text."
                )
        else:
            raise UploadProblem("Unsupported file type. Upload a PDF, DOCX, or TXT file.")

        if not text.strip():
            raise UploadProblem("No readable text was found in the file.")
        status = _upload_summary(
            path.name, text, len(page_texts) if suffix == ".pdf" else None
        )
    except UploadProblem as error:
        text, page_texts = "", []
        status = _notice(str(error))
    except UnicodeDecodeError:
        text, page_texts = "", []
        status = _notice("This text file isn't valid UTF-8. Save it as UTF-8 and try again.")
    except (
        PdfReadError, PdfStreamError, EOFError, NotImplementedError, BadZipFile, OpcError,
        PackageNotFoundError, OSError, ValueError, KeyError, SyntaxError,
    ):
        text, page_texts = "", []
        status = _notice("This file appears damaged or unreadable. Try another copy.")
    finally:
        try:
            path.unlink()
        except FileNotFoundError:
            pass
        except OSError:
            cleanup_failed = True

    if cleanup_failed:
        return "", _notice("The temporary upload couldn't be removed; nothing was loaded."), []
    return text, status, page_texts


def upload_source(file_path: str | None):
    text, status, pages = extract_upload(file_path)
    if not text:
        return gr.update(), status, [], gr.update(visible=False), None
    keep_pages = pages if len(text) > MAX_SOURCE_CHARS else []
    return (
        text, status, keep_pages, gr.update(visible=bool(keep_pages)), None,
    )


def clear_upload():
    return "", "", [], gr.update(visible=False), "", None


def choose_pdf_range(pages: list[str], first: float | None, last: float | None):
    try:
        if not pages or first is None or last is None:
            raise UploadProblem("Choose a valid PDF page range.")
        first_value, last_value = float(first), float(last)
        if not first_value.is_integer() or not last_value.is_integer():
            raise UploadProblem("Page numbers must be whole numbers.")
        start, end = int(first_value), int(last_value)
        if start < 1 or end < start or end > len(pages):
            raise UploadProblem(f"Choose pages from 1 to {len(pages)}.")
        selected = "\n".join(pages[start - 1:end])
        if not selected.strip():
            raise UploadProblem("The selected pages contain no selectable text.")
        if len(selected) > MAX_SOURCE_CHARS:
            raise UploadProblem(
                f"Pages {start}-{end} still contain {len(selected):,} characters. "
                "Choose a narrower range or trim the source."
            )
    except UploadProblem as error:
        return gr.update(), _notice(str(error)), pages, gr.update(visible=True)
    except (AttributeError, TypeError, ValueError, OverflowError):
        return gr.update(), _notice("Enter whole-number page values."), pages, gr.update(visible=True)

    status = (
        f'<div class="upload-info">Pages {start}-{end}: {len(selected):,} characters. '
        "Review or edit the selected text before continuing.</div>"
    )
    return selected, status, [], gr.update(visible=False)


def check(source: str, answer: str) -> str:
    if not source.strip() or not answer.strip():
        return _notice("Add both a source passage and an answer to run a check.")
    try:
        response = requests.post(
            f"{API_URL}/check", json={"source": source, "answer": answer}, timeout=120
        )
        response.raise_for_status()
        data = response.json()
    except requests.ConnectionError:
        return _notice("The API isn't running or can't be reached. Start the backend and try again.")
    except requests.RequestException:
        return _notice("The API couldn't complete this check. Please try again.")
    except (ValueError, TypeError):
        return _notice("The API returned an unexpected response. Please try again.")

    try:
        verdict = data["verdict"]
        confidence = min(1.0, max(0.0, float(data["confidence"])))
        support = float(data["support_score"])
        response_ms = float(data["response_ms"])
        cut_off = data["cut_off"] is True
    except (KeyError, TypeError, ValueError):
        return _notice("The API returned an incomplete result. Please try again.")

    supported = verdict == "Supported"
    icon = "✓" if supported else "!"
    label = verdict if verdict in ("Supported", "Not supported") else "Unable to classify"
    cutoff = (
        '<p class="cutoff-warning">Some input was cut off before scoring.</p>'
        if cut_off else ""
    )
    return (
        f'<section class="check-result {"supported" if supported else "unsupported"}">'
        f'<h3><span class="verdict-icon">{icon}</span>{html.escape(label)}</h3>'
        '<div class="confidence-label">Confidence <span>(not a probability)</span></div>'
        f'<div class="confidence-track" role="img" aria-label="Confidence '
        f'{confidence:.0%}, not a probability"><div class="confidence-fill" '
        f'style="width:{confidence * 100:.1f}%"></div></div>'
        f'<div class="result-meta"><span>Support score <b>{html.escape(f"{support:.3f}")}</b></span>'
        f'<span>Time <b>{html.escape(f"{response_ms:.1f}")} ms</b></span></div>'
        f'{cutoff}</section>'
    )


def refresh_stats() -> str:
    try:
        response = requests.get(f"{API_URL}/stats", timeout=10)
        response.raise_for_status()
        data = response.json()
    except requests.ConnectionError:
        return _notice("The API isn't running or can't be reached. Start it to load recent checks.")
    except requests.RequestException:
        return _notice("Recent checks couldn't be loaded. Please try again.")
    except (ValueError, TypeError):
        return _notice("The API returned unexpected history data.")

    try:
        counts = {"Supported": 0, "Not supported": 0}
        for row in data["by_model"]:
            if row["verdict"] in counts:
                counts[row["verdict"]] += int(row["n"])
        recent = "".join(
            f'<li><span>{html.escape(str(row["verdict"]))}</span>'
            f'<small>{html.escape(str(row["created_at"]))} · '
            f'{int(row["answer_chars"])} chars · {float(row["response_ms"]):.1f} ms</small></li>'
            for row in data["recent"]
        )
    except (KeyError, TypeError, ValueError):
        return _notice("The API returned incomplete history data.")
    return (
        '<section class="stats-card"><h3>Recent checks</h3>'
        f'<div class="stat-counts"><span>Supported <b>{counts["Supported"]}</b></span>'
        f'<span>Not supported <b>{counts["Not supported"]}</b></span></div>'
        f'<ul>{recent or "<li class=empty-history>No checks yet.</li>"}</ul>'
        '<small>Only check metadata is shown; answer text is not stored here.</small></section>'
    )


def set_source(source: str):
    if not source.strip():
        return (
            "", "", gr.update(visible=True), gr.update(visible=False), [],
            gr.update(visible=True), gr.update(visible=False),
            _notice("Paste a source passage before starting the chat."),
            gr.update(), gr.update(), gr.update(), gr.update(),
        )
    if len(source) > MAX_SOURCE_CHARS:
        return (
            "", "", gr.update(visible=True), gr.update(visible=False), [],
            gr.update(visible=True), gr.update(visible=False),
            _notice(
                f"This source has {len(source):,} characters; the API limit is "
                f"{MAX_SOURCE_CHARS:,}. Trim it or choose a shorter PDF page range."
            ),
            gr.update(), gr.update(), gr.update(), gr.update(),
        )
    return (
        source, _source_card(source), gr.update(visible=False), gr.update(visible=True),
        [], gr.update(visible=True), gr.update(visible=True), "", "", [],
        gr.update(visible=False), "",
    )


def change_source(source: str):
    return (
        "", source, "", gr.update(visible=True), gr.update(visible=False), [],
        gr.update(visible=True), gr.update(visible=False), "", "", [], 
        gr.update(visible=False), "", None, "", "", "", gr.update(visible=False),
    )


def new_chat():
    return (
        "", "", "", gr.update(visible=True), gr.update(visible=False), [],
        gr.update(visible=True), gr.update(visible=False), "", "", [],
        gr.update(visible=False), "", None, "", "", "", gr.update(visible=False),
    )


def begin_turn(answer: str, messages: list):
    if not answer.strip():
        return (
            messages or [], "", "", gr.update(visible=False),
            gr.update(visible=not messages), _notice("Enter an answer to check."),
        )
    history = list(messages or [])
    history.append({"role": "user", "content": html.escape(answer)})
    return history, "", answer, gr.update(visible=True), gr.update(visible=False), ""


def finish_turn(source: str, answer: str, messages: list):
    history = list(messages or [])
    if answer.strip():
        history.append({"role": "assistant", "content": check(source, answer)})
    return history, gr.update(visible=False), refresh_stats(), ""


def begin_example(source: str, answer: str):
    history = [{"role": "user", "content": html.escape(answer)}]
    return (
        source, _source_card(source), gr.update(visible=False), gr.update(visible=True),
        history, gr.update(visible=False), gr.update(visible=True), "", answer,
        gr.update(visible=True), "",
    )


CSS = """
:root {
  color-scheme: dark;
  --accent: linear-gradient(110deg, #6366f1, #8b5cf6);
  --accent-solid: #818cf8;
}
body { background: #090a10 !important; color: #ececf4 !important; }
footer, .built-with { display: none !important; }
* { scrollbar-color: #454565 #11121b; }
a, a:visited { color: #a5b4fc !important; }
button:focus-visible, a:focus-visible, input:focus-visible, textarea:focus-visible,
[role="tab"]:focus-visible {
  outline: 2px solid var(--accent-solid) !important;
  outline-offset: 2px;
  box-shadow: 0 0 0 3px #6366f155 !important;
}
button[role="tab"] { color: #b7b7cb !important; }
button[role="tab"][aria-selected="true"] { color: #c4b5fd !important; border-color: #818cf8 !important; }
.progress-bar, .progress-bar-wrap, .loader, .loading { color: #a5b4fc !important; accent-color: #818cf8 !important; }
.gr-button-primary, button.primary, .gr-button-primary:hover, button.primary:hover {
  background: var(--accent) !important; border-color: transparent !important; color: #fff !important;
}
.app-shell {
  display: flex; align-items: stretch; gap: 0; width: 100%; max-width: 100%;
  min-width: 0; min-height: 100vh; box-sizing: border-box; background: #090a10;
}
.sidebar {
  box-sizing: border-box; flex: 0 0 260px !important; width: 260px !important;
  min-width: 260px !important; max-width: 260px !important; padding: 1.2rem;
  background: #0e0f18; border-right: 1px solid #242536; }
.sidebar h2 { font-size: 1.05rem; letter-spacing: .02em; }
.sidebar .gr-button { width: 100%; }
.sidebar .new-chat { background: var(--accent) !important; border: 0 !important; }
.example-chip { text-align: left; background: #171824 !important; border: 1px solid #292a3c !important; }
.chat-main {
  display: flex; flex: 1 1 0; flex-direction: column; min-width: 0; min-height: 100vh;
  box-sizing: border-box; padding: 1rem clamp(1rem, 5vw, 4rem);
}
.app-shell:has(.source-setup:not([style*="display: none"])) .empty-state,
.app-shell:has(.source-setup:not([style*="display: none"])) .chat-history { display: none !important; }
.source-setup {
  box-sizing: border-box; max-width: 760px; width: 100%; margin: auto;
  padding: clamp(1.25rem, 3vw, 2rem) !important; border: 1px solid #292a40 !important;
  border-radius: 16px !important; background: #10111a !important;
  box-shadow: 0 18px 60px #0005 !important;
}
.source-setup > div, .source-setup .block, .source-setup .wrap, .source-setup .container,
.source-setup .form { background: transparent !important; box-shadow: none !important; }
.source-intro { text-align: center; margin: 0 0 1.25rem; }
.source-orb {
  width: 48px; height: 48px; margin: 0 auto .8rem; border-radius: 50%;
  background: radial-gradient(circle at 35% 30%, #c4b5fd, #818cf8 45%, #6d28d9 82%);
  box-shadow: 0 0 24px #8b5cf677, 0 0 52px #6366f144;
}
.source-intro h1 { margin: 0; font-size: clamp(1.5rem, 3vw, 1.9rem); letter-spacing: -.025em; }
.source-intro p { margin: .45rem 0 0; color: #a4a4b8; font-size: .95rem; }
.upload-button {
  box-sizing: border-box; width: 100%; min-height: 104px; display: flex; flex-direction: column;
  justify-content: center; gap: .4rem; white-space: pre-line; text-align: center;
  border: 1px dashed #6258a8 !important; border-radius: 13px !important;
  background: #141521 !important; color: #e4e2f5 !important; font-weight: 550;
  transition: background .15s ease, border-color .15s ease;
}
.upload-button::before { content: "↑"; color: #a5b4fc; font-size: 1.5rem; line-height: 1; }
.upload-button:hover { background: #19192b !important; border-color: #a78bfa !important; }
.upload-file-row { align-items: center; gap: .5rem; }
.upload-chip {
  display: flex; align-items: center; gap: .65rem; min-width: 0; padding: .55rem .75rem;
  border: 1px solid #303149; border-radius: 12px; background: #151622; color: #e5e4f2;
}
.upload-chip-icon { color: #a5b4fc; font-size: 1.1rem; }
.upload-chip-details { display: grid; min-width: 0; gap: .15rem; }
.upload-chip-details b { display: flex; flex-wrap: wrap; gap: .2rem .45rem; font-size: .82rem; }
.upload-file-name { max-width: 360px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.upload-chip-details small { color: #9595aa; font-size: .75rem; }
.upload-warning { margin: .45rem 0 0; color: #c4b5fd; font-size: .82rem; }
.upload-remove { display: none !important; flex: 0 0 auto; }
.upload-file-row:has(.upload-chip) .upload-remove { display: flex !important; }
.upload-remove { border: 1px solid #383951 !important; border-radius: 10px !important;
  background: #191a27 !important; color: #c4b5fd !important; }
.source-divider { display: flex; align-items: center; gap: .8rem; margin: .9rem 0 .45rem;
  color: #89899f; font-size: .8rem; }
.source-divider::before, .source-divider::after { content: ""; height: 1px; flex: 1; background: #292a3a; }
.source-textarea textarea {
  box-sizing: border-box; height: 260px !important; min-height: 260px !important; max-height: 260px !important;
  resize: vertical !important; padding: 1rem !important; line-height: 1.55;
  background: #0d0e16 !important; color: #f4f4fb !important;
  border: 1px solid #303146 !important; border-radius: 13px !important;
}
.source-counter { margin: .4rem .1rem .85rem; text-align: right; color: #9292a8; font-size: .78rem; }
.source-counter.over-limit { color: #fb7185; font-weight: 650; }
.page-range-panel { align-items: end; gap: .6rem; }
.page-range-panel button { white-space: nowrap; }
.source-status:empty, .page-range-status:empty { display: none; }
.source-setup .notice { margin: .4rem 0; border-color: #51416f; color: #ddd6fe; background: #191526; }
.use-source { width: 100%; }
.use-source { width: 100%; min-height: 50px; border: 0 !important; border-radius: 12px !important;
  background: var(--accent) !important; color: white !important; font-weight: 650; }
.use-source:disabled { opacity: .48; cursor: not-allowed; }
.chat-composer textarea { background: #12131d !important; color: #f4f4fb !important;
  border: 1px solid #303146 !important; border-radius: 18px !important; }
.source-controls { display: flex; align-items: flex-start; gap: .75rem; margin: .4rem auto 0;
  max-width: 900px; width: 100%; }
.source-card { flex: 1; border: 1px solid #28293a; border-radius: 14px; background: #11121b;
  padding: .8rem 1rem; color: #d7d7e4; }
.source-card summary { cursor: pointer; color: #c4b5fd; font-weight: 650; }
.source-card pre { white-space: pre-wrap; overflow-wrap: anywhere; max-height: 180px; overflow: auto; }
.change-source button { white-space: nowrap; background: #171824 !important; border: 1px solid #303146 !important; }
.chat-history { max-width: 900px; width: 100%; margin: 0 auto; flex: 1; background: transparent !important; }
.chat-history > div { background: transparent !important; }
.empty-state { flex: 1; min-height: 280px; display: flex; flex-direction: column; align-items: center;
  justify-content: center; text-align: center; gap: .5rem; }
.empty-state h1 { margin: .4rem 0 0; font-size: clamp(1.5rem, 3vw, 2rem); }
.empty-state p { color: #9c9caf; margin: 0; }
.orb { width: 92px; height: 92px; border-radius: 50%;
  background: radial-gradient(circle at 35% 30%, #c4b5fd, #818cf8 42%, #6d28d9 75%, #312e81);
  box-shadow: 0 0 28px #8b5cf677, 0 0 80px #6366f144; animation: orb-glow 3s ease-in-out infinite alternate; }
@keyframes orb-glow { to { transform: scale(1.06); box-shadow: 0 0 45px #a78bfa99, 0 0 100px #6366f166; } }
.chat-composer { position: sticky; bottom: 0; z-index: 3; align-self: center;
  width: min(900px, 100%); max-width: 100%; margin: auto 0 0;
  padding: .8rem 0 1rem; background: linear-gradient(transparent, #090a10 18%); }
.chat-composer textarea { min-height: 58px !important; max-height: 180px !important; padding: 1rem !important; }
.chat-composer .send-button { background: var(--accent) !important; border: 0 !important; }
.safety-note { color: #8d8da1; text-align: center; font-size: .78rem; margin: .5rem 0 0; }
.typing { display: flex; align-items: center; gap: 5px; padding: .8rem 1rem; color: #b6a8f5; }
.typing i { width: 7px; height: 7px; background: #a78bfa; border-radius: 50%; animation: dot 1s infinite ease-in-out; }
.typing i:nth-child(2) { animation-delay: .15s; } .typing i:nth-child(3) { animation-delay: .3s; }
@keyframes dot { 0%, 60%, 100% { opacity: .35; transform: translateY(0); } 30% { opacity: 1; transform: translateY(-4px); } }
.check-result { max-width: 680px; padding: 1rem 1.1rem; border: 1px solid #303146; border-radius: 16px;
  background: #141521; color: #f1f0fa; }
.check-result h3 { margin: 0 0 .8rem; font-size: 1rem; }
.verdict-icon { display: inline-grid; place-items: center; width: 1.5rem; height: 1.5rem; margin-right: .55rem;
  border-radius: 50%; background: var(--accent); color: white; }
.confidence-label, .result-meta { display: flex; justify-content: space-between; gap: 1rem; font-size: .83rem; }
.confidence-label span { color: #a2a1b5; }
.confidence-track { height: 9px; margin: .5rem 0 .85rem; overflow: hidden; border-radius: 99px; background: #292a3b; }
.confidence-fill { height: 100%; border-radius: inherit; background: var(--accent); }
.result-meta { justify-content: flex-start; flex-wrap: wrap; color: #aaa9bd; }
.result-meta b { color: #f1f0fa; margin-left: .25rem; }
.cutoff-warning { margin: .8rem 0 0; padding: .6rem .75rem; border-radius: 9px;
  color: #c4b5fd; background: #211b35; font-size: .82rem; }
.stats-card { margin-top: 1.5rem; border-top: 1px solid #292a3b; padding-top: 1rem; }
.stats-card h3 { font-size: .88rem; color: #c5c4d2; }
.stat-counts { display: grid; gap: .45rem; color: #aaa9bd; font-size: .82rem; }
.stat-counts b { float: right; color: #ececf4; }
.stats-card ul { list-style: none; padding: 0; margin: .8rem 0; }
.stats-card li { display: grid; gap: .15rem; padding: .5rem 0; border-top: 1px solid #20212e; font-size: .8rem; }
.stats-card li small, .stats-card > small { color: #858598; font-size: .72rem; }
.notice { padding: .7rem; border: 1px solid #51416f; border-radius: 10px; color: #ddd6fe; background: #191526; }
.mobile-menu { display: none; }
@media (max-width: 760px) {
  .app-shell { position: relative; }
  .sidebar { display: none !important; position: absolute !important; z-index: 10; inset: 0 auto 0 0;
    height: 100dvh; overflow-y: auto; box-shadow: 18px 0 50px #0009; }
  .app-shell:has(#sidebar-toggle:checked) .sidebar { display: flex !important; }
  .chat-main { min-height: 100dvh; padding: .75rem; }
  .source-setup { padding: 1.15rem !important; }
  .source-orb { width: 42px; height: 42px; }
  .source-intro { margin-bottom: 1rem; }
  .source-intro p { font-size: .86rem; }
  .upload-button { min-height: 96px; padding: .75rem !important; }
  .source-textarea textarea { height: 230px !important; min-height: 230px !important; max-height: 230px !important; }
  .chat-composer { width: 100%; }
  .mobile-menu { display: block; position: sticky; top: .4rem; z-index: 20; align-self: flex-start; }
  .mobile-menu label { cursor: pointer; display: inline-block; padding: .45rem .7rem; border: 1px solid #303146;
    border-radius: 10px; background: #12131d; color: #ddd6fe; }
  #sidebar-toggle { position: absolute; width: 1px; height: 1px; opacity: 0; }
  .chat-history { min-height: 50vh; }
  .source-controls { flex-direction: column; }
  .source-entry-row, .page-range-panel { flex-direction: column; }
  .upload-file-row { align-items: stretch; }
  .upload-file-name { max-width: 48vw; }
  .upload-remove { width: 100%; }
}
"""

JS = """() => {
  const syncSourceEntry = () => {
    const textarea = document.querySelector(".source-textarea textarea");
    const counter = document.querySelector(".source-counter");
    const button = document.querySelector(".use-source");
    if (!textarea || !counter || !button) return;
    const count = textarea.value.length;
    counter.textContent = `${count.toLocaleString("en-US")} / 50,000`;
    counter.classList.toggle("over-limit", count > 50000);
    const invalid = count === 0 || !textarea.value.trim() || count > 50000;
    button.disabled = invalid;
    button.setAttribute("aria-disabled", String(invalid));
  };
  window.syncSourceEntry = syncSourceEntry;
  document.addEventListener("input", (event) => {
    if (event.target.matches(".source-textarea textarea")) syncSourceEntry();
  }, true);
  document.addEventListener("change", (event) => {
    if (event.target.matches(".source-textarea textarea")) syncSourceEntry();
  }, true);
  window.setTimeout(syncSourceEntry, 0);
  document.addEventListener("keydown", (event) => {
    if (event.key !== "Enter" || event.isComposing ||
        !event.target.matches(".chat-composer textarea")) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    if (event.shiftKey) {
      const box = event.target;
      box.setRangeText("\\n", box.selectionStart, box.selectionEnd, "end");
      box.dispatchEvent(new InputEvent("input", {
        bubbles: true, inputType: "insertLineBreak", data: "\\n"
      }));
    } else {
      document.querySelector(".chat-composer button")?.click();
    }
  }, true);
}"""

with gr.Blocks(
    title="Source Check", analytics_enabled=False, css=CSS, js=JS,
    theme=gr.themes.Base(primary_hue="indigo", secondary_hue="violet", neutral_hue="slate"),
    fill_height=True, fill_width=True, delete_cache=(60, 60)
) as demo:
    source_state = gr.State("")
    pending_answer = gr.State("")
    with gr.Row(elem_classes="app-shell"):
        with gr.Column(elem_classes="sidebar", scale=0, min_width=250):
            gr.Markdown("## Source Check")
            new_chat_button = gr.Button("＋  New chat", elem_classes="new-chat")
            gr.Markdown("### Try an example")
            example_buttons = [
                gr.Button(name, elem_classes="example-chip", size="sm")
                for name, _, _ in EXAMPLES
            ]
            stats_output = gr.HTML()
        with gr.Column(elem_classes="chat-main", scale=1):
            gr.HTML(
                '<div class="mobile-menu"><label for="sidebar-toggle">☰ Menu</label>'
                '<input id="sidebar-toggle" type="checkbox"></div>'
            )
            source_setup = gr.Group(elem_classes="source-setup")
            with source_setup:
                gr.HTML(
                    '<div class="source-intro"><div class="source-orb"></div>'
                    '<h1>Add your source</h1>'
                    '<p>Upload a file or paste text to check answers against</p></div>'
                )
                upload_button = gr.UploadButton(
                    "Drop a PDF, DOCX or TXT here or click to browse\nMax 10 MB",
                    file_types=[".pdf", ".docx", ".txt"], file_count="single",
                    elem_classes="upload-button",
                )
                with gr.Row(elem_classes="upload-file-row"):
                    upload_status = gr.HTML()
                    remove_upload_button = gr.Button("Remove", size="sm", elem_classes="upload-remove")
                gr.HTML('<div class="source-divider"><span>or paste text</span></div>')
                source_input = gr.Textbox(
                    show_label=False, lines=10,
                    placeholder="Paste the source passage here...",
                    elem_classes="source-textarea",
                )
                gr.HTML('<div class="source-counter" aria-live="polite">0 / 50,000</div>')
                source_status = gr.HTML(elem_classes="source-status")
                pdf_pages = gr.JSON(value=[], visible=False)
                with gr.Row(
                    elem_classes="page-range-panel", visible=False
                ) as page_range_panel:
                    first_page = gr.Number(label="First page", value=1, precision=0, minimum=1)
                    last_page = gr.Number(label="Last page", value=1, precision=0, minimum=1)
                    range_button = gr.Button("Use page range", size="sm")
                page_range_status = gr.HTML()
                set_source_button = gr.Button(
                    "Use this source", variant="primary", interactive=False,
                    elem_classes="use-source",
                )
            with gr.Row(elem_classes="source-controls", visible=False) as source_controls:
                source_card = gr.HTML()
                change_source_button = gr.Button("Change source", elem_classes="change-source")
            empty_state = gr.HTML(
                '<div class="empty-state"><div class="orb"></div>'
                '<h1>What should I fact-check?</h1>'
                '<p>Paste a source, then send any answer to check its support.</p></div>'
            )
            chatbot = gr.Chatbot(
                type="messages", elem_classes="chat-history", height="calc(100dvh - 260px)",
                placeholder="", sanitize_html=True, feedback_options=None, show_copy_button=False,
                group_consecutive_messages=False,
            )
            typing_indicator = gr.HTML(
                '<div class="typing" aria-label="Checking"><i></i><i></i><i></i></div>',
                visible=False,
            )
            with gr.Column(elem_classes="chat-composer", visible=False) as composer:
                chat_status = gr.HTML()
                with gr.Row():
                    answer_input = gr.Textbox(
                        show_label=False, lines=2, max_lines=8, scale=8,
                        placeholder="Paste an answer to check... (Enter to send)",
                    )
                    send_button = gr.Button("↑", elem_classes="send-button", scale=1)
                gr.Markdown(
                    "This can make mistakes. Supported means backed by the source, not necessarily true.",
                    elem_classes="safety-note",
                )

    upload_button.upload(
        upload_source,
        inputs=upload_button,
        outputs=[source_input, upload_status, pdf_pages, page_range_panel, upload_button],
    ).then(
        None, inputs=source_input, js="(source) => { window.syncSourceEntry?.(); }",
    )
    range_button.click(
        choose_pdf_range,
        inputs=[pdf_pages, first_page, last_page],
        outputs=[source_input, page_range_status, pdf_pages, page_range_panel],
    ).then(
        None, inputs=source_input, js="(source) => { window.syncSourceEntry?.(); }",
    )
    remove_upload_button.click(
        clear_upload,
        outputs=[
            source_input, upload_status, pdf_pages, page_range_panel,
            page_range_status, upload_button,
        ],
    ).then(
        None, inputs=source_input, js="(source) => { window.syncSourceEntry?.(); }",
    )
    source_outputs = [
        source_state, source_card, source_setup, source_controls, chatbot,
        empty_state, composer, source_status, upload_status, pdf_pages,
        page_range_panel, page_range_status,
    ]
    set_source_button.click(set_source, source_input, source_outputs)
    change_source_button.click(
        change_source,
        source_state,
        [source_state, source_input, source_card, source_setup, source_controls, chatbot,
         empty_state, composer, source_status, upload_status, pdf_pages, page_range_panel,
         page_range_status, upload_button, answer_input, chat_status, pending_answer,
         typing_indicator],
    )
    new_chat_button.click(
        new_chat,
        outputs=[source_state, source_input, source_card, source_setup, source_controls,
                 chatbot, empty_state, composer, source_status, upload_status, pdf_pages,
                 page_range_panel, page_range_status, upload_button, answer_input,
                 chat_status, pending_answer, typing_indicator],
    )

    begin_outputs = [chatbot, answer_input, pending_answer, typing_indicator, empty_state, chat_status]
    finish_inputs = [source_state, pending_answer, chatbot]
    finish_outputs = [chatbot, typing_indicator, stats_output, pending_answer]
    send_button.click(begin_turn, [answer_input, chatbot], begin_outputs).then(
        finish_turn, finish_inputs, finish_outputs
    )
    answer_input.submit(begin_turn, [answer_input, chatbot], begin_outputs).then(
        finish_turn, finish_inputs, finish_outputs
    )
    example_outputs = [
        source_state, source_card, source_setup, source_controls, chatbot, empty_state,
        composer, answer_input, pending_answer, typing_indicator, chat_status,
    ]
    for button, (_, source, answer) in zip(example_buttons, EXAMPLES):
        button.click(
            lambda source=source, answer=answer: begin_example(source, answer),
            outputs=example_outputs,
        ).then(finish_turn, finish_inputs, finish_outputs)
    demo.load(refresh_stats, outputs=stats_output)


if __name__ == "__main__":
    demo.launch(
        server_name=os.getenv("UI_HOST", "127.0.0.1"),
        server_port=7860,
        max_file_size="10mb",
    )
