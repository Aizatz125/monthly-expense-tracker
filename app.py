import datetime
import io
import pandas as pd
import plotly.express as px
import streamlit as st

# Colab servers run on UTC; date.today() can be "yesterday" in Malaysia (UTC+8)
MYT = datetime.timezone(datetime.timedelta(hours=8))
def today_my():
    return datetime.datetime.now(MYT).date()

# 1. Wide page layout & title
st.set_page_config(
    page_title="Monthly Expense Tracker",
    page_icon="💰",
    layout="wide",
)

# 2. Color Palette with Vivid Matching Left & Right Light Shades + Dark Theme Shades
BASIC_COLORS = {
    "Pink": {
        "left_light": "#F472B6", "right_light": "#F472B6",
        "left_dark": "#3B1D2A", "right_dark": "#2A151F",
    },
    "Teal": {
        "left_light": "#2DD4BF", "right_light": "#2DD4BF",
        "left_dark": "#115E59", "right_dark": "#134E4A",
    },
    "Blue": {
        "left_light": "#60A5FA", "right_light": "#60A5FA",
        "left_dark": "#1E3A8A", "right_dark": "#172554",
    },
    "Green": {
        "left_light": "#4ADE80", "right_light": "#4ADE80",
        "left_dark": "#14532D", "right_dark": "#052E16",
    },
    "Yellow": {
        "left_light": "#FACC15", "right_light": "#FACC15",
        "left_dark": "#422006", "right_dark": "#2E1604",
    },
    "Orange": {
        "left_light": "#FB923C", "right_light": "#FB923C",
        "left_dark": "#7C2D12", "right_dark": "#431407",
    },
    "Purple": {
        "left_light": "#C084FC", "right_light": "#C084FC",
        "left_dark": "#581C87", "right_dark": "#3B0764",
    },
    "Red": {
        "left_light": "#F87171", "right_light": "#F87171",
        "left_dark": "#7F1D1D", "right_dark": "#450A0A",
    },
    "Brown": {
        "left_light": "#D2A679", "right_light": "#D2A679",
        "left_dark": "#451A03", "right_dark": "#290F02",
    },
    "Grey": {
        "left_light": "#9CA3AF", "right_light": "#9CA3AF",
        "left_dark": "#374151", "right_dark": "#1F2937",
    },
    "Light Grey": {
        "left_light": "#D1D5DB", "right_light": "#D1D5DB",
        "left_dark": "#4B5563", "right_dark": "#374151",
    },
    "White": {
        "left_light": "#FFFFFF", "right_light": "#FFFFFF",
        "left_dark": "#334155", "right_dark": "#1E293B",
    },
    "Dark": {
        "left_light": "#94A3B8", "right_light": "#94A3B8",
        "left_dark": "#262730", "right_dark": "#0E1117",
    },
    "Black": {
        "left_light": "#71717A", "right_light": "#71717A",
        "left_dark": "#000000", "right_dark": "#000000",
    },
}

DEFAULT_THEME = "Pink"
DEFAULT_HEADING = "💰 Monthly Expense Tracker & Data Visualizer"

if "left_color" not in st.session_state:
    st.session_state.left_color = DEFAULT_THEME
if "right_color" not in st.session_state:
    st.session_state.right_color = DEFAULT_THEME
if "dashboard_heading" not in st.session_state:
    st.session_state.dashboard_heading = DEFAULT_HEADING

# Migrate any active session state from "Default Dark" to "Dark"
for state_key in [
    "left_color",
    "right_color",
    "bg_select_Left Side (Sidebar)",
    "bg_select_Right Side (Main Area)",
]:
    if st.session_state.get(state_key) == "Default Dark":
        st.session_state[state_key] = "Dark"


def reset_theme_and_heading():
    st.session_state.left_color = DEFAULT_THEME
    st.session_state.right_color = DEFAULT_THEME
    st.session_state.dashboard_heading = DEFAULT_HEADING
    st.session_state.pop("bg_select_Left Side (Sidebar)", None)
    st.session_state.pop("bg_select_Right Side (Main Area)", None)


