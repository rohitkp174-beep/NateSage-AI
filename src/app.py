from pathlib import Path
import sys
import csv
from datetime import datetime

import pandas as pd
import streamlit as st


# ============================================================
# PATH SETUP
# ============================================================

ROOT_DIR = Path(__file__).resolve().parents[1]

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


# ============================================================
# BACKEND
# ============================================================

try:
    from src.checker import run_rule_checker
    from src.engine import build_diagnosis

    BACKEND_READY = True
    BACKEND_ERROR = ""

except Exception as exc:
    BACKEND_READY = False
    BACKEND_ERROR = str(exc)


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="NetSage AI",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# CSS ONLY
# IMPORTANT:
# NO HTML UI IS USED ANYWHERE BELOW.
# ============================================================

st.markdown(
    """
<style>

/* ---------- STREAMLIT HEADER ---------- */

header[data-testid="stHeader"] {
    display: none !important;
}

[data-testid="stToolbar"] {
    display: none !important;
}

[data-testid="stDecoration"] {
    display: none !important;
}

[data-testid="stStatusWidget"] {
    display: none !important;
}


/* ---------- PAGE ---------- */

.stApp {
    background:
        radial-gradient(
            circle at 85% 5%,
            rgba(0, 174, 239, 0.10),
            transparent 28%
        ),
        radial-gradient(
            circle at 10% 90%,
            rgba(0, 114, 188, 0.08),
            transparent 30%
        ),
        #020812;
}


/* ---------- ANIMATED GRID ---------- */

[data-testid="stAppViewContainer"] {
    background-image:
        linear-gradient(
            rgba(0, 174, 239, 0.025) 1px,
            transparent 1px
        ),
        linear-gradient(
            90deg,
            rgba(0, 174, 239, 0.025) 1px,
            transparent 1px
        );

    background-size: 48px 48px;

    animation: gridMove 20s linear infinite;
}

@keyframes gridMove {
    from {
        background-position: 0 0;
    }

    to {
        background-position: 48px 48px;
    }
}


/* ---------- MAIN CONTAINER ---------- */

.block-container {
    padding-top: 1.2rem !important;
    padding-bottom: 4rem !important;
    max-width: 1450px !important;
}


/* ---------- SIDEBAR ---------- */

section[data-testid="stSidebar"] {
    background:
        linear-gradient(
            180deg,
            #061321,
            #020a13
        ) !important;

    border-right:
        1px solid rgba(0, 174, 239, 0.20);
}


/* ---------- SELECTBOX ---------- */

div[data-baseweb="select"] > div {
    background: #07111c !important;
    border: 1px solid rgba(0, 174, 239, 0.25) !important;
    border-radius: 12px !important;
}


/* ---------- TEXT AREA ---------- */

textarea {
    background: #07111c !important;
    color: #f4f9ff !important;
    border: 1px solid rgba(0, 174, 239, 0.25) !important;
}


/* ---------- BUTTONS ---------- */

.stButton > button {
    background:
        linear-gradient(
            135deg,
            #0076a8,
            #005b86
        ) !important;

    color: white !important;

    border:
        1px solid rgba(0, 174, 239, 0.35) !important;

    border-radius: 12px !important;

    font-weight: 700 !important;

    min-height: 45px !important;

    transition:
        all 0.20s ease !important;
}

.stButton > button:hover {
    transform: translateY(-2px);

    box-shadow:
        0 10px 30px rgba(0, 174, 239, 0.20) !important;
}


/* ---------- METRICS ---------- */

[data-testid="stMetric"] {
    background:
        linear-gradient(
            145deg,
            rgba(7, 29, 49, 0.90),
            rgba(3, 14, 25, 0.90)
        );

    border:
        1px solid rgba(0, 174, 239, 0.17);

    border-radius: 16px;

    padding: 1rem;
}


/* ---------- CODE ---------- */

[data-testid="stCodeBlock"] {
    border:
        1px solid rgba(0, 174, 239, 0.22);

    border-radius: 14px;
}


/* ---------- DIVIDERS ---------- */

hr {
    border-color:
        rgba(0, 174, 239, 0.18) !important;
}


/* ---------- INFO / SUCCESS / WARNING ---------- */

div[data-testid="stAlert"] {
    border-radius: 14px !important;
}


/* ---------- HEADINGS ---------- */

h1, h2, h3 {
    letter-spacing: -0.02em;
}


/* ---------- SIDEBAR TEXT ---------- */

section[data-testid="stSidebar"] p {
    color: #c5d5e3;
}


/* ---------- FOOTER ---------- */

.footer-text {
    text-align: center;
    color: #60778b;
    font-size: 0.78rem;
    padding-top: 2rem;
}

</style>
""",
    unsafe_allow_html=True,
)


