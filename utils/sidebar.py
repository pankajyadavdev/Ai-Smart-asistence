import streamlit as st
from html import escape

MENU = [
    ("Dashboard", "dashboard"), ("Summary", "description"),
    ("Q&A Assistant", "forum"), ("Interview Prep", "work"),
    ("Aptitude", "psychology"), ("PPT", "slideshow"),
    ("Resume", "badge"), ("History", "history"),
]

def render_sidebar(user):
    with st.sidebar:
        st.markdown('<div class="prep-brand"><span class="prep-logo">P</span><div><strong>Prep<span>AI</span></strong><small>STUDENT PORTAL</small></div></div><div class="prep-label">WORKSPACE</div>', unsafe_allow_html=True)
        if st.session_state.page not in dict(MENU):
            st.session_state.page = "Dashboard"
        for label, icon in MENU:
            if st.button(label, icon=f":material/{icon}:", key=f"prep_nav_{label}", type="primary" if st.session_state.page == label else "secondary", use_container_width=True):
                st.session_state.page = label
                st.rerun()
        name = escape(str(user.get("full_name") or "Student"))
        initial = escape(str(user.get("full_name") or "S")[0].upper())
        st.markdown(f'<div class="prep-profile"><span class="prep-avatar">{initial}</span><div><strong>{name}</strong><small>Student Account</small></div></div>', unsafe_allow_html=True)
        return st.button("Logout", icon=":material/logout:", key="prep_logout", use_container_width=True)