# 3. Sample data & Google chart palette
DEFAULT_EXPENSES = [
    {"Date": datetime.date(2026, 12, 1), "Item": "Unifi Home Fibre", "Category": "Bills", "Amount": 129.00},
    {"Date": datetime.date(2026, 12, 2), "Item": "Nasi Lemak & Teh Tarik", "Category": "Food", "Amount": 12.50},
    {"Date": datetime.date(2026, 12, 4), "Item": "Grab Ride to Penang Sentral", "Category": "Transport", "Amount": 18.00},
    {"Date": datetime.date(2026, 12, 6), "Item": "Weekly Groceries", "Category": "Food", "Amount": 145.00},
    {"Date": datetime.date(2026, 12, 8), "Item": "Petrol", "Category": "Transport", "Amount": 55.00},
    {"Date": datetime.date(2026, 12, 10), "Item": "Cinema Ticket", "Category": "Entertainment", "Amount": 24.00},
    {"Date": datetime.date(2026, 12, 11), "Item": "Coffee", "Category": "Food", "Amount": 14.00},
]
CATEGORY_COLORS = {
    "Food": "#4285F4",          # Google Blue
    "Bills": "#34A853",         # Google Green
    "Transport": "#FBBC05",     # Google Yellow/Amber
    "Entertainment": "#EA4335", # Google Red
    "Shopping": "#A142F4",      # Purple
    "Other": "#64748B",         # Slate Grey
}
CATEGORIES = list(CATEGORY_COLORS.keys())

if "expenses_df" not in st.session_state:
    st.session_state.expenses_df = pd.DataFrame(DEFAULT_EXPENSES)

# 4. Sidebar: UI Customizer + Add New Expense + Budget & Filters
with st.sidebar:
    with st.expander("🎨 UI & Theme Customizer", expanded=True):
        selected_side = st.selectbox(
            "Select Side",
            options=["Left Side (Sidebar)", "Right Side (Main Area)"],
        )
        current_side_color = (
            st.session_state.left_color
            if selected_side == "Left Side (Sidebar)"
            else st.session_state.right_color
        )
        chosen_color = st.selectbox(
            "Background Color",
            options=list(BASIC_COLORS.keys()),
            index=list(BASIC_COLORS.keys()).index(current_side_color),
            key=f"bg_select_{selected_side}",
        )
        if selected_side == "Left Side (Sidebar)":
            st.session_state.left_color = chosen_color
        else:
            st.session_state.right_color = chosen_color
        st.caption(
            f"Left: **{st.session_state.left_color}** | Right: **{st.session_state.right_color}**"
        )
        st.button(
            "Reset Theme",
            on_click=reset_theme_and_heading,
            width="stretch",
        )
    st.divider()
    st.header("➕ Add New Expense")
    with st.form("expense_form", clear_on_submit=True):
        expense_date = st.date_input("Date", value=today_my())
        item = st.text_input("Item Name", placeholder="e.g., Teh Tarik")
        category = st.selectbox("Category", CATEGORIES)
        amount = st.number_input("Amount (RM)", min_value=0.01, value=5.00, step=0.50, format="%.2f")
        submitted = st.form_submit_button("Add Expense", type="primary", width="stretch")
    if submitted:
        if item.strip():
            new_entry = pd.DataFrame(
                [{
                    "Date": expense_date,
                    "Item": item.strip(),
                    "Category": category,
                    "Amount": float(amount),
                }]
            )
            if st.session_state.expenses_df.empty:
                st.session_state.expenses_df = new_entry
            else:
                st.session_state.expenses_df = pd.concat(
                    [st.session_state.expenses_df, new_entry], ignore_index=True
                )
            rng = st.session_state.get("date_range_filter")
            if isinstance(rng, tuple) and len(rng) == 2:
                st.session_state.date_range_filter = (
                    min(rng[0], expense_date), max(rng[1], expense_date)
                )
            st.toast(f"Added {item.strip()} (RM {amount:.2f})", icon="✅")
        else:
            st.warning("Please enter an item name.")
    st.divider()
    st.header("🎯 Budget & Filters")
    monthly_budget = st.number_input(
        "Monthly Budget (RM)", min_value=50.0, value=600.0, step=50.0, format="%.2f"
    )

    df_all = st.session_state.expenses_df.copy()
    df_all["Date"] = pd.to_datetime(df_all["Date"]).dt.date
    if df_all.empty:
        min_date = max_date = today_my()
    else:
        min_date, max_date = df_all["Date"].min(), df_all["Date"].max()

    stored = st.session_state.get("date_range_filter")
    if isinstance(stored, (tuple, list)) and len(stored) in (1, 2):
        clamped = tuple(min(max(d, min_date), max_date) for d in stored)
        if len(clamped) == 2 and clamped[0] > clamped[1]:
            clamped = (clamped[1], clamped[0])
        st.session_state.date_range_filter = clamped
    else:
        st.session_state.date_range_filter = (min_date, max_date)

    date_range = st.date_input(
        "Date Range",
        key="date_range_filter",
        min_value=min_date,
        max_value=max_date,
    )
    active_categories = sorted(df_all["Category"].unique().tolist())
    selected_categories = st.multiselect(
        "Filter Categories", options=active_categories, default=active_categories
    )
    if st.button("🔄 Reset to Sample Data", width="stretch"):
        st.session_state.expenses_df = pd.DataFrame(DEFAULT_EXPENSES)
        st.rerun()

