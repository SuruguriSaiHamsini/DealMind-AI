import re
import uuid

import streamlit as st

from backend.dealmind_service import DealMindService, customer_tag


st.set_page_config(
    page_title="DealMind AI",
    page_icon="D",
    layout="wide",
)


@st.cache_resource
def get_dealmind_service():
    return DealMindService()


st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    html, body, [class*="css"] {
        font-family: "Inter", sans-serif;
    }
    [data-testid="stAppViewContainer"] {
        background: #f4f7fb;
    }
    [data-testid="stMainBlockContainer"] {
        max-width: 1180px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }
    [data-testid="stHeader"] {
        background: rgba(0,0,0,0);
    }
    [data-testid="stSidebar"] {
        background: #0b1f3a;
        border-right: 1px solid rgba(255,255,255,.08);
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #eaf5ff !important;
    }
    [data-testid="stSidebar"] [data-testid="stRadioOption"] {
        width: 100%;
        border-radius: 10px;
        padding: 0.55rem 0.7rem;
        margin: 0.18rem 0;
    }
    [data-testid="stSidebar"] [data-testid="stRadioOption"] [data-testid="stMarkdownContainer"] p {
        color: #eaf5ff !important;
        font-size: 0.94rem;
        font-weight: 500;
    }
    [data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] {
        background: #3197d8;
        box-shadow: 0 6px 18px rgba(49,151,216,.24);
    }
    [data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] [data-testid="stMarkdownContainer"] p {
        color: #ffffff !important;
        font-weight: 700;
    }
    [data-testid="stSidebar"] [data-testid="stRadioOption"]:hover {
        background: rgba(159,200,234,.16);
    }
    [data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"]:hover {
        background: #3197d8;
    }
    .brand {
        color: #ffffff;
        font-size: 1.55rem;
        font-weight: 700;
        margin-bottom: .1rem;
    }
    .brand-sub {
        color: #9fc8ea;
        font-size: .82rem;
        line-height: 1.35;
        margin-bottom: 1.5rem;
    }
    [data-testid="stAppViewContainer"] h1,
    [data-testid="stAppViewContainer"] h2,
    [data-testid="stAppViewContainer"] h3 {
        color: #0b1f3a !important;
        letter-spacing: -.02em;
    }
    [data-testid="stAppViewContainer"] p,
    [data-testid="stAppViewContainer"] li,
    [data-testid="stAppViewContainer"] label,
    [data-testid="stCaptionContainer"] {
        color: #24394c;
        font-size: 1rem;
        line-height: 1.55;
    }
    [data-testid="stMetric"] {
        background: white;
        border: 1px solid #dceaf5;
        border-radius: 14px;
        padding: 1.15rem 1.25rem;
        box-shadow: 0 8px 24px rgba(37,78,112,0.08);
    }
    [data-testid="stMetricLabel"] {
        color: #52677a;
        font-weight: 600;
    }
    [data-testid="stMetricValue"] {
        color: #0b1f3a;
        font-weight: 700;
    }
    [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stContainer"] {
        background: #ffffff;
        border: 1px solid #dde8f2;
        border-radius: 14px;
        box-shadow: 0 8px 24px rgba(37,78,112,0.08);
    }
    [data-testid="stNotification"] {
        border-radius: 12px;
        font-weight: 600;
    }
    div[data-testid="stAlert"] {
        border-radius: 12px;
        border-left-width: 4px;
        padding: .85rem 1rem;
    }
    [data-testid="stProgress"] > div > div {
        background: #3197d8;
    }
    [data-testid="stExpander"] details > summary {
        font-weight: 700;
        color: #0b1f3a;
    }
    [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-testid="stDateInput"] input,
    [data-testid="stSelectbox"] div[data-baseweb="select"] {
        border-radius: 10px;
        border-color: #b8cce0;
        color: #24394c;
        background: #fff;
    }
    .stButton > button {
        border-radius: 9px;
        border: 1px solid #3197d8;
        background: #3197d8;
        color: #ffffff;
        font-weight: 700;
        padding: .58rem 1rem;
    }
    .stButton > button:hover {
        background: #247db7;
        border-color: #247db7;
        color: #ffffff;
    }
    [data-testid="stForm"] {
        border: 1px solid #dce8f3;
        border-radius: 16px;
        background: #fff;
        padding: 1.35rem;
        box-shadow: 0 10px 28px rgba(37,78,112,.08);
    }
    [data-testid="stExpander"] {
        border: 1px solid #dce8f3;
        border-radius: 12px;
        background: #fff;
    }
    .dashboard-kicker {
        color: #3197d8;
        font-size: .78rem;
        font-weight: 800;
        letter-spacing: .12em;
        text-transform: uppercase;
        margin-bottom: .35rem;
    }
    .dashboard-title {
        color: #0b1f3a;
        font-size: 2.1rem;
        font-weight: 750;
        letter-spacing: -.035em;
        margin: 0;
    }
    .dashboard-subtitle {
        color: #52677a;
        font-size: 1rem;
        margin-top: .35rem;
    }
    .dashboard-stat {
        background: #fff;
        border: 1px solid #dde8f2;
        border-radius: 16px;
        padding: 1.15rem 1.25rem;
        min-height: 112px;
        box-shadow: 0 10px 28px rgba(37,78,112,.08);
    }
    .dashboard-stat-label {
        color: #52677a;
        font-size: .82rem;
        font-weight: 700;
        margin-top: .35rem;
    }
    .dashboard-stat-value {
        color: #0b1f3a;
        font-size: 1.75rem;
        font-weight: 800;
        line-height: 1.1;
    }
    .dashboard-stat-icon {
        color: #3197d8;
        font-size: 1.15rem;
        background: #eaf5fc;
        border-radius: 10px;
        width: 34px;
        height: 34px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
    }
    .customer-profile-card,
    .dashboard-section-card {
        background: #fff;
        border: 1px solid #dde8f2;
        border-radius: 16px;
        box-shadow: 0 10px 28px rgba(37,78,112,.08);
        padding: 1.25rem;
    }
    .customer-profile-card {
        margin-bottom: .85rem;
    }
    .customer-avatar {
        width: 46px;
        height: 46px;
        border-radius: 12px;
        background: #eaf5fc;
        color: #247db7;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-size: 1.05rem;
        font-weight: 800;
    }
    .customer-name {
        color: #0b1f3a;
        font-size: 1.15rem;
        font-weight: 800;
        margin: 0;
    }
    .customer-summary {
        color: #24394c;
        line-height: 1.5;
        margin: .55rem 0 .25rem;
    }
    .meeting-count {
        color: #52677a;
        font-size: .84rem;
        font-weight: 700;
    }
    .dashboard-section-title {
        color: #0b1f3a;
        font-size: 1.15rem;
        font-weight: 800;
        margin: 0 0 .75rem;
    }
    .page-intro {
        background: #0b1f3a;
        border-radius: 16px;
        padding: 1.45rem 1.65rem;
        margin-bottom: 1.25rem;
        color: #fff;
    }
    .page-intro h1 {
        color: #fff !important;
        margin: 0 0 .25rem 0;
        font-size: 2rem;
    }
    .page-intro p {
        color: #d7ebfa !important;
        margin: 0;
    }
    @media (max-width: 768px) {
        [data-testid="stMainBlockContainer"] { padding-left: 1rem; padding-right: 1rem; }
        .page-intro { padding: 1.15rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

NAVIGATION_PAGES = [
    "Dashboard",
    "Prepare Meeting",
    "Add Meeting Notes",
    "Deal Risk Analysis",
    "About",
]


def clean_fact_text(text):
    if not isinstance(text, str):
        return ""

    cleaned = text.strip()
    cleaned = re.sub(r"\s*\|\s*(When|Involving):.*$", "", cleaned, flags=re.I)
    cleaned = re.sub(r"\s*\|\s*To address.*$", "", cleaned, flags=re.I)
    cleaned = re.sub(r"\s{2,}", " ", cleaned).strip()
    if cleaned and cleaned[-1] not in ".!?":
        cleaned += "."
    return cleaned


def semantic_fact_key(text):
    cleaned = clean_fact_text(text)
    if not cleaned:
        return ""

    normalized = cleaned.casefold()
    normalized = re.sub(r"['’]", "", normalized)
    normalized = re.sub(r"\b(freshmart|greenbasket)s\b", " ", normalized)
    normalized = re.sub(r"\b(freshmart|greenbasket)\b", " ", normalized)
    normalized = re.sub(
        r"\b(the\s+)?(it\s+manager|customer|company|organization)\b",
        " ",
        normalized,
    )
    normalized = re.sub(r"[^a-z0-9\s]", " ", normalized)

    normalized = re.sub(
        r"\b(requested|requires?|needed|needs|demands?|asked for)\b",
        " require ",
        normalized,
    )
    normalized = re.sub(r"\b(role based access)\b", "role based access", normalized)
    normalized = re.sub(
        r"\b(encrypted data storage|data storage encryption)\b",
        " data encryption ",
        normalized,
    )
    normalized = re.sub(r"\bencrypted\b", " encryption ", normalized)
    normalized = re.sub(r"\bregular backups\b", " regular backups ", normalized)

    words = re.findall(r"[a-z0-9]+", normalized)
    stop_words = {
        "a", "an", "and", "for", "of", "the", "to", "with",
    }
    return " ".join(word for word in words if word not in stop_words)


def unique_clean_facts(facts):
    unique = []
    canonical_seen = set()
    for fact in facts or []:
        cleaned = clean_fact_text(fact)
        if not cleaned:
            continue

        canonical = semantic_fact_key(cleaned)
        if canonical and canonical not in canonical_seen:
            canonical_seen.add(canonical)
            unique.append(cleaned)
    return unique


SECURITY_TERMS = (
    r"\b(role[- ]based access|data encryption|encrypted data storage|"
    r"encryption|regular backups|backups|security|compliance|"
    r"soc\s*2|gdpr|iso\s*27001)\b"
)
BUSINESS_TERMS = (
    r"\b(real[- ]time inventory tracking|inventory tracking|inventory "
    r"management|inventory system|system integrations?|integration|erp|"
    r"wms|pos|supplier portal|automation)\b"
)
PAIN_POINT_TERMS = (
    r"\b(frequent stock shortages|stock shortages|stockouts?|delayed "
    r"supplier deliveries|supplier delays|operational inefficiencies|"
    r"inefficient|problem|challenge|pain point)\b"
)


def categorize_facts(facts):
    categories = {
        "business_requirements": [],
        "pain_points": [],
        "security_requirements": [],
    }

    for fact in unique_clean_facts(facts):
        security_match = re.search(SECURITY_TERMS, fact, re.I)
        pain_match = re.search(PAIN_POINT_TERMS, fact, re.I)
        business_match = re.search(BUSINESS_TERMS, fact, re.I)

        if security_match:
            categories["security_requirements"].append(fact)
        if pain_match:
            categories["pain_points"].append(fact)
        if business_match:
            categories["business_requirements"].append(fact)

    return categories


def navigate_to(page_name):
    st.session_state.page = page_name
    st.session_state.navigation_radio = page_name


def safe_exception_diagnostic(exc):
    if exc.__class__.__name__ != "HindsightServiceError":
        return f"{type(exc).__name__}: diagnostic details suppressed."

    detail = str(exc)
    detail = re.sub(
        r"(?i)(authorization|api[_ -]?key|token|secret)[\"']?\s*[:=]\s*[\"']?[^\s,;\"']+",
        r"\1=[REDACTED]",
        detail,
    )
    detail = re.sub(r"(?i)(bearer\s+)[A-Za-z0-9._-]+", r"\1[REDACTED]", detail)
    return detail[:1000]


def severity_indicator(severity):
    severity = str(severity or "Unassessed")
    indicators = {
        "High": "🔴 High",
        "Medium": "🟠 Medium",
        "Low": "🟡 Low",
        "Unassessed": "⚪ Unassessed",
    }
    return indicators.get(severity, "⚪ Unassessed")


with st.sidebar:
    st.markdown('<div class="brand">DealMind AI</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="brand-sub">Your AI Sales Partner That Never Forgets.</div>',
        unsafe_allow_html=True,
    )
    if "navigation_radio" not in st.session_state:
        st.session_state.navigation_radio = st.session_state.page

    page = st.radio(
        "Navigation",
        NAVIGATION_PAGES,
        index=NAVIGATION_PAGES.index(st.session_state.navigation_radio),
        key="navigation_radio",
        label_visibility="collapsed",
    )
    if page != st.session_state.page:
        st.session_state.page = page


def dashboard_page():
    st.markdown(
        """
        <div class="dashboard-kicker">Sales intelligence</div>
        <h1 class="dashboard-title">Customer Dashboard</h1>
        <p class="dashboard-subtitle">Customer intelligence from Hindsight memory records.</p>
        """,
        unsafe_allow_html=True,
    )

    try:
        service = get_dealmind_service()
        overview = service.customer_dashboard()
        except Exception as exc:
        st.error("Customer dashboard data could not be loaded.")
        with st.expander("Diagnostic details", expanded=True):
            st.code(safe_exception_diagnostic(exc), language=None)
        return

    st.write("")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            "<div class='dashboard-stat'><span class='dashboard-stat-icon'>◉</span>"
            f"<div class='dashboard-stat-value'>{overview['total_customers']}</div>"
            "<div class='dashboard-stat-label'>Identifiable customers</div></div>",
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            "<div class='dashboard-stat'><span class='dashboard-stat-icon'>≡</span>"
            f"<div class='dashboard-stat-value'>{overview['total_meeting_notes']}</div>"
            "<div class='dashboard-stat-label'>Verified meeting notes</div></div>",
            unsafe_allow_html=True,
        )
    with col3:
        most_recent = overview["most_recent_meeting"] or "Unavailable"
        st.markdown(
            "<div class='dashboard-stat'><span class='dashboard-stat-icon'>◷</span>"
            f"<div class='dashboard-stat-value'>{most_recent}</div>"
            "<div class='dashboard-stat-label'>Most recent meeting</div></div>",
            unsafe_allow_html=True,
        )
    legacy_count = overview.get("legacy_untagged_documents", 0)
    if legacy_count:
        st.caption(
            f"Legacy untagged documents detected: {legacy_count}. "
            "They are not included in verified customer or meeting totals."
        )

    if not overview["customers"]:
        st.info(
            "No customer records with meeting_note tags and identifiable "
            "customer names are available."
        )
    else:
        st.subheader("Customers")
        for customer in overview["customers"]:
            details = service.customer_details(customer["name"])
            facts = unique_clean_facts(details["facts"])
            overview_text = (
                " ".join(facts[:2]) if facts else "Stored overview unavailable."
            )
            initials = "".join(
                part[:1].upper() for part in customer["name"].split()[:2]
            )
            st.markdown(
                "<div class='customer-profile-card'>"
                "<div style='display:flex;gap:.85rem;align-items:flex-start;'>"
                f"<div class='customer-avatar'>{initials}</div>"
                "<div style='flex:1;'>"
                f"<p class='customer-name'>{customer['name']}</p>"
                f"<p class='customer-summary'>{overview_text[:500]}</p>"
                f"<p class='meeting-count'>≡ {customer['meeting_count']} verified meeting "
                f"{'note' if customer['meeting_count'] == 1 else 'notes'}</p>"
                "</div></div></div>",
                unsafe_allow_html=True,
            )

        customer_names = [customer["name"] for customer in overview["customers"]]
        selected = st.selectbox("View customer details", customer_names)
        details = service.customer_details(selected)
        categorized = categorize_facts(details["facts"])

        st.markdown(
            "<div class='dashboard-section-card'>"
            f"<p class='dashboard-section-title'>{selected} Details</p>",
            unsafe_allow_html=True,
        )

        def render_facts(title, facts):
            st.markdown(f"**{title}**")
            cleaned = unique_clean_facts(facts)
            if cleaned:
                for fact in cleaned:
                    st.markdown(f"- {fact}")
            else:
                st.write("Unavailable")

        render_facts(
            "Business Requirements",
            categorized["business_requirements"],
        )
        render_facts("Pain Points", categorized["pain_points"])
        render_facts(
            "Security Requirements",
            categorized["security_requirements"],
        )

        st.markdown("<p class='dashboard-section-title'>Meeting History</p>", unsafe_allow_html=True)
        if details["meeting_history"]:
            for meeting in details["meeting_history"]:
                with st.container(border=True):
                    st.markdown(
                        f"**Date:** {meeting.get('meeting_date') or 'Unavailable'}"
                    )
                    original_text = meeting.get("original_text")
                    st.markdown("**Original meeting-note content:**")
                    if original_text:
                        st.write(original_text)
                    else:
                        st.write("Unavailable")

            duplicate_count = details.get("duplicate_meeting_count", 0)
            if duplicate_count:
                st.caption(
                    f"{duplicate_count} duplicate meeting submission"
                    f"{'s' if duplicate_count != 1 else ''} detected "
                    "and omitted from this list."
                )
        else:
            st.write("Unavailable")
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<p class='dashboard-section-title'>Quick actions</p>", unsafe_allow_html=True)
    action1, action2, action3 = st.columns(3)
    action1.button(
        "＋  Add Meeting Notes",
        use_container_width=True,
        on_click=navigate_to,
        args=("Add Meeting Notes",),
    )
    action2.button(
        "▤  Prepare Meeting",
        use_container_width=True,
        on_click=navigate_to,
        args=("Prepare Meeting",),
    )
    action3.button(
        "⚠  Deal Risk Analysis",
        use_container_width=True,
        on_click=navigate_to,
        args=("Deal Risk Analysis",),
    )


def prepare_meeting_page():
    st.markdown(
        """
        <div class="page-intro">
            <h1>Prepare Meeting</h1>
            <p>Generate a meeting preparation report from remembered customer history.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    try:
        selector_service = get_dealmind_service()
        selector_overview = selector_service.customer_dashboard()
        verified_customers = sorted(
            {item["name"] for item in selector_overview.get("customers", [])},
            key=str.lower,
        )
    except Exception:
        verified_customers = []

    if verified_customers:
        customer_name = st.selectbox(
            "Customer",
            verified_customers,
            help="Choose a customer with verified Hindsight records.",
        )
    else:
        customer_name = st.text_input(
            "Customer name",
            placeholder="FreshMart",
            help="Enter the customer name stored in your Hindsight memory bank.",
        )

    if st.button("Generate Meeting Brief", type="primary"):
        if not customer_name or not customer_name.strip():
            st.warning("Please enter a customer name.")
        else:
            with st.spinner("Retrieving memories and preparing your brief..."):
                try:
                    service = get_dealmind_service()
                    report = service.prepare_meeting(customer_name)
                except Exception as exc:
                    st.error(
                        "We couldn't generate the meeting brief. "
                        "Please check the service configuration and try again."
                    )
                    st.caption(f"Details: {type(exc).__name__}")
                else:
                    with st.container(border=True):
                        st.markdown(report)


def add_meeting_notes_page():
    st.markdown(
        """
        <div class="page-intro">
            <h1>Add Meeting Notes</h1>
            <p>Save meeting information to the customer's Hindsight memory.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("meeting_notes_form"):
        customer_name = st.text_input("Customer Name", placeholder="FreshMart")
        date_col, _ = st.columns([1, 2])
        with date_col:
            meeting_date = st.date_input("Meeting Date")
        meeting_notes = st.text_area(
            "Meeting Notes",
            placeholder="Enter meeting notes...",
            height=220,
        )
        save_notes = st.form_submit_button("Save Meeting Notes")

    if save_notes:
        if not customer_name or not customer_name.strip():
            st.warning("Please enter a customer name.")
        elif not meeting_notes or not meeting_notes.strip():
            st.warning("Please enter meeting notes.")
        else:
            memory_content = (
                f"Customer: {customer_name.strip()}\n"
                f"Meeting date: {meeting_date.isoformat()}\n"
                f"Meeting notes:\n{meeting_notes.strip()}"
            )
            try:
                service = get_dealmind_service()
                retain_response = service.hindsight.store_memory(
                    service.bank_id,
                    memory_content,
                    tags=[
                        "meeting_note",
                        customer_tag(customer_name.strip()),
                    ],
                    metadata={
                        "record_type": "meeting_note",
                        "customer_name": customer_name.strip(),
                        "meeting_date": meeting_date.isoformat(),
                    },
                    document_id=f"meeting-{uuid.uuid4()}",
                    timestamp=meeting_date.isoformat(),
                    context=f"Meeting notes for {customer_name.strip()}",
                )
            except Exception as exc:
                st.error(
                    "We couldn't save the meeting notes. "
                    "Please check the Hindsight configuration and try again."
                )
                st.caption(f"Details: {type(exc).__name__}")
            else:
                response_data = (
                    retain_response.model_dump(by_alias=True)
                    if callable(getattr(retain_response, "model_dump", None))
                    else {}
                )
                success = getattr(
                    retain_response,
                    "success",
                    response_data.get("success"),
                )
                items_count = getattr(
                    retain_response,
                    "items_count",
                    response_data.get("items_count"),
                )
                st.success(
                    "Meeting notes saved successfully "
                    f"(Hindsight success: {success}; items_count: {items_count})."
                )


def deal_risk_analysis_page():
    st.markdown(
        """
        <div class="page-intro">
            <h1>Deal Risk Analysis</h1>
            <p>Analyze customer-validated memories for risks, gaps and suggested actions.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    try:
        service = get_dealmind_service()
        overview = service.customer_dashboard()
        customer_names = sorted(
            {item["name"] for item in overview.get("customers", [])},
            key=str.lower,
        )
    except Exception as exc:
        st.error("Verified customer data could not be loaded.")
        with st.expander("Diagnostic details"):
            st.code(safe_exception_diagnostic(exc), language=None)
        return

    if not customer_names:
        st.info("No verified customers are currently available.")
        return

    selected_customer = st.selectbox("Customer", customer_names)

    if st.button("Analyze Deal Risk", type="primary"):
        if selected_customer not in customer_names:
            st.warning("Please select a verified customer.")
            return

        with st.spinner("Analyzing customer memories..."):
            try:
                result = service.analyze_deal_risk(selected_customer)
            except Exception as exc:
                st.error("Deal risk analysis could not be completed.")
                with st.expander("Diagnostic details"):
                    st.code(safe_exception_diagnostic(exc), language=None)
                return

        st.subheader("CONFIRMED RISKS")
        confirmed_risks = result.get("confirmed_risks", []) or []
        if confirmed_risks:
            for risk in confirmed_risks:
                with st.container(border=True):
                    st.markdown(
                        f"<div style='color:#0b1f3a;font-weight:700;font-size:1.08rem;'>"
                        f"{risk.get('category', 'Unavailable')}</div>",
                        unsafe_allow_html=True,
                    )
                    st.markdown(risk.get("risk_description", "Unavailable"))
                    st.markdown(
                        f"**Severity:** {severity_indicator(risk.get('severity', 'Unassessed'))}"
                    )
                    evidence = (
                        risk.get("evidence", [])
                        or risk.get("supporting_evidence", [])
                        or []
                    )
                    if evidence:
                        with st.expander("Supporting evidence"):
                            for item in evidence:
                                st.markdown(f"- {item}")
                    else:
                        st.caption("Supporting evidence unavailable.")
        else:
            st.info(
                "No confirmed risks identified in retrieved customer memories."
            )

        st.subheader("POTENTIAL RISKS")
        potential_risks = result.get("potential_risks", []) or []
        if potential_risks:
            for risk in potential_risks:
                with st.container(border=True):
                    st.markdown(
                        "<div style='color:#7a5b00;font-weight:700;'>"
                        "POTENTIAL — NOT CONFIRMED</div>",
                        unsafe_allow_html=True,
                    )
                    st.markdown(
                        f"<div style='color:#0b1f3a;font-weight:700;font-size:1.08rem;'>"
                        f"{risk.get('category', 'Unavailable')}</div>",
                        unsafe_allow_html=True,
                    )
                    st.markdown(risk.get("risk_description", "Unavailable"))
                    st.markdown(f"**Inference:** {risk.get('inference', 'Unavailable')}")
                    st.markdown(
                        f"**Severity:** {severity_indicator(risk.get('severity', 'Unassessed'))}"
                    )
                    evidence = (
                        risk.get("evidence", [])
                        or risk.get("supporting_evidence", [])
                        or []
                    )
                    if evidence:
                        with st.expander("Supporting evidence"):
                            for item in evidence:
                                st.markdown(f"- {item}")
                    else:
                        st.caption("Supporting evidence unavailable.")
        else:
            st.info("No potential risks identified.")

        st.subheader("MISSING INFORMATION")
        missing_information = result.get("missing_information", []) or []
        if missing_information:
            st.caption(
                "Missing information means not found in retrieved customer memories; "
                "it does not confirm that the customer does not have it."
            )
            for item in missing_information:
                st.markdown(
                    f"- **{item.get('category', 'Unavailable')}:** "
                    f"{item.get('status', 'Not found in retrieved customer memories.')}"
                )
        else:
            st.info("No missing-information categories returned.")

        st.subheader("RECOMMENDED ACTIONS")
        recommendations = result.get("recommendations", []) or []
        if recommendations:
            st.caption("AI-generated suggestions — not confirmed customer facts.")
            for recommendation in recommendations:
                text = str(recommendation).strip()
                if text.lower().startswith("suggestion:"):
                    text = text.split(":", 1)[1].strip()
                st.markdown(f"- {text}")
        else:
            st.info("No recommended actions returned.")


def about_page():
    st.markdown(
        """
        <div class="page-intro">
            <h1>About DealMind AI</h1>
            <p>Your AI sales partner that remembers customer context.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        DealMind AI helps sales representatives prepare for customer conversations
        using long-term memory and AI-powered analysis.

        ### Technology
        **Frontend:** Streamlit  
        **Backend:** Python  
        **Long-term memory:** Hindsight Cloud  
        **AI analysis:** Groq

        ### Architecture
        Streamlit communicates directly with lightweight Python services.
        Hindsight provides customer memory, while Groq generates analysis from
        customer-validated retrieved context.

        Customer-specific claims are intended to come only from remembered
        Hindsight data, while recommendations are kept separate.
        """
    )


if page == "Dashboard":
    dashboard_page()
elif page == "Prepare Meeting":
    prepare_meeting_page()
elif page == "Add Meeting Notes":
    add_meeting_notes_page()
elif page == "Deal Risk Analysis":
    deal_risk_analysis_page()
else:
    about_page()
