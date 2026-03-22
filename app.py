import html
import json
import os
import re
import shutil
import socket
from io import StringIO
from pathlib import Path

import pandas as pd
import pdfplumber
import pytesseract
import streamlit as st
from groq import Groq
from PIL import Image


st.set_page_config(
    page_title="MedBuddy",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed",
)


ACCENT = "#0F766E"
ACCENT_DARK = "#115E59"
SURFACE = "#F8FAFC"
TEXT = "#0F172A"
MUTED = "#475569"
WARNING = "#B45309"
WARNING_BG = "#FFF7ED"
WARNING_BORDER = "#FDBA74"

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700;800&display=swap');

    html, body, [class*="css"] {{
        font-family: 'DM Sans', sans-serif;
    }}

    .stApp {{
        background:
            radial-gradient(circle at top left, rgba(15, 118, 110, 0.16), transparent 30%),
            linear-gradient(180deg, #F5FFFD 0%, #F8FAFC 42%, #ECFEFF 100%);
        color: {TEXT};
    }}

    .block-container {{
        max-width: 1120px;
        padding-top: 1.2rem;
        padding-bottom: 2rem;
        padding-left: 1rem;
        padding-right: 1rem;
    }}

    .hero-card,
    .section-card,
    .tip-card,
    .result-card,
    .report-card,
    .list-card,
    .source-card,
    .summary-banner,
    .stat-card {{
        background: rgba(255, 255, 255, 0.92);
        border: 1px solid rgba(15, 23, 42, 0.08);
        border-radius: 24px;
        box-shadow: 0 20px 60px rgba(15, 23, 42, 0.08);
    }}

    .hero-card {{
        padding: 1.4rem;
        margin-bottom: 1rem;
    }}

    .section-card,
    .result-card {{
        padding: 1.1rem;
        margin-top: 0.75rem;
    }}

    .tip-card {{
        padding: 0.95rem 1rem;
        margin-top: 0.75rem;
        border-left: 6px solid {ACCENT};
    }}

    .result-shell {{
        margin-top: 1rem;
    }}

    .summary-banner {{
        padding: 1.15rem 1.2rem;
        background: linear-gradient(135deg, rgba(15, 118, 110, 0.12) 0%, rgba(236, 254, 255, 0.95) 100%);
        margin-top: 0.9rem;
    }}

    .summary-banner strong {{
        display: block;
        color: {ACCENT_DARK};
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-bottom: 0.45rem;
    }}

    .summary-banner span {{
        color: {TEXT};
        font-size: 1.1rem;
        line-height: 1.65;
        font-weight: 700;
    }}

    .stat-card {{
        padding: 1rem 1.1rem;
        margin-top: 0.9rem;
        background: linear-gradient(180deg, #FFFFFF 0%, #F8FAFC 100%);
    }}

    .stat-label {{
        color: {MUTED};
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-bottom: 0.35rem;
    }}

    .stat-value {{
        color: {TEXT};
        font-size: 1.8rem;
        font-weight: 800;
        line-height: 1;
    }}

    .report-card,
    .source-card,
    .list-card {{
        padding: 1.05rem 1.1rem;
        margin-top: 0.95rem;
    }}

    .report-header {{
        color: {TEXT};
        font-size: 1.02rem;
        font-weight: 800;
        margin-bottom: 0.55rem;
    }}

    .report-body {{
        color: {TEXT};
        font-size: 0.98rem;
        line-height: 1.75;
    }}

    .source-card {{
        background: linear-gradient(180deg, rgba(248, 250, 252, 0.98) 0%, rgba(255, 255, 255, 0.96) 100%);
    }}

    .source-text {{
        color: {MUTED};
        font-size: 0.95rem;
        line-height: 1.7;
        white-space: pre-wrap;
        word-break: break-word;
    }}

    .list-card ul {{
        margin: 0.35rem 0 0 1.2rem;
        padding: 0;
    }}

    .list-card li {{
        color: {TEXT};
        line-height: 1.65;
        margin-bottom: 0.6rem;
    }}

    .schedule-wrap {{
        margin-top: 0.95rem;
    }}

    .eyebrow {{
        display: inline-block;
        padding: 0.35rem 0.7rem;
        border-radius: 999px;
        background: rgba(15, 118, 110, 0.12);
        color: {ACCENT_DARK};
        font-size: 0.82rem;
        font-weight: 700;
        letter-spacing: 0.02em;
        margin-bottom: 0.8rem;
    }}

    .hero-title {{
        font-size: clamp(2rem, 4vw, 3.4rem);
        line-height: 1.02;
        font-weight: 800;
        margin: 0;
        color: {TEXT};
    }}

    .hero-text {{
        color: {MUTED};
        font-size: 1rem;
        line-height: 1.65;
        margin-top: 0.85rem;
        margin-bottom: 0;
    }}

    .section-title {{
        font-size: 1.05rem;
        font-weight: 800;
        color: {TEXT};
        margin-bottom: 0.4rem;
    }}

    .section-subtitle {{
        color: {MUTED};
        margin-bottom: 0;
    }}

    .step-grid {{
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 0.75rem;
        margin-top: 0.9rem;
    }}

    .step-item {{
        background: {SURFACE};
        border-radius: 18px;
        padding: 0.9rem;
        border: 1px solid rgba(15, 23, 42, 0.06);
    }}

    .step-number {{
        width: 2rem;
        height: 2rem;
        border-radius: 999px;
        background: {ACCENT};
        color: white;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        margin-bottom: 0.65rem;
    }}

    .step-item strong {{
        display: block;
        margin-bottom: 0.25rem;
        color: {TEXT};
    }}

    .step-item span {{
        color: {MUTED};
        font-size: 0.95rem;
        line-height: 1.5;
    }}

    .pill-row {{
        display: flex;
        gap: 0.5rem;
        flex-wrap: wrap;
        margin-top: 0.9rem;
    }}

    .pill {{
        border-radius: 999px;
        padding: 0.45rem 0.75rem;
        background: rgba(15, 118, 110, 0.08);
        color: {ACCENT_DARK};
        font-size: 0.9rem;
        font-weight: 600;
    }}

    .mini-label {{
        color: {MUTED};
        font-size: 0.88rem;
        margin-bottom: 0.25rem;
    }}

    .mini-value {{
        color: {TEXT};
        font-size: 1.05rem;
        font-weight: 700;
    }}

    .safe-text {{
        font-size: 0.95rem;
        line-height: 1.7;
        color: {TEXT};
    }}

    .warning-box {{
        background: {WARNING_BG};
        color: #9A3412;
        border-radius: 18px;
        padding: 0.9rem 1rem;
        border: 1px solid rgba(180, 83, 9, 0.18);
        margin-top: 0.8rem;
    }}

    .alert-card {{
        background: linear-gradient(180deg, #FFFBEB 0%, #FFF7ED 100%);
        color: #7C2D12;
        border-radius: 18px;
        padding: 1rem 1.1rem;
        border: 1px solid {WARNING_BORDER};
        margin-top: 0.75rem;
        font-size: 0.98rem;
        line-height: 1.6;
        font-weight: 600;
    }}

    .mobile-card {{
        background: linear-gradient(180deg, #ECFEFF 0%, #F8FAFC 100%);
        color: {TEXT};
        border-radius: 18px;
        padding: 1rem 1.1rem;
        border: 1px solid rgba(15, 118, 110, 0.18);
        margin-top: 0.75rem;
    }}

    .mobile-url {{
        display: inline-block;
        margin-top: 0.55rem;
        padding: 0.55rem 0.75rem;
        border-radius: 12px;
        background: rgba(15, 23, 42, 0.06);
        color: {ACCENT_DARK};
        font-weight: 700;
        word-break: break-all;
    }}

    div[data-testid="stFileUploader"] section {{
        border-radius: 20px;
        border: 2px dashed rgba(15, 118, 110, 0.35);
        background: rgba(255,255,255,0.75);
        padding: 1rem;
    }}

    .stTextArea textarea {{
        min-height: 180px;
        border-radius: 16px;
    }}

    .stButton > button,
    .stDownloadButton > button {{
        width: 100%;
        border-radius: 16px;
        border: none;
        background: linear-gradient(135deg, {ACCENT} 0%, {ACCENT_DARK} 100%);
        color: white;
        font-weight: 700;
        min-height: 3rem;
    }}

    @media (max-width: 900px) {{
        .step-grid {{
            grid-template-columns: 1fr;
        }}

        .block-container {{
            padding-left: 0.8rem;
            padding-right: 0.8rem;
        }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


def get_groq_client():
    api_key = os.getenv("GROQ_API_KEY") or st.secrets.get("GROQ_API_KEY")
    if not api_key:
        return None
    return Groq(api_key=api_key)


def get_local_ip():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("8.8.8.8", 80))
        return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        sock.close()


def get_mobile_access_url():
    port = os.getenv("STREAMLIT_SERVER_PORT", "8501")
    return f"http://{get_local_ip()}:{port}"


def configure_tesseract():
    configured_path = os.getenv("TESSERACT_CMD")
    path_tesseract = shutil.which("tesseract")
    default_windows_path = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")

    if configured_path:
        pytesseract.pytesseract.tesseract_cmd = configured_path
    elif path_tesseract:
        pytesseract.pytesseract.tesseract_cmd = path_tesseract
    elif default_windows_path.exists():
        pytesseract.pytesseract.tesseract_cmd = str(default_windows_path)


def is_tesseract_available():
    configured_cmd = getattr(pytesseract.pytesseract, "tesseract_cmd", "")
    if configured_cmd and Path(configured_cmd).exists():
        return True
    return shutil.which("tesseract") is not None


def extract_text_from_upload(uploaded_file):
    if uploaded_file is None:
        return ""

    if uploaded_file.type == "application/pdf":
        pages = []
        with pdfplumber.open(uploaded_file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text() or ""
                if page_text.strip():
                    pages.append(page_text.strip())
        return "\n\n".join(pages).strip()

    image = Image.open(uploaded_file)
    if not is_tesseract_available():
        raise RuntimeError(
            "Image OCR is not available on this system yet. Install Tesseract locally or deploy with the `packages.txt` file."
        )
    ocr_text = pytesseract.image_to_string(image)
    return clean_text(ocr_text)


def build_prompt(text):
    return f"""
You are a careful medical prescription explainer.

Read the prescription text below and convert it into simple, patient-friendly information.

PRESCRIPTION:
\"\"\"{text}\"\"\"

Return only valid JSON in exactly this structure:
{{
  "explanation": "Short simple explanation of what the prescription is for",
  "summary": "One line summary for the patient",
  "medicines": [
    {{
      "name": "Medicine name",
      "dosage": "How much to take",
      "timing": "When to take it",
      "days": "How many days"
    }}
  ],
  "side_effects": ["2 or 3 likely side effects in plain language"],
  "checklist": ["follow-up actions or safety reminders"],
  "alerts": ["important warnings or unclear parts to verify with a doctor"]
}}

Rules:
- Fill unknown medicine fields with "As prescribed" instead of leaving blanks.
- Keep language simple and easy for non-medical users.
- If handwriting or text is unclear, mention that in alerts.
- Do not add markdown.
- Output JSON only.
""".strip()


def analyze_prescription(client, text):
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": build_prompt(text)}],
    )
    ai_output = response.choices[0].message.content or ""
    match = re.search(r"\{.*\}", ai_output, re.DOTALL)
    if not match:
        raise ValueError("AI response did not contain valid JSON.")
    return json.loads(match.group(0))


def clean_text(value):
    if not value:
        return ""

    cleaned = str(value)
    cleaned = re.sub(r"\(cid:\d+\)", " ", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\bcid:\d+\b", " ", cleaned, flags=re.IGNORECASE)
    cleaned = cleaned.replace("•", " ")
    cleaned = re.sub(r"[ \t]+", " ", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def clean_list(items):
    cleaned_items = []
    for item in items or []:
        cleaned_item = clean_text(item)
        if cleaned_item:
            cleaned_items.append(cleaned_item)
    return cleaned_items


def normalize_medicines(data):
    medicines = data.get("medicines") or []
    if not medicines:
        medicines = [
            {
                "name": "Not clearly detected",
                "dosage": "As prescribed",
                "timing": "Follow your doctor's instructions",
                "days": "Confirm with doctor or pharmacist",
            }
        ]

    normalized = []
    for item in medicines:
        normalized.append(
            {
                "Medicine": clean_text(item.get("name", "Unknown")),
                "Dosage": clean_text(item.get("dosage", "As prescribed")),
                "Timing": clean_text(item.get("timing", "As prescribed")),
                "Days": clean_text(item.get("days", "As prescribed")),
            }
        )

    return pd.DataFrame(normalized)


def render_list(title, items, empty_text):
    safe_title = html.escape(str(title))
    st.markdown(f'<div class="list-card"><div class="report-header">{safe_title}</div>', unsafe_allow_html=True)
    if items:
        bullet_items = "".join(f"<li>{html.escape(str(item))}</li>" for item in items)
        st.markdown(f"<ul>{bullet_items}</ul></div>", unsafe_allow_html=True)
    else:
        st.markdown(
            f'<div class="report-body">{html.escape(str(empty_text))}</div></div>',
            unsafe_allow_html=True,
        )


def render_summary_banner(summary_text):
    safe_summary = html.escape(str(summary_text))
    st.markdown(
        f"""
        <div class="summary-banner">
            <strong>Patient Summary</strong>
            <span>{safe_summary}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_stat_card(label, value):
    safe_label = html.escape(str(label))
    safe_value = html.escape(str(value))
    st.markdown(
        f"""
        <div class="stat-card">
            <div class="stat-label">{safe_label}</div>
            <div class="stat-value">{safe_value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_report_card(title, body):
    safe_title = html.escape(str(title))
    safe_body = html.escape(str(body))
    st.markdown(
        f"""
        <div class="report-card">
            <div class="report-header">{safe_title}</div>
            <div class="report-body">{safe_body}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_source_card(title, body):
    safe_title = html.escape(str(title))
    safe_body = html.escape(str(body))
    st.markdown(
        f"""
        <div class="source-card">
            <div class="report-header">{safe_title}</div>
            <div class="source-text">{safe_body}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_alerts(alerts):
    cleaned_alerts = clean_list(alerts)
    if not cleaned_alerts:
        return

    st.markdown("### Safety Alerts")
    for alert in cleaned_alerts:
        st.markdown(f'<div class="alert-card">{html.escape(str(alert))}</div>', unsafe_allow_html=True)


configure_tesseract()


st.markdown(
    """
    <div class="hero-card">
        <div class="eyebrow">Simple prescription help</div>
        <h1 class="hero-title">MedBuddy makes prescriptions easier to understand.</h1>
        <p class="hero-text">
            Upload a prescription photo or PDF, or paste the text manually. MedBuddy turns it into a clearer medicine plan,
            a short summary, common side effects, and a simple checklist that works well on desktop and mobile.
        </p>
        <div class="pill-row">
            <div class="pill">Mobile-friendly layout</div>
            <div class="pill">PDF + image support</div>
            <div class="pill">Simple medicine schedule</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="section-card">
        <div class="section-title">How it works</div>
        <p class="section-subtitle">A clear 3-step flow so patients can use it quickly, even on a phone.</p>
        <div class="step-grid">
            <div class="step-item">
                <div class="step-number">1</div>
                <strong>Add the prescription</strong>
                <span>Upload a PDF, a prescription image, or paste the text directly.</span>
            </div>
            <div class="step-item">
                <div class="step-number">2</div>
                <strong>Analyze safely</strong>
                <span>MedBuddy extracts the content and organizes the medicine instructions.</span>
            </div>
            <div class="step-item">
                <div class="step-number">3</div>
                <strong>Read the simple plan</strong>
                <span>Review dosage, timing, checklist items, and warnings in a cleaner format.</span>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

left_col, right_col = st.columns([1.15, 0.85], gap="large")

with left_col:
    st.markdown(
        """
        <div class="section-card">
            <div class="section-title">Prescription Input</div>
            <p class="section-subtitle">Choose one method. Manual text is helpful when the prescription photo is blurry.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    uploaded_file = st.file_uploader(
        "Upload prescription",
        type=["pdf", "png", "jpg", "jpeg"],
        help="Supported: PDF, PNG, JPG, JPEG",
    )
    manual_text = st.text_area(
        "Or paste prescription text",
        placeholder="Example: Tab Paracetamol 650 mg twice daily after food for 5 days...",
    )

    input_text = manual_text.strip() if manual_text.strip() else extract_text_from_upload(uploaded_file)

    analyze_clicked = st.button("Analyze Prescription")

with right_col:
    mobile_url = get_mobile_access_url()

    st.markdown(
        """
        <div class="tip-card">
            <div class="section-title">Patient-first design</div>
            <p class="section-subtitle">This version is tuned for faster reading, larger touch targets, and less visual clutter on mobile.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="mobile-card">
            <div class="section-title">Open On Your Phone</div>
            <div class="safe-text">
                Make sure your phone and laptop are on the same Wi-Fi, then open this address in your phone browser.
            </div>
            <div class="mobile-url">{html.escape(mobile_url)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="tip-card">
            <div class="section-title">Use It From Anywhere</div>
            <p class="section-subtitle">
                Same Wi-Fi works with the local URL above. Different networks need public deployment on a host like Streamlit Community Cloud, Render, or Railway.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="tip-card">
            <div class="mini-label">Best results</div>
            <div class="safe-text">
                Use a clear photo with good lighting. If the doctor's handwriting is hard to read,
                paste the medicine text manually and MedBuddy will organize it more reliably.
            </div>
        </div>
        <div class="warning-box">
            MedBuddy is for guidance only. Patients should still confirm unclear instructions with a doctor or pharmacist.
        </div>
        """,
        unsafe_allow_html=True,
    )


if analyze_clicked:
    if not input_text:
        st.error("Please upload a prescription or paste the prescription text before analyzing.")
    else:
        client = get_groq_client()
        if client is None:
            st.error("Missing `GROQ_API_KEY`. Add it to your environment before running MedBuddy.")
        else:
            with st.spinner("Analyzing your prescription and preparing a simpler view..."):
                try:
                    data = analyze_prescription(client, input_text)
                    df = normalize_medicines(data)
                    csv_buffer = StringIO()
                    df.to_csv(csv_buffer, index=False)
                    csv_content = csv_buffer.getvalue()

                    st.markdown(
                        """
                        <div class="result-card result-shell">
                            <div class="section-title">Results</div>
                            <p class="section-subtitle">A cleaner prescription report designed to be easier to scan on smaller screens.</p>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    top_a, top_b = st.columns(2, gap="medium")
                    with top_a:
                        render_stat_card("Medicines found", len(df.index))
                    with top_b:
                        render_stat_card("Checklist items", len(clean_list(data.get("checklist", []))))

                    render_summary_banner(clean_text(data.get("summary", "No summary available.")))

                    summary_left, summary_right = st.columns([1.05, 0.95], gap="large")

                    with summary_left:
                        render_source_card("Prescription Text", clean_text(input_text))

                    with summary_right:
                        render_report_card(
                            "Simple Explanation",
                            clean_text(data.get("explanation", "No explanation available.")),
                        )

                    st.markdown('<div class="schedule-wrap">', unsafe_allow_html=True)
                    render_report_card(
                        "Medicine Schedule",
                        "Clear dose, timing, and duration details organized into a simple table.",
                    )
                    st.dataframe(df, use_container_width=True, hide_index=True)
                    st.markdown("</div>", unsafe_allow_html=True)

                    st.download_button(
                        "Download Medicine Schedule (CSV)",
                        data=csv_content,
                        file_name="medbuddy_medicine_schedule.csv",
                        mime="text/csv",
                    )

                    extra_left, extra_right = st.columns(2, gap="large")

                    with extra_left:
                        render_list(
                            "Side Effects",
                            clean_list(data.get("side_effects", [])),
                            "No side effects were identified.",
                        )

                    with extra_right:
                        render_list(
                            "Follow-up Checklist",
                            clean_list(data.get("checklist", [])),
                            "No checklist items were identified.",
                        )

                    render_alerts(data.get("alerts", []))

                except Exception as exc:
                    st.error("MedBuddy could not finish the analysis for this prescription.")
                    st.caption(f"Technical details: {exc}")