# 5. Dynamic Light & Dark Theme CSS (syncs with Streamlit's top-right Light/Dark switch)
left_cfg = BASIC_COLORS[st.session_state.left_color]
right_cfg = BASIC_COLORS[st.session_state.right_color]

left_bg_expr = f"light-dark({left_cfg['left_light']}, {left_cfg['left_dark']})"
right_bg_expr = f"light-dark({right_cfg['right_light']}, {right_cfg['right_dark']})"

text_expr = "light-dark(#111827, #F9FAFB)"
muted_expr = "light-dark(#1F2937, #D1D5DB)"
card_bg_expr = "light-dark(rgba(255, 255, 255, 0.82), rgba(255, 255, 255, 0.06))"
side_card_bg_expr = "light-dark(rgba(255, 255, 255, 0.52), rgba(255, 255, 255, 0.06))"
border_expr = "light-dark(rgba(17, 24, 39, 0.34), rgba(255, 255, 255, 0.26))"
line_expr = "light-dark(rgba(17, 24, 39, 0.32), rgba(255, 255, 255, 0.24))"
btn_bg_expr = "light-dark(rgba(255, 255, 255, 0.88), rgba(255, 255, 255, 0.10))"
btn_hover_expr = "light-dark(rgba(255, 255, 255, 1.0), rgba(255, 255, 255, 0.20))"
btn_border_expr = "light-dark(rgba(17, 24, 39, 0.38), rgba(255, 255, 255, 0.34))"
delta_bg_expr = "light-dark(rgba(17, 24, 39, 0.10), rgba(255, 255, 255, 0.14))"
grid_expr = "light-dark(rgba(17, 24, 39, 0.45), rgba(255, 255, 255, 0.38))"
axis_line_expr = "light-dark(rgba(17, 24, 39, 0.55), rgba(255, 255, 255, 0.50))"