# ============================================================
# DATA FILES
# ============================================================

DATA_FILE = ROOT_DIR / "data" / "project_cases.csv"
LOG_FILE = ROOT_DIR / "logs" / "audit_log.csv"


# ============================================================
# LOAD DATA
# ============================================================

if not DATA_FILE.exists():

    st.error(
        f"Dataset not found:\n{DATA_FILE}"
    )

    st.stop()


try:

    df = pd.read_csv(DATA_FILE)

except Exception as exc:

    st.error(
        f"Could not read project_cases.csv: {exc}"
    )

    st.stop()


if df.empty:

    st.error("project_cases.csv contains no cases.")

    st.stop()


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def safe_value(value, fallback="Not available"):

    if value is None:
        return fallback

    try:

        if pd.isna(value):
            return fallback

    except Exception:
        pass

    return str(value)


def save_audit(
    case_id,
    diagnosis,
    decision,
    reviewer_comment,
):

    LOG_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    file_exists = LOG_FILE.exists()

    with open(
        LOG_FILE,
        "a",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.writer(file)

        if not file_exists:

            writer.writerow(
                [
                    "timestamp",
                    "case_id",
                    "ai_root_cause",
                    "decision",
                    "reviewer_comment",
                ]
            )

        writer.writerow(
            [
                datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),
                case_id,
                safe_value(
                    diagnosis.get(
                        "root_cause",
                        "Unknown",
                    )
                ),
                decision,
                reviewer_comment,
            ]
        )


def get_confidence(value):

    try:

        number = float(value)

        if number <= 1:
            return f"{number * 100:.0f}%"

        return f"{number:.0f}%"

    except Exception:

        return safe_value(value)


def normalize_diagnosis(diagnosis, case):

    if not isinstance(diagnosis, dict):
        diagnosis = {}

    diagnosis.setdefault(
        "root_cause",
        "Unable to determine root cause.",
    )

    diagnosis.setdefault(
        "osi_layer",
        case.get(
            "osi_layer",
            "Unknown",
        ),
    )

    diagnosis.setdefault(
        "confidence",
        0,
    )

    diagnosis.setdefault(
        "severity",
        case.get(
            "severity",
            "Unknown",
        ),
    )

    diagnosis.setdefault(
        "evidence",
        [],
    )

    diagnosis.setdefault(
        "next_command",
        "No command available.",
    )

    diagnosis.setdefault(
        "fix_steps",
        [],
    )

    diagnosis.setdefault(
        "source",
        "NetSage AI",
    )

    return diagnosis


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        "# ◈ NETWORK CASE"
    )

    st.caption(
        "Cisco diagnostic case selection"
    )

    case_ids = (
        df["case_id"]
        .astype(str)
        .tolist()
    )

    selected_case_id = st.selectbox(
        "Select Network Case",
        case_ids,
    )

    selected_rows = df[
        df["case_id"].astype(str)
        == selected_case_id
    ]

    if selected_rows.empty:

        st.error(
            "Selected case not found."
        )

        st.stop()

    case = (
        selected_rows
        .iloc[0]
        .to_dict()
    )

    st.divider()

    st.markdown(
        "## ◇ CASE PROFILE"
    )

    st.info(
        f"**Concept**\n\n"
        f"{safe_value(case.get('concept_tag'))}"
    )

    st.info(
        f"**OSI Layer**\n\n"
        f"{safe_value(case.get('osi_layer'))}"
    )

    severity_text = safe_value(
        case.get("severity")
    )

    if severity_text.lower() == "high":

        st.error(
            f"**Severity**\n\n"
            f"🔴 {severity_text}"
        )

    elif severity_text.lower() == "medium":

        st.warning(
            f"**Severity**\n\n"
            f"🟡 {severity_text}"
        )

    else:

        st.success(
            f"**Severity**\n\n"
            f"🟢 {severity_text}"
        )

    st.divider()

    st.markdown(
        "### ◉ HUMAN CONTROL"
    )

    st.caption(
        "AI recommendations are advisory. "
        "A human reviewer must approve "
        "any recommended network change."
    )


