"""CSS-Theme auf Basis des Neoception AXON Web App Styleguides (v1.0, 2026).
Fuer den Click-Dummy per Google-Fonts-CDN geladen (Raleway) -- fuer die produktive
Umsetzung spaeter auf selbst gehostete Font-Dateien umstellen (DSGVO, s. Konzeptdokument).
"""

import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Raleway:wght@400;500;600;700;800&display=swap');

:root {
    --color-primary: #1C5DB3;
    --color-accent: #00A587;
    --color-text: #1B1D26;
    --color-surface: #EFEFEF;
    --color-white: #FFFFFF;
    --color-rose: #E2B7E4;
    --color-violet: #8D3CC6;
    --color-orange: #F77039;
    --color-error: #D64545;
    --color-caption: #6B6F7E;
    --radius-sm: 6px;
    --radius-md: 8px;
    --radius-lg: 12px;
    --radius-pill: 20px;
}

html, body, [class*="css"] {
    font-family: 'Raleway', -apple-system, 'Segoe UI', sans-serif;
    color: var(--color-text);
}

h1, h2, h3 { font-family: 'Raleway', sans-serif; font-weight: 700; }
h1 { font-size: 2rem !important; font-weight: 800 !important; }
h2 { font-size: 1.5rem !important; }
h3 { font-size: 1.125rem !important; }

/* KPI-Zahlen etwas markanter */
[data-testid="stMetricValue"] {
    font-family: 'Raleway', sans-serif;
    font-weight: 800;
    color: var(--color-primary);
}
[data-testid="stMetricLabel"] {
    font-family: 'Raleway', sans-serif;
    font-weight: 600;
    color: var(--color-caption);
    text-transform: uppercase;
    letter-spacing: 0.5px;
    font-size: 0.72rem !important;
}

/* Karten (Fokus-Opportunities) */
.axon-card {
    background: var(--color-white);
    border-radius: var(--radius-md);
    box-shadow: 0 2px 8px rgba(27,29,38,0.06);
    padding: 16px 18px;
    margin-bottom: 12px;
    border: 1px solid #EAEAEA;
}
.axon-card-header {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    margin-bottom: 6px;
}
.axon-account { font-weight: 700; font-size: 0.95rem; color: var(--color-text); }
.axon-oppname { font-weight: 400; font-size: 0.82rem; color: var(--color-caption); }

/* Badges / Status-Chips */
.axon-badge {
    display: inline-block;
    padding: 3px 12px;
    border-radius: var(--radius-pill);
    font-size: 0.72rem;
    font-weight: 700;
    color: white;
    letter-spacing: 0.2px;
}
.axon-badge-outline {
    display: inline-block;
    padding: 2px 10px;
    border-radius: var(--radius-pill);
    font-size: 0.68rem;
    font-weight: 600;
    border: 1px solid var(--color-rose);
    color: #7A3E7D;
    background: rgba(226,183,228,0.25);
}

/* Mini-Balken je MEDDPICC-Komponente in Karten */
.axon-barwrap { background: var(--color-surface); border-radius: 4px; height: 6px; width: 100%; overflow: hidden; }
.axon-bar { height: 6px; border-radius: 4px; }

.axon-caption { color: var(--color-caption); font-size: 0.78rem; }

/* Alert-Boxen im Stil des Styleguides */
.axon-alert {
    border-radius: var(--radius-sm);
    padding: 10px 14px;
    font-size: 0.85rem;
    margin-bottom: 8px;
}
.axon-alert-warning { background: rgba(247,112,57,0.10); color: #A64E20; border: 1px solid rgba(247,112,57,0.35); }
.axon-alert-info { background: rgba(141,60,198,0.08); color: #6B2E90; border: 1px solid rgba(141,60,198,0.30); }

hr { margin: 8px 0 16px 0; border-color: #EAEAEA; }
</style>
"""

STATUS_COLORS = {
    "Unqualified": "#D64545",
    "At Risk": "#F77039",
    "Progressing / Validating": "#8D3CC6",
    "High Probability": "#00A587",
    "Ohne Scorecard": "#9AA0AC",
}


def inject():
    st.markdown(CSS, unsafe_allow_html=True)
