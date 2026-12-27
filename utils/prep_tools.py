from utils.pdf_loader import extract_pages_from_pdf
import streamlit as st
from utils.rag_pipeline import OLLAMA_URL, MODEL_NAME
import requests

def generate_tool(prompt):
    response = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": prompt, "stream": False}, timeout=120)
    response.raise_for_status()
    return response.json()["response"]
from utils.summarizer import summarize_pdf

def show_tool(page):
    st.header(page)
    outputs = st.session_state.setdefault("prep_outputs", {})
    if page == "Summary":
        if not st.session_state.chunks:
            st.info("Add a PDF using Study material first.")
            return
        if st.button("Generate summary", type="primary"):
            try:
                with st.spinner("Summarizing..."):
                    outputs[page] = summarize_pdf(st.session_state.chunks)
            except Exception:
                st.error("Summary generation failed. Check your existing Ollama configuration.")
    else:
        settings = {
            "Interview Prep": ("Job role or subject", "Generate technical and HR interview questions, model answers and preparation tips."),
            "Aptitude": ("Topic, e.g. percentages or reasoning", "Generate five practice questions with options, answers and step-by-step explanations."),
            "PPT": ("Presentation topic and audience", "Create an eight-slide presentation outline with slide titles, concise bullets and speaker notes."),
            "Resume": ("Skills, education, projects and target role", "Draft an ATS-friendly resume in Markdown using only the supplied facts. Do not invent achievements."),
        }
        label, instruction = settings[page]
        resume_file = None
        if page == "Interview Prep":
            st.caption("Upload a resume PDF or enter your target role, field and company.")
            resume_file = st.file_uploader("Resume PDF (optional)", type=["pdf"], key="interview_resume")
        if page == "Resume":
            st.caption("The blank template replaces current input.")
            if st.button("Use blank resume template"):
                st.session_state["prep_input_Resume"] = "Name:\nContact:\nTarget role:\nEducation:\nSkills:\nExperience:\nProjects:\nCertifications:"
        if page == "PPT":
            instruction += " Format each slide as ## Slide N: title, short bullets, and a Notes: line."
        if page == "Aptitude":
            instruction += " Prioritize commonly tested topics."
        details = st.text_area(label, key=f"prep_input_{page}")
        combined_details = details.strip()
        if resume_file is not None:
            try:
                resume_text = "\n\n".join(p["text"] for p in extract_pages_from_pdf(resume_file))
                if resume_text.strip():
                    combined_details += "\n\nResume:\n" + resume_text
                else:
                    st.warning("No readable text in the resume PDF. Use a text-based PDF or type details.")
            except Exception:
                st.error("Could not read the resume PDF. Please choose a valid PDF.")
        if page == "Aptitude":
            exam = st.text_input("Target exam (optional)", key="aptitude_exam")
            subject = st.selectbox("Subject", ["Math", "Reasoning", "General Studies", "Other"], key="aptitude_subject")
            combined_details = f"Exam: {exam or 'not specified'}\nSubject: {subject}\nTopic: {details}"
            instruction += " Suggest suitable topics and tailor questions to the exam and subject. Do not claim they will appear."

        if st.button("Generate", type="primary", key=f"prep_generate_{page}"):
            if not combined_details.strip():
                st.warning("Enter your details first.")
            else:
                try:
                    with st.spinner("Generating..."):
                        outputs[page] = generate_tool(instruction + "\n\nUser details:\n" + combined_details)
                except Exception:
                    st.error("AI generation failed. Check your existing model connection.")
        st.caption("Review AI-generated content before use.")
    if outputs.get(page):
        st.markdown(outputs[page])
        st.download_button("Download text", outputs[page], file_name=page.lower().replace(" ", "_")+".md", mime="text/markdown", key=f"prep_download_{page}")
        if page == "PPT":
            try:
                data = make_pptx(outputs[page])
                st.download_button("Download PPTX", data, file_name="presentation.pptx", mime="application/vnd.openxmlformats-officedocument.presentationml.presentation")
            except ImportError:
                st.warning("PPTX export requires python-pptx.")
            except Exception:
                st.error("Could not create the PPTX. You can still download the outline as text.")
        if page == "Resume":
            try:
                data = make_docx(outputs[page])
                st.download_button("Download DOCX", data, file_name="resume.docx", mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document")
            except Exception:
                st.error("Could not create the DOCX. You can still download the draft as text.")

def make_docx(content):
    from io import BytesIO
    from docx import Document
    doc = Document()
    for line in content.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("#"):
            level = min(len(line) - len(line.lstrip("#")), 3)
            doc.add_heading(line.lstrip("# ").replace("**", ""), level=level)
        elif line.startswith(("- ", "* ")):
            doc.add_paragraph(line[2:].replace("**", ""), style="List Bullet")
        else:
            doc.add_paragraph(line.replace("**", ""))
    buffer = BytesIO()
    doc.save(buffer)
    return buffer.getvalue()

def make_pptx(content):
    from io import BytesIO
    import re
    from pptx import Presentation
    from pptx.util import Pt
    slides = []
    for raw in content.splitlines():
        line = raw.strip()
        match = re.match(r"^(?:#{1,6}\s*)?(?:\*\*)?Slide\s+\d+\s*[:.\-]?\s*(.*?)(?:\*\*)?$", line, re.I)
        if match:
            slides.append([match.group(1).strip("* ") or "Slide", [], ""])
        elif line and slides:
            line = line.lstrip("-* ").replace("**", "")
            if line.lower().startswith(("notes:", "speaker notes:")):
                slides[-1][2] = line.split(":", 1)[1].strip()
            else:
                slides[-1][1].append(line)
    if not slides:
        lines = [line.strip().lstrip("-* ") for line in content.splitlines() if line.strip()]
        slides = [["Presentation", lines[i:i+5], ""] for i in range(0, len(lines), 5)]
    presentation = Presentation()
    for title, lines, notes in slides:
        for offset in range(0, max(1, len(lines)), 5):
            slide = presentation.slides.add_slide(presentation.slide_layouts[1])
            slide.shapes.title.text = title
            slide.placeholders[1].text = "\n".join(lines[offset:offset+5])
            if notes and offset == 0:
                slide.notes_slide.notes_text_frame.text = notes
    buffer = BytesIO()
    presentation.save(buffer)
    return buffer.getvalue()