# ============================================================
# MAIN HERO
# ============================================================

st.markdown(
    "# 🌐 NetSage AI"
)

st.subheader(
    "Cisco Network Troubleshooting & "
    "AI Diagnostic Workspace"
)

st.caption(
    "Evidence-Based Diagnostics  •  "
    "AI-Assisted Analysis  •  "
    "Human-in-the-Loop"
)

st.success(
    "🟢  Network Diagnostic Engine Online"
)


st.divider()


# ============================================================
# CASE OVERVIEW
# ============================================================

st.header(
    "⌬ Case Overview"
)

st.caption(
    "Network incident information collected "
    "from the case dataset."
)


overview_left, overview_right = st.columns(
    2,
    gap="large",
)


with overview_left:

    st.markdown(
        "### 💡 Problem / Symptom"
    )

    st.caption(
        "REPORTED NETWORK ISSUE"
    )

    st.info(
        safe_value(
            case.get("symptom")
        )
    )


with overview_right:

    st.markdown(
        "### 🗺️ Network Topology"
    )

    st.caption(
        "NETWORK ENVIRONMENT"
    )

    st.info(
        safe_value(
            case.get("topology_note")
        )
    )


# ============================================================
# NETWORK EVIDENCE
# ============================================================

st.header(
    "⌕ Network Evidence"
)

st.caption(
    "Cisco IOS show-command output supplied "
    "to the diagnostic engine."
)


show_output = safe_value(
    case.get("show_outputs"),
    "No command output supplied.",
)


st.code(
    show_output,
    language="text",
)


# ============================================================
# ANALYZE
# ============================================================

st.write("")

analyze_clicked = st.button(
    "🔎  ANALYZE NETWORK CASE",
    type="primary",
)


# ============================================================
# ANALYSIS
# ============================================================

