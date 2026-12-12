import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Square Pharma Profit Dashboard", page_icon="💊", layout="wide")

# BDT million. Fiscal year = July to June.
# FY2021-FY2025: S&P Global data via StockAnalysis. FY2026: company/news (revenue, net profit, EPS, dividend only).
@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.DataFrame({
        "Year": ["FY2021", "FY2022", "FY2023", "FY2024", "FY2025", "FY2026"],
        "Revenue": [50703, 57598, 60708, 70101, 76288, 86060],
        "Gross Profit": [25233, 28879, 28235, 32553, 35911, None],
        "Operating Profit": [15269, 16860, 16690, 17974, 19393, None],
        "Net Profit": [15947, 18157, 18980, 20926, 23968, 27700],
        "EPS": [17.99, 20.48, 21.41, 23.61, 27.04, 31.24],
        "Dividend": [6.0, 10.0, 10.5, 11.0, 12.0, 13.0],
        "Operating Cash Flow": [10976, 12875, 8546, 18529, 17302, None],
        "Capex": [3798, 6183, 2861, 4181, 6177, None],
    })
    df["COGS"] = df["Revenue"] - df["Gross Profit"]
    df["Operating Expenses"] = df["Gross Profit"] - df["Operating Profit"]
    df["Revenue Growth %"] = df["Revenue"].pct_change() * 100
    df["Net Profit Growth %"] = df["Net Profit"].pct_change() * 100
    df["Gross Margin %"] = df["Gross Profit"] / df["Revenue"] * 100
    df["Operating Margin %"] = df["Operating Profit"] / df["Revenue"] * 100
    df["Net Margin %"] = df["Net Profit"] / df["Revenue"] * 100
    df["Free Cash Flow"] = df["Operating Cash Flow"] - df["Capex"]
    return df

df = load_data()

st.sidebar.header("Controls")
years = list(df["Year"])
start, end = st.sidebar.select_slider("Year range", options=years, value=(years[0], years[-1]))
unit = st.sidebar.radio("Unit", ["BDT million", "BDT billion"])
div = 1000 if unit == "BDT billion" else 1
st.sidebar.caption("FY2026 gross profit, operating profit and cash flow were not available.")

view = df[(df["Year"] >= start) & (df["Year"] <= end)].reset_index(drop=True)
if len(view) < 2:
    st.warning("Please select at least two years.")
    st.stop()

st.title("💊 Square Pharmaceuticals PLC: Profit Dashboard")
st.caption("Revenue, expenses and net profit trends, FY2021 to FY2026. Listed on the Dhaka Stock Exchange.")

first, last = view.iloc[0], view.iloc[-1]
n = len(view) - 1
cagr = ((last["Revenue"] / first["Revenue"]) ** (1 / n) - 1) * 100

c1, c2, c3, c4 = st.columns(4)
c1.metric(f"Revenue ({last['Year']})", f"{last['Revenue']/div:,.1f}",
          f"{(last['Revenue']/first['Revenue']-1)*100:.1f}% since {first['Year']}")
c2.metric(f"Net profit ({last['Year']})", f"{last['Net Profit']/div:,.1f}",
          f"{(last['Net Profit']/first['Net Profit']-1)*100:.1f}% since {first['Year']}")
c3.metric("Net margin", f"{last['Net Margin %']:.1f}%", f"Revenue CAGR {cagr:.1f}%", delta_color="off")
c4.metric("EPS (BDT)", f"{last['EPS']:.2f}", f"Dividend {last['Dividend']:.1f}", delta_color="off")

tabs = st.tabs(["Revenue", "Expenses", "Net profit", "Margins", "Cash flow", "Per share", "Scenario", "Data"])

with tabs[0]:
    fig = px.bar(view, x="Year", y=view["Revenue"] / div, text_auto=".1f", labels={"y": unit})
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(view[["Year", "Revenue", "Revenue Growth %"]].round(2), hide_index=True)
    st.info("Revenue grew in every year. Growth was weakest in FY2023 (5.4%) and strongest in FY2024 (15.5%).")

with tabs[1]:
    v = view.dropna(subset=["COGS"])
    fig = go.Figure()
    fig.add_bar(x=v["Year"], y=v["COGS"] / div, name="Cost of goods sold")
    fig.add_bar(x=v["Year"], y=v["Operating Expenses"] / div, name="Operating expenses (net)")
    fig.update_layout(barmode="stack", yaxis_title=unit)
    st.plotly_chart(fig, use_container_width=True)
    st.info("From FY2021 to FY2025, COGS rose 58.5% and operating expenses 65.8%, against 50.5% for revenue.")

with tabs[2]:
    v = view
    fig = go.Figure()
    fig.add_bar(x=v["Year"], y=v["Net Profit"] / div, name="Net profit")
    fig.add_bar(x=v["Year"], y=v["Operating Profit"] / div, name="Operating profit")
    fig.update_layout(barmode="group", yaxis_title=unit)
    st.plotly_chart(fig, use_container_width=True)
    st.info("Net profit exceeded operating profit every year because of income below the operating line "
            "(interest income, profit from associates).")

with tabs[3]:
    m = view.melt(id_vars="Year", value_vars=["Gross Margin %", "Operating Margin %", "Net Margin %"],
                  var_name="Margin", value_name="Percent")
    fig = px.line(m, x="Year", y="Percent", color="Margin", markers=True)
    st.plotly_chart(fig, use_container_width=True)
    st.info("Gross and operating margins fell while the net margin stayed near 31%.")

with tabs[4]:
    v = view.dropna(subset=["Operating Cash Flow"])
    fig = go.Figure()
    for col in ["Operating Cash Flow", "Net Profit", "Capex", "Free Cash Flow"]:
        fig.add_bar(x=v["Year"], y=v[col] / div, name=col)
    fig.update_layout(barmode="group", yaxis_title=unit)
    st.plotly_chart(fig, use_container_width=True)
    st.info("Operating cash flow was below net profit in every year shown.")

with tabs[5]:
    fig = go.Figure()
    fig.add_bar(x=view["Year"], y=view["EPS"], name="EPS (BDT)")
    fig.add_bar(x=view["Year"], y=view["Dividend"], name="Dividend per share (BDT)")
    fig.update_layout(barmode="group", yaxis_title="BDT per share")
    st.plotly_chart(fig, use_container_width=True)
    st.caption("The FY2026 dividend (BDT 13) was a board recommendation.")

with tabs[6]:
    st.subheader("Scenario calculator (illustration only, not a forecast)")
    g = st.slider("Revenue growth for FY2027 (%)", -5.0, 20.0, 10.0, 0.5)
    mrg = st.slider("Net margin (%)", 20.0, 40.0, 31.5, 0.5)
    rev27 = 86060 * (1 + g / 100)
    np27 = rev27 * mrg / 100
    a, b, c = st.columns(3)
    a.metric("FY2027 revenue (BDT million)", f"{rev27:,.0f}")
    b.metric("FY2027 net profit (BDT million)", f"{np27:,.0f}")
    c.metric("Change vs FY2026", f"{(np27/27700-1)*100:.1f}%")

with tabs[7]:
    st.dataframe(view.round(2), hide_index=True)
    st.download_button("Download data as CSV", view.to_csv(index=False).encode(),
                       "square_pharma_financials.csv", "text/csv")

st.caption("Sources: S&P Global via StockAnalysis (FY2021-FY2025); company reports and news (FY2026). "
           "Standardized data may differ from audited annual reports.")