st.markdown(
    f"""
<style>
/* --- LEFT SIDE (SIDEBAR) --- */
section[data-testid="stSidebar"],
section[data-testid="stSidebar"] > div {{
    background-color: {left_bg_expr} !important;
}}
section[data-testid="stSidebar"] {{
    border-right: 1.5px solid {border_expr} !important;
}}
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {{
    color: {text_expr} !important;
}}

/* Always keep Sidebar Collapse (<<) & Expand (>>) Buttons Visible */
[data-testid="stSidebarHeader"] [data-testid="stSidebarCollapseButton"],
[data-testid="stSidebarCollapseButton"],
[data-testid="collapsedControl"],
[data-testid="stExpandSidebarButton"] {{
    opacity: 1 !important;
    visibility: visible !important;
}}
[data-testid="stSidebarCollapseButton"] button,
[data-testid="stSidebarCollapseButton"] span,
[data-testid="stSidebarCollapseButton"] svg,
[data-testid="collapsedControl"] button,
[data-testid="collapsedControl"] span,
[data-testid="collapsedControl"] svg,
[data-testid="stExpandSidebarButton"] button,
[data-testid="stExpandSidebarButton"] span,
[data-testid="stExpandSidebarButton"] svg {{
    opacity: 1 !important;
    visibility: visible !important;
    color: {text_expr} !important;
    fill: {text_expr} !important;
    background-color: transparent !important;
}}

/* Sidebar Expander Box ("UI & Theme Customizer") */
section[data-testid="stSidebar"] [data-testid="stExpander"] {{
    background-color: {side_card_bg_expr} !important;
    border: 1.5px solid {border_expr} !important;
    border-radius: 10px !important;
}}
section[data-testid="stSidebar"] [data-testid="stExpander"] details,
section[data-testid="stSidebar"] [data-testid="stExpander"] summary,
section[data-testid="stSidebar"] [data-testid="stExpander"] summary:hover,
section[data-testid="stSidebar"] [data-testid="stExpander"] [data-testid="stExpanderDetails"] {{
    background-color: transparent !important;
    color: {text_expr} !important;
}}
section[data-testid="stSidebar"] [data-testid="stExpander"] details[open] > summary {{
    border-bottom: 1.5px solid {border_expr} !important;
}}
section[data-testid="stSidebar"] [data-testid="stExpander"] summary span,
section[data-testid="stSidebar"] [data-testid="stExpander"] summary p,
section[data-testid="stSidebar"] [data-testid="stExpander"] label p,
section[data-testid="stSidebar"] [data-testid="stExpander"] [data-testid="stWidgetLabel"] p,
section[data-testid="stSidebar"] [data-testid="stExpander"] [data-testid="stCaptionContainer"] p {{
    color: {text_expr} !important;
}}
section[data-testid="stSidebar"] [data-testid="stExpander"] summary svg {{
    fill: {text_expr} !important;
    color: {text_expr} !important;
}}

/* Sidebar Form Box ("Add New Expense") */
section[data-testid="stSidebar"] [data-testid="stForm"] {{
    background-color: {side_card_bg_expr} !important;
    border: 1.5px solid {border_expr} !important;
    border-radius: 10px !important;
}}

/* Standalone Horizontal Separation Lines (st.divider()) */
section[data-testid="stSidebar"] hr,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] hr,
[data-testid="stMain"] hr,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] hr {{
    border: none !important;
    border-top: 1.5px solid {line_expr} !important;
    background: transparent !important;
    height: 0 !important;
    margin: 16px 0 !important;
    opacity: 1 !important;
}}

/* Secondary Buttons ("Reset Theme", "Reset to Sample Data", "Download Expense CSV") */
section[data-testid="stSidebar"] button[kind="secondary"],
section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"],
[data-testid="stMain"] button[kind="secondary"],
[data-testid="stMain"] button[data-testid="stBaseButton-secondary"],
[data-testid="stDownloadButton"] button {{
    background-color: {btn_bg_expr} !important;
    border: 1.5px solid {btn_border_expr} !important;
    color: {text_expr} !important;
    border-radius: 8px !important;
}}
section[data-testid="stSidebar"] button[kind="secondary"]:hover,
section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"]:hover,
[data-testid="stMain"] button[kind="secondary"]:hover,
[data-testid="stMain"] button[data-testid="stBaseButton-secondary"]:hover,
[data-testid="stDownloadButton"] button:hover {{
    background-color: {btn_hover_expr} !important;
    border-color: {text_expr} !important;
}}
section[data-testid="stSidebar"] button[kind="secondary"] *,
section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"] *,
[data-testid="stMain"] button[kind="secondary"] *,
[data-testid="stMain"] button[data-testid="stBaseButton-secondary"] *,
[data-testid="stDownloadButton"] button * {{
    color: {text_expr} !important;
}}

/* Keep Primary "Add Expense" Button Crisp White Text */
section[data-testid="stSidebar"] button[kind="primary"],
section[data-testid="stSidebar"] [data-testid="stBaseButton-primaryFormSubmit"],
section[data-testid="stSidebar"] [data-testid="stBaseButton-primaryFormSubmit"] * {{
    background-color: #EF4444 !important;
    border-color: #EF4444 !important;
    color: #FFFFFF !important;
}}

/* --- TOP HEADER, "FILE CHANGE" STATUS & THREE-DOT MENU (⋮) --- */
[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stStatusWidget"],
[data-testid="stMainMenu"] {{
    background-color: transparent !important;
}}
[data-testid="stStatusWidget"] label,
[data-testid="stStatusWidget"] span,
[data-testid="stStatusWidget"] p,
[data-testid="stStatusWidget"] button,
[data-testid="stStatusWidget"] svg,
[data-testid="stToolbar"] button,
[data-testid="stToolbar"] span,
[data-testid="stToolbar"] svg,
[data-testid="stMainMenu"] button,
[data-testid="stMainMenu"] span,
[data-testid="stMainMenu"] svg {{
    color: {text_expr} !important;
    fill: {text_expr} !important;
    opacity: 1 !important;
    background-color: transparent !important;
}}

/* --- RIGHT SIDE (MAIN DASHBOARD) --- */
[data-testid="stApp"],
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"] {{
    background-color: {right_bg_expr} !important;
}}
[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3,
[data-testid="stMain"] [data-testid="stWidgetLabel"] p,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] p,
[data-testid="stMain"] [data-testid="stCaptionContainer"] p,
[data-testid="stMain"] [data-testid="stProgress"] p,
[data-testid="stMain"] [data-testid="stProgress"] span,
[data-testid="stMain"] button[data-baseweb="tab"] p {{
    color: {text_expr} !important;
}}

/* Selectbox ("Select Chart Type") Crisp Border */
[data-testid="stMain"] [data-testid="stSelectbox"] [data-baseweb="select"] > div {{
    border: 1.5px solid {border_expr} !important;
    border-radius: 8px !important;
}}

/* Bordered Section Cards (Expense Visualization & Breakdown) */
[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"] {{
    background-color: {card_bg_expr} !important;
    border: 1.5px solid {border_expr} !important;
    border-radius: 12px !important;
    padding: 16px 18px !important;
}}

/* Main Area Tab Divider Line */
[data-testid="stMain"] [data-baseweb="tab-border"] {{
    background-color: {border_expr} !important;
}}

/* KPI Metric Cards & Delta Pills */
[data-testid="stMain"] [data-testid="stMetric"] {{
    background-color: {card_bg_expr} !important;
    border: 1.5px solid {border_expr} !important;
    border-radius: 12px !important;
    padding: 14px 16px !important;
}}
[data-testid="stMain"] [data-testid="stMetricLabel"] p {{
    color: {muted_expr} !important;
    font-weight: 600 !important;
}}
[data-testid="stMain"] [data-testid="stMetricValue"] div {{
    color: {text_expr} !important;
}}
[data-testid="stMain"] [data-testid="stMetricDelta"] {{
    background-color: {delta_bg_expr} !important;
    color: {text_expr} !important;
    padding: 2px 8px !important;
    border-radius: 999px !important;
    width: fit-content !important;
}}
[data-testid="stMain"] [data-testid="stMetricDelta"] div,
[data-testid="stMain"] [data-testid="stMetricDelta"] svg {{
    color: {text_expr} !important;
    fill: {text_expr} !important;
}}

/* --- PLOTLY CHART DETAILS (Title, Ticks, Outside Labels, Solid Gridlines & Axis Lines) --- */
[data-testid="stPlotlyChart"],
.js-plotly-plot,
.js-plotly-plot svg {{
    color-scheme: inherit !important;
}}
.js-plotly-plot .gtitle,
.js-plotly-plot .xtick text,
.js-plotly-plot .ytick text,
.js-plotly-plot .xtitle,
.js-plotly-plot .ytitle,
.js-plotly-plot .legendtext,
.js-plotly-plot .annotation-text,
.js-plotly-plot .textpoint text {{
    fill: {text_expr} !important;
}}
.js-plotly-plot .gridlayer path,
.js-plotly-plot path.ygrid,
.js-plotly-plot path.xgrid {{
    stroke: {grid_expr} !important;
    stroke-width: 1.2px !important;
    stroke-opacity: 1 !important;
    stroke-dasharray: none !important;
    opacity: 1 !important;
}}
.js-plotly-plot .zerolinelayer path,
.js-plotly-plot .xlines-above,
.js-plotly-plot .ylines-above {{
    stroke: {axis_line_expr} !important;
    stroke-width: 1.2px !important;
}}
.js-plotly-plot .modebar-btn path {{
    fill: {muted_expr} !important;
}}
</style>
""",
    unsafe_allow_html=True,
)