if analyze_clicked:

    if not BACKEND_READY:

        st.error(
            "Diagnostic backend could not be loaded."
        )

        st.code(
            BACKEND_ERROR,
            language="text",
        )

        st.stop()


    # ========================================================
    # RULE CHECKER
    # ========================================================

    st.header(
        "✓ Rule Checker"
    )

    with st.spinner(
        "Running deterministic network checks..."
    ):

        try:

            rule_result = run_rule_checker(
                case
            )

        except Exception as exc:

            st.error(
                f"Rule checker failed: {exc}"
            )

            st.stop()


    rule_status = safe_value(
        rule_result.get(
            "status"
        ),
        "UNKNOWN",
    )


    if rule_status == "ERRORS_DETECTED":

        st.error(
            "Network configuration issue detected."
        )

        rule_issue = safe_value(
            rule_result.get(
                "issue",
                "A network configuration problem was detected.",
            )
        )

        rule_severity = safe_value(
            rule_result.get(
                "severity",
                case.get(
                    "severity",
                    "Unknown",
                ),
            )
        )

        rule_evidence = safe_value(
            rule_result.get(
                "evidence",
                "Administrative or configuration issue detected.",
            )
        )

        st.markdown(
            f"**Issue:** {rule_issue}"
        )

        st.markdown(
            f"**Severity:** {rule_severity}"
        )

        st.markdown(
            f"**Evidence:** {rule_evidence}"
        )

    else:

        st.success(
            "✓ No deterministic configuration "
            "error was detected."
        )


    # ========================================================
    # AI DIAGNOSIS
    # ========================================================

    st.header(
        "✦ AI Diagnosis"
    )

    st.caption(
        "Evidence-based analysis generated "
        "by the NetSage diagnostic engine."
    )


    with st.spinner(
        "NetSage AI is analyzing network evidence..."
    ):

        try:

            diagnosis = build_diagnosis(
                case,
                rule_result,
            )

        except Exception as exc:

            st.error(
                f"AI diagnostic engine failed: {exc}"
            )

            st.stop()


    diagnosis = normalize_diagnosis(
        diagnosis,
        case,
    )


    # ========================================================
    # METRICS
    # ========================================================

    metric1, metric2, metric3 = st.columns(
        3,
        gap="medium",
    )


    with metric1:

        st.metric(
            "OSI Layer",
            safe_value(
                diagnosis.get(
                    "osi_layer"
                )
            ),
        )


    with metric2:

        st.metric(
            "Confidence",
            get_confidence(
                diagnosis.get(
                    "confidence",
                    0,
                )
            ),
        )


    with metric3:

        st.metric(
            "Severity",
            safe_value(
                diagnosis.get(
                    "severity"
                )
            ).upper(),
        )


    # ========================================================
    # ROOT CAUSE
    # ========================================================

    st.subheader(
        "🎯 Root Cause"
    )

    st.warning(
        safe_value(
            diagnosis.get(
                "root_cause"
            )
        )
    )


    # ========================================================
    # EVIDENCE
    # ========================================================

    st.subheader(
        "⌕ Diagnostic Evidence"
    )


    evidence = diagnosis.get(
        "evidence",
        [],
    )


    if isinstance(
        evidence,
        str,
    ):

        evidence = [
            evidence
        ]


    if evidence:

        for item in evidence:

            st.markdown(
                f"• {safe_value(item)}"
            )

    else:

        st.info(
            "No additional evidence returned."
        )


    # ========================================================
    # NEXT COMMAND
    # ========================================================

    st.subheader(
        "⌘ Next Diagnostic Command"
    )

    st.code(
        safe_value(
            diagnosis.get(
                "next_command"
            )
        ),
        language="cisco",
    )


    # ========================================================
    # RECOMMENDED FIX
    # ========================================================

    st.subheader(
        "⚙ Recommended Fix"
    )

    st.caption(
        "Review every step before making "
        "changes to the Cisco configuration."
    )


    fix_steps = diagnosis.get(
        "fix_steps",
        [],
    )


    if isinstance(
        fix_steps,
        str,
    ):

        fix_steps = [
            fix_steps
        ]


    if fix_steps:

        for index, step in enumerate(
            fix_steps,
            start=1,
        ):

            st.markdown(
                f"**{index}.** {safe_value(step)}"
            )

    else:

        st.info(
            "No fix steps returned."
        )


    # ========================================================
    # HUMAN REVIEW
    # ========================================================

    st.divider()

    st.header(
        "◉ Human Review"
    )

    st.info(
        "Review the evidence and AI recommendation "
        "before accepting any network fix."
    )


    reviewer_comment = st.text_area(
        "Reviewer Comment",
        placeholder=(
            "Enter your review comment..."
        ),
        height=110,
        key=f"comment_{selected_case_id}",
    )


    review_col1, review_col2, review_col3 = st.columns(
        3,
        gap="medium",
    )


    # ========================================================
    # ACCEPT
    # ========================================================

    with review_col1:

        accept_clicked = st.button(
            "✅ ACCEPT",
            use_container_width=True,
            key=f"accept_{selected_case_id}",
        )


    # ========================================================
    # EDIT
    # ========================================================

    with review_col2:

        edit_clicked = st.button(
            "✏️ EDIT",
            use_container_width=True,
            key=f"edit_{selected_case_id}",
        )


    # ========================================================
    # REJECT
    # ========================================================

    with review_col3:

        reject_clicked = st.button(
            "❌ REJECT",
            use_container_width=True,
            key=f"reject_{selected_case_id}",
        )


    # ========================================================
    # ACTIONS
    # ========================================================

    if accept_clicked:

        save_audit(
            selected_case_id,
            diagnosis,
            "Accepted",
            reviewer_comment,
        )

        st.success(
            "✅ Diagnosis accepted and saved "
            "to audit log."
        )


    if edit_clicked:

        st.info(
            "✏️ Review mode: update your comment "
            "and inspect the recommendation before "
            "accepting it."
        )


    if reject_clicked:

        save_audit(
            selected_case_id,
            diagnosis,
            "Rejected",
            reviewer_comment,
        )

        st.warning(
            "❌ Diagnosis rejected and saved "
            "to audit log."
        )


    # ========================================================
    # SOURCE
    # ========================================================

    st.caption(
        "Diagnostic source: "
        + safe_value(
            diagnosis.get(
                "source"
            )
        )
    )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.markdown(
    "<p class='footer-text'>"
    "NetSage AI • Cisco Network Troubleshooting "
    "Workspace • Evidence-Based AI Diagnostics"
    "</p>",
    unsafe_allow_html=True,
)