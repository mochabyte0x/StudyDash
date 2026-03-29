"""
StudyDash – Streamlit Dashboard für den Studienfortschritt
==========================================================
Einstiegspunkt: streamlit run app.py

Architektur:
  StreamlitUI  →  DashboardService  →  Studiengang (Domain)          
  StudiengangRepository (JSON-Persistenz)
"""

import sys
from pathlib import Path

# Projektverzeichnis zum Suchpfad hinzufügen
sys.path.insert(0, str(Path(__file__).parent))

import streamlit as st
import pandas as pd

from models import (Studiengang, Semester, Modul,
                    Pruefungsleistung, ModulStatus, PruefungsTyp)
from repository.studiengang_repository import StudiengangRepository
from services.dashboard_service import DashboardService

# ── Konfiguration ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="StudyDash",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

REPO    = StudiengangRepository(Path("data/studiengang.json"))
SERVICE = DashboardService()

# ── Hilfsfunktionen ───────────────────────────────────────────────────────────

def load_studiengang() -> Studiengang:
    """Lädt den Studiengang aus dem Repository (mit Caching)."""
    return REPO.load()


def fmt_grade(g) -> str:
    """Formatiert eine Note für die Anzeige."""
    return f"{g:.1f}" if isinstance(g, float) else str(g)


def grade_color(g) -> str:
    """Gibt eine Ampelfarbe für eine Note zurück."""
    if not isinstance(g, float):
        return "gray"
    if g <= 1.5:
        return "green"
    if g <= 2.5:
        return "blue"
    if g <= 3.5:
        return "orange"
    return "red"


# ── Sidebar Navigation ────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("## 🎓 StudyDash")
    sg = load_studiengang()
    st.caption(sg.name)
    st.divider()

    page = st.radio(
        "Navigation",
        ["📊 Übersicht", "📚 Module", "🎯 Ziele", "➕ Eintragen"],
        label_visibility="collapsed",
    )
    st.divider()
    st.caption("IU DLBDSOOFPP01_D")
    st.caption("Arthur Minasyan · 9229135")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: Übersicht
# ══════════════════════════════════════════════════════════════════════════════

if page == "📊 Übersicht":
    st.title("Dashboard – Studienfortschritt")
    st.caption(f"{sg.name}  |  Aktuelles Semester: {len(sg.semester)}")
    st.divider()

    kpis = SERVICE.get_kpis(sg)

    # ── KPI Kacheln ───────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    gpa_val  = fmt_grade(kpis["gpa"]) if kpis["gpa"] else "—"
    gpa_delta = None
    if kpis["gpa"]:
        diff = round(kpis["gpa"] - kpis["target_gpa"], 2)
        gpa_delta = f"{diff:+.2f} vs. Ziel {kpis['target_gpa']:.1f}"

    c1.metric("GPA (Ø)",       gpa_val,
              gpa_delta, delta_color="inverse")
    c2.metric("ECTS bestanden",
              f"{kpis['completed_ects']} / {kpis['target_ects']}")
    c3.metric("Fortschritt",   f"{kpis['progress_pct']:.1f} %")
    c4.metric("Verbleibend",
              f"{kpis['remaining_semester']} Sem.",
              f"von {kpis['total_semester']} gesamt")

    st.divider()

    # ── Fortschrittsbalken ────────────────────────────────────────────────────
    st.subheader("ECTS-Fortschritt")
    pct = kpis["progress_pct"] / 100
    st.progress(pct,
                text=(f"{kpis['completed_ects']} von {kpis['target_ects']} "
                      f"ECTS bestanden ({kpis['progress_pct']:.1f} %)"))

    # GPA-Ziel-Anzeige
    if kpis["gpa"]:
        gap = kpis["gpa"] - kpis["target_gpa"]
        if gap <= 0:
            st.success(f"✅ GPA-Ziel erreicht! Ø {kpis['gpa']:.2f} "
                       f"≤ Ziel {kpis['target_gpa']:.1f}")
        else:
            st.warning(f"⚠️ GPA {kpis['gpa']:.2f} — "
                       f"{gap:.2f} Punkte über Ziel {kpis['target_gpa']:.1f}")

    st.divider()

    # ── Notentrend ────────────────────────────────────────────────────────────
    col_left, col_right = st.columns([1.6, 1])

    with col_left:
        st.subheader("Notenentwicklung je Semester")
        trend = SERVICE.get_grade_trend(sg)
        if trend:
            df_trend = pd.DataFrame(trend).set_index("semester")
            st.bar_chart(df_trend["avg_grade"],
                         color="#2980b9", use_container_width=True)
            st.caption("Ø Note pro Semester (gewichtet nach ECTS)")
        else:
            st.info("Noch keine benoteten Prüfungen vorhanden.")

    with col_right:
        st.subheader("ECTS je Semester")
        ects_data = SERVICE.get_ects_per_semester(sg)
        if ects_data:
            df_ects = pd.DataFrame(ects_data).set_index("semester")
            st.bar_chart(df_ects[["gesamt", "bestanden"]],
                         use_container_width=True)
        else:
            st.info("Keine Semesterdaten vorhanden.")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: Module
# ══════════════════════════════════════════════════════════════════════════════

elif page == "📚 Module":
    st.title("Module & Prüfungsleistungen")
    st.divider()

    rows = SERVICE.get_module_table(sg)
    if not rows:
        st.info("Keine Module vorhanden.")
    else:
        df = pd.DataFrame(rows)

        # Farbkodierung Status
        def style_status(val):
            colors = {
                "bestanden":       "background-color: #d5f5e3; color: black",
                "nicht_bestanden": "background-color: #fadbd8; color: black",
                "ausstehend":      "background-color: #f0f0f0; color: black",
            }
            return colors.get(val, "")

        df["Note"] = df["Note"].astype(str)
        styled = df.style.map(style_status, subset=["Status"])
        st.dataframe(styled, use_container_width=True, hide_index=True)

        # Zusammenfassung
        st.divider()
        col1, col2, col3 = st.columns(3)
        total   = len(rows)
        passed  = sum(1 for r in rows if r["Status"] == "bestanden")
        pending = sum(1 for r in rows if r["Status"] == "ausstehend")
        col1.metric("Module gesamt",   total)
        col2.metric("Bestanden",       passed)
        col3.metric("Ausstehend",      pending)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: Ziele
# ══════════════════════════════════════════════════════════════════════════════

elif page == "🎯 Ziele":
    st.title("Studienziele")
    st.divider()

    kpis = SERVICE.get_kpis(sg)

    st.subheader("Ziel 1: Studium in 3 Jahren abschließen")
    target_sem = sg.target_duration_years * 2
    done_sem   = kpis["done_semester"]
    rem_sem    = kpis["remaining_semester"]

    col1, col2 = st.columns(2)
    col1.metric("Absolvierte Semester", f"{done_sem} / {target_sem}")
    col2.metric("Verbleibende Semester", rem_sem)
    pct_sem = done_sem / target_sem if target_sem > 0 else 0
    st.progress(pct_sem,
                text=f"{done_sem} von {target_sem} Semestern abgeschlossen")

    st.divider()
    st.subheader("Ziel 2: Notendurchschnitt ≤ 2,0")
    if kpis["gpa"]:
        col1, col2 = st.columns(2)
        col1.metric("Aktueller GPA", f"{kpis['gpa']:.2f}",
                    delta=f"{kpis['gpa'] - kpis['target_gpa']:+.2f}",
                    delta_color="inverse")
        col2.metric("Ziel-GPA", f"{kpis['target_gpa']:.1f}")
        if kpis["gpa"] <= kpis["target_gpa"]:
            st.success("✅ Ziel aktuell erreicht!")
        else:
            st.error(f"❌ GPA {kpis['gpa']:.2f} liegt über dem Ziel.")
    else:
        st.info("Noch keine Noten vorhanden.")

    st.divider()
    st.subheader("Ziel 3: Laufender Fortschritt")
    st.metric("ECTS bestanden",
              f"{kpis['completed_ects']} / {kpis['target_ects']}",
              f"{kpis['progress_pct']:.1f} %")
    st.progress(kpis["progress_pct"] / 100)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: Eintragen
# ══════════════════════════════════════════════════════════════════════════════

elif page == "➕ Eintragen":
    st.title("Note eintragen")
    st.caption("Trage eine neue Prüfungsleistung für ein austehendes Modul ein.")
    st.divider()

    # Alle ausstehenden Module sammeln
    pending = []
    for sem in sg.semester:
        for mod in sem.module:
            if mod.status == ModulStatus.AUSSTEHEND:
                pending.append((sem, mod))

    if not pending:
        st.success("Alle Module sind bereits abgeschlossen! 🎉")
    else:
        labels = [f"Sem. {s.number} – {m.name}" for s, m in pending]
        choice = st.selectbox("Modul auswählen", labels)
        idx    = labels.index(choice)
        sel_sem, sel_mod = pending[idx]

        col1, col2 = st.columns(2)
        with col1:
            grade = st.number_input(
                "Note (1.0 – 5.0)", min_value=1.0, max_value=5.0,
                step=0.1, value=2.0, format="%.1f")
        with col2:
            ptype_label = st.selectbox(
                "Prüfungstyp",
                [p.value for p in PruefungsTyp])

        if st.button("💾 Note speichern", type="primary"):
            pl = Pruefungsleistung(
                ptype=PruefungsTyp(ptype_label),
                grade=grade)
            sel_mod.set_pruefungsleistung(pl)
            REPO.save(sg)
            status = "✅ Bestanden" if pl.passed else "❌ Nicht bestanden"
            st.success(f"Note {grade:.1f} für '{sel_mod.name}' gespeichert! {status}")
            st.rerun()