# 6. Main Dashboard Header & Data Filtering
st.title(st.session_state.dashboard_heading or " ")
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

filtered_df = df_all[
    (df_all["Category"].isin(selected_categories))
    & (df_all["Date"] >= start_date)
    & (df_all["Date"] <= end_date)
].copy()

if filtered_df.empty:
    if df_all.empty:
        st.info("Your expense log is empty. Add an expense in the sidebar, or restore the sample data below.")
        if st.button("🔄 Restore Sample Data", key="restore_empty"):
            st.session_state.expenses_df = pd.DataFrame(DEFAULT_EXPENSES)
            st.rerun()
    else:
        st.info("No expenses match the selected filters. Adjust the date range or categories in the sidebar.")
    st.stop()

total_spent = filtered_df["Amount"].sum()
remaining = monthly_budget - total_spent
active_days = max((end_date - start_date).days + 1, 1)
avg_daily_spend = total_spent / active_days

summary = (
    filtered_df.groupby("Category", as_index=False)["Amount"]
    .sum()
    .sort_values(by="Amount", ascending=False)
)
summary["Share (%)"] = (summary["Amount"] / total_spent) * 100 if total_spent > 0 else 0.0
top_cat = summary.iloc[0]
top_item = filtered_df.loc[filtered_df["Amount"].idxmax()]

# 7. Top Row: 4 Bordered KPI Cards
k1, k2, k3, k4 = st.columns(4)
k1.metric(
    "Total Spending",
    f"RM {total_spent:,.2f}",
    f"RM {avg_daily_spend:,.2f} / day ({active_days}d)",
    border=True,
)
k2.metric(
    "Remaining Budget",
    f"RM {remaining:,.2f}",
    f"{(remaining / monthly_budget) * 100:.1f}% left",
    delta_color="normal" if remaining >= 0 else "inverse",
    border=True,
)
k3.metric(
    "Highest Category",
    top_cat["Category"],
    f"RM {top_cat['Amount']:,.2f} ({top_cat['Share (%)']:.1f}%)",
    border=True,
)
k4.metric(
    "Largest Single Item",
    f"RM {top_item['Amount']:,.2f}",
    f"{top_item['Item']} ({top_item['Date'].strftime('%d %b')})",
    border=True,
)
st.progress(
    min(total_spent / monthly_budget, 1.0),
    text=f"Budget Used: **RM {total_spent:,.2f} / RM {monthly_budget:,.2f}** ({(total_spent / monthly_budget) * 100:.1f}%)",
)
st.divider()

# 8. Two-Column Layout: Interactive Chart (Left) + Tables & Editor (Right)
left_col, right_col = st.columns([1.45, 1], gap="large")
with left_col:
    with st.container(border=True):
        st.subheader("📊 Expense Visualization")
        chart_type = st.selectbox(
            "Select Chart Type",
            [
                "Daily Spending Trend",
                "Weekly Spending by Category",
                "Cumulative Spend vs. Budget",
                "Bar Chart (Sorted)",
                "Donut Chart",
                "Pie Chart",
                "Horizontal Bar",
                "Treemap (Category → Item)",
                "Sunburst Chart (2-Ring)",
                "Item-by-Item Breakdown",
            ],
        )

        is_cartesian = True

        if chart_type == "Daily Spending Trend":
            daily_df = (
                filtered_df.groupby("Date", as_index=False)
                .agg(
                    Amount=("Amount", "sum"),
                    Items=("Item", lambda s: ", ".join(s)),
                )
                .sort_values("Date")
            )
            max_y = max(daily_df["Amount"].max() * 1.18, 10)
            fig = px.area(
                daily_df,
                x="Date",
                y="Amount",
                text="Amount",
                markers=True,
                hover_data={"Items": True, "Amount": ":.2f"},
                title="Daily Spending Trend (RM)",
            )
            fig.update_traces(
                line=dict(color="#2563EB", width=2.5),
                fillcolor="rgba(37, 99, 235, 0.22)",
                marker=dict(size=9, color="#2563EB", line=dict(width=1.5, color="#FFFFFF")),
                texttemplate="RM %{y:.2f}",
                textposition="top center",
                cliponaxis=False,
            )
            fig.update_layout(
                yaxis_title="Daily Spend (RM)",
                xaxis_title="Date",
                yaxis_range=[0, max_y],
                xaxis_tickformat="%d %b",
            )

        elif chart_type == "Weekly Spending by Category":
            wk_df = filtered_df.copy()
            wk_dt = pd.to_datetime(wk_df["Date"])
            wk_df["Week_Start"] = wk_dt - pd.to_timedelta(wk_dt.dt.weekday, unit="D")
            weekly_summary = (
                wk_df.groupby(["Week_Start", "Category"], as_index=False)["Amount"]
                .sum()
                .sort_values("Week_Start")
            )
            weekly_summary["Week Label"] = "Week of " + weekly_summary["Week_Start"].dt.strftime("%d %b")
            weekly_totals = weekly_summary.groupby("Week Label")["Amount"].sum()
            max_y = max(weekly_totals.max() * 1.15, 10)
            fig = px.bar(
                weekly_summary,
                x="Week Label",
                y="Amount",
                color="Category",
                color_discrete_map=CATEGORY_COLORS,
                barmode="stack",
                text="Amount",
                title="Weekly Spending by Category (RM)",
            )
            fig.update_traces(
                texttemplate="RM %{text:.0f}",
                textposition="inside",
                insidetextfont=dict(color="#FFFFFF", size=12),
            )
            fig.update_layout(
                yaxis_title="Weekly Spend (RM)",
                xaxis_title="Week",
                yaxis_range=[0, max_y],
            )

        elif chart_type == "Cumulative Spend vs. Budget":
            cum_df = (
                filtered_df.groupby("Date", as_index=False)["Amount"]
                .sum()
                .sort_values("Date")
            )
            cum_df["Cumulative"] = cum_df["Amount"].cumsum()
            max_y = max(cum_df["Cumulative"].max(), monthly_budget) * 1.16
            fig = px.area(
                cum_df,
                x="Date",
                y="Cumulative",
                text="Cumulative",
                markers=True,
                title="Cumulative Spending vs. Monthly Budget (RM)",
            )
            fig.update_traces(
                line=dict(color="#16A34A", width=2.5),
                fillcolor="rgba(22, 163, 74, 0.22)",
                marker=dict(size=9, color="#16A34A", line=dict(width=1.5, color="#FFFFFF")),
                texttemplate="RM %{y:.0f}",
                textposition="top center",
                cliponaxis=False,
            )
            fig.add_hline(
                y=monthly_budget,
                line_dash="dash",
                line_width=2,
                line_color="#DC2626",
                annotation_text=f"Budget Target: RM {monthly_budget:,.2f}",
                annotation_position="top left",
            )
            fig.update_layout(
                yaxis_title="Cumulative Spend (RM)",
                xaxis_title="Date",
                yaxis_range=[0, max_y],
                xaxis_tickformat="%d %b",
            )

        elif chart_type == "Bar Chart (Sorted)":
            max_y = max(summary["Amount"].max() * 1.16, 10)
            fig = px.bar(
                summary,
                x="Category",
                y="Amount",
                color="Category",
                color_discrete_map=CATEGORY_COLORS,
                text="Amount",
                title="Monthly Expenses by Category — Sorted (RM)",
            )
            fig.update_traces(
                texttemplate="RM %{text:.2f}",
                textposition="outside",
                cliponaxis=False,
            )
            fig.update_layout(
                showlegend=False,
                yaxis_title="Amount (RM)",
                xaxis_title="Category",
                yaxis_range=[0, max_y],
            )

        elif chart_type == "Donut Chart":
            is_cartesian = False
            fig = px.pie(
                summary,
                names="Category",
                values="Amount",
                hole=0.45,
                color="Category",
                color_discrete_map=CATEGORY_COLORS,
                title="Category Spending Share — Donut Chart",
            )
            fig.update_traces(
                textposition="outside",
                textinfo="label+percent",
                hovertemplate="<b>%{label}</b><br>Amount: RM %{value:,.2f}<br>Share: %{percent}<extra></extra>",
            )

        elif chart_type == "Pie Chart":
            is_cartesian = False
            fig = px.pie(
                summary,
                names="Category",
                values="Amount",
                color="Category",
                color_discrete_map=CATEGORY_COLORS,
                title="Category Spending Share — Pie Chart",
            )
            fig.update_traces(
                textposition="inside",
                textinfo="label+percent",
                insidetextfont=dict(color="#FFFFFF", size=13),
                hovertemplate="<b>%{label}</b><br>Amount: RM %{value:,.2f}<br>Share: %{percent}<extra></extra>",
            )

        elif chart_type == "Horizontal Bar":
            max_x = max(summary["Amount"].max() * 1.22, 10)
            fig = px.bar(
                summary.sort_values(by="Amount", ascending=True),
                x="Amount",
                y="Category",
                orientation="h",
                color="Category",
                color_discrete_map=CATEGORY_COLORS,
                text="Amount",
                title="Category Spending Ranking — Horizontal Bar (RM)",
            )
            fig.update_traces(
                texttemplate="RM %{text:.2f}",
                textposition="outside",
                cliponaxis=False,
            )
            fig.update_layout(
                showlegend=False,
                xaxis_title="Amount (RM)",
                yaxis_title="Category",
                xaxis_range=[0, max_x],
            )

        elif chart_type == "Treemap (Category → Item)":
            is_cartesian = False
            fig = px.treemap(
                filtered_df,
                path=[px.Constant("All Expenses"), "Category", "Item"],
                values="Amount",
                color="Category",
                color_discrete_map=CATEGORY_COLORS,
                title="Expense Breakdown Treemap (Category → Item)",
            )
            fig.update_traces(
                textinfo="label+value+percent parent",
                texttemplate="<b>%{label}</b><br>RM %{value:,.2f}<br>%{percentParent:.1%}",
                textfont=dict(color="#FFFFFF"),
            )

        elif chart_type == "Sunburst Chart (2-Ring)":
            is_cartesian = False
            fig = px.sunburst(
                filtered_df,
                path=["Category", "Item"],
                values="Amount",
                color="Category",
                color_discrete_map=CATEGORY_COLORS,
                title="2-Ring Expense Breakdown (Category & Item)",
            )
            fig.update_traces(
                textinfo="label+percent entry",
                textfont=dict(color="#FFFFFF"),
                hovertemplate="<b>%{label}</b><br>Amount: RM %{value:,.2f}<br>Share: %{percentRoot:.1%}<extra></extra>",
            )

        else:  # Item-by-Item Breakdown
            max_y = max(filtered_df["Amount"].max() * 1.16, 10)
            fig = px.bar(
                filtered_df.sort_values(by="Amount", ascending=False),
                x="Item",
                y="Amount",
                color="Category",
                color_discrete_map=CATEGORY_COLORS,
                text="Amount",
                title="Individual Expense Items — Ranked (RM)",
            )
            fig.update_traces(
                texttemplate="RM %{text:.2f}",
                textposition="outside",
                cliponaxis=False,
            )
            fig.update_layout(
                yaxis_title="Amount (RM)",
                xaxis_title="Item",
                yaxis_range=[0, max_y],
            )

        if is_cartesian:
            is_horizontal = chart_type == "Horizontal Bar"
            fig.update_xaxes(
                showgrid=is_horizontal,
                gridcolor="rgba(128, 128, 128, 0.40)",
                gridwidth=1.2,
                showline=True,
                linewidth=1.2,
                zeroline=True,
                zerolinewidth=1.2,
            )
            fig.update_yaxes(
                showgrid=not is_horizontal,
                gridcolor="rgba(128, 128, 128, 0.40)",
                gridwidth=1.2,
                showline=True,
                linewidth=1.2,
                zeroline=True,
                zerolinewidth=1.2,
            )

        fig.update_layout(
            title=dict(x=0.01, xanchor="left", font=dict(size=16)),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            hovermode="closest",
            margin=dict(t=48, b=24, l=12, r=16),
            height=440,
        )
        st.plotly_chart(fig, width="stretch")

with right_col:
    with st.container(border=True):
        st.subheader("📑 Breakdown & Expense Log")
        tab1, tab2 = st.tabs(["Category Summary", "Edit / Delete Expenses"])
        with tab1:
            st.dataframe(
                summary,
                hide_index=True,
                column_config={
                    "Category": st.column_config.TextColumn("Category"),
                    "Amount": st.column_config.NumberColumn("Total (RM)", format="RM %.2f"),
                    "Share (%)": st.column_config.ProgressColumn(
                        "Share", format="%.1f%%", min_value=0, max_value=100
                    ),
                },
            )
                       export_df = filtered_df.sort_values("Date", ascending=False).copy()
            excel_buffer = io.BytesIO()
            with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
                export_df.to_excel(writer, index=False, sheet_name="Expenses")
                ws = writer.sheets["Expenses"]
                ws.column_dimensions["A"].width = 14  # Prevents ######## on Date
                ws.column_dimensions["B"].width = 28  # Item Name
                ws.column_dimensions["C"].width = 16  # Category
                ws.column_dimensions["D"].width = 14  # Amount

            col_csv, col_xlsx = st.columns(2)
            with col_csv:
                st.download_button(
                    label="⬇️ Download CSV",
                    data=export_df.to_csv(index=False).encode("utf-8"),
                    file_name="monthly_expenses.csv",
                    mime="text/csv",
                    width="stretch",
                )
            with col_xlsx:
                st.download_button(
                    label="⬇️ Download Excel",
                    data=excel_buffer.getvalue(),
                    file_name="monthly_expenses.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    width="stretch",
                )
        with tab2:
            st.caption("Double-click any cell to edit, or select a row and press Delete.")
            display_edit_df = df_all.sort_values("Date", ascending=False).reset_index(drop=True)
            edited_df = st.data_editor(
                display_edit_df,
                num_rows="dynamic",
                hide_index=True,
                column_config={
                    "Date": st.column_config.DateColumn("Date", format="YYYY-MM-DD", required=True),
                    "Item": st.column_config.TextColumn("Item Name", required=True),
                    "Category": st.column_config.SelectboxColumn("Category", options=CATEGORIES, required=True),
                    "Amount": st.column_config.NumberColumn("Amount (RM)", min_value=0.01, format="RM %.2f", required=True),
                },
            )
            required_cols = ["Date", "Item", "Category", "Amount"]
            n_incomplete = int(edited_df[required_cols].isna().any(axis=1).sum())
            if n_incomplete:
                st.warning(f"⚠️ {n_incomplete} incomplete row(s) not saved — fill in every cell to save a row.")
            valid_edited = edited_df.dropna(subset=required_cols).reset_index(drop=True)

            def _normalize(df):
                out = df.copy()
                out["Date"] = pd.to_datetime(out["Date"]).dt.date
                out["Amount"] = out["Amount"].astype(float)
                out["Item"] = out["Item"].astype(str)
                out["Category"] = out["Category"].astype(str)
                return out

            if not _normalize(valid_edited).equals(_normalize(display_edit_df)):
                st.session_state.expenses_df = valid_edited
                st.rerun()
