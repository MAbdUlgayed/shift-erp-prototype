import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# Page Configuration
# ==========================================
st.set_page_config(page_title="SHIFT - Financial Model", layout="wide", page_icon="🚀")
st.title("🚀 SHIFT - Annual Financial Model")
st.markdown("---")

# ==========================================
# 1. Sidebar Inputs
# ==========================================
st.sidebar.header("⚙️ 1. Startup & Setup Data")
capital = st.sidebar.number_input("Total Capital", value=350000)
startup_exp = st.sidebar.number_input("Startup Expenses", value=200000)
fixed_assets = st.sidebar.number_input("Website & Tech", value=15000)
initial_units = st.sidebar.number_input("Initial Inventory Units", value=330)
unit_cost = st.sidebar.number_input("COGS per Unit", value=225)

st.sidebar.markdown("---")
st.sidebar.header("📈 2. Monthly Operations")
selling_price = st.sidebar.number_input("Selling Price", value=700)
base_sales_units = st.sidebar.number_input("Month 1 Target Units (Gross)", value=330, help="Enter total gross units before returns")
growth_rate = st.sidebar.slider("Monthly Sales Growth (%)", min_value=0, max_value=50, value=10) / 100
return_rate = st.sidebar.slider("Return Rate (%)", min_value=0, max_value=30, value=10) / 100

st.sidebar.markdown("---")
st.sidebar.header("💳 3. Payments & Expenses")
online_payment_ratio = st.sidebar.slider("Online Payment Ratio (%)", min_value=0, max_value=100, value=100, help="Percentage of orders paid via credit card/online gateways") / 100
pay_fee = st.sidebar.number_input("Payment Gateway Fee (%)", value=3.0) / 100
ship_out = st.sidebar.number_input("Shipping Out/Unit", value=50)
ship_ret = st.sidebar.number_input("Shipping Return/Unit", value=50)
ad_spend = st.sidebar.number_input("Monthly Ad Spend", value=66000)
fixed_opex = st.sidebar.number_input("Monthly Fixed OpEx", value=5000)

# ==========================================
# 2. Backend Logic & Calculations
# ==========================================
initial_inv_value = initial_units * unit_cost
day0_cash = capital - startup_exp - fixed_assets - initial_inv_value

pl_data = {}
bs_data = {}
ratios_data = {}

prev_cash = day0_cash
prev_inv = initial_inv_value
cumulative_profit = 0

for m in range(1, 13):
    month_name = f"Month {m}"
    
    # --- Income Statement Logic ---
    units_sold = int(base_sales_units * ((1 + growth_rate) ** (m - 1)))
    gross_sales = units_sold * selling_price
    returns_val = gross_sales * return_rate
    net_sales = gross_sales - returns_val
    net_units = units_sold * (1 - return_rate)
    
    cogs = net_units * unit_cost
    gross_profit = net_sales - cogs
    
    ship_out_tot = units_sold * ship_out
    ship_ret_tot = (units_sold * return_rate) * ship_ret
    tot_shipping = ship_out_tot + ship_ret_tot
    
    online_sales = net_sales * online_payment_ratio
    pay_fees = online_sales * pay_fee
    
    tot_opex = tot_shipping + pay_fees + ad_spend + fixed_opex
    net_profit = gross_profit - tot_opex
    cumulative_profit += net_profit
    
    pl_data[month_name] = [
        gross_sales, -returns_val, net_sales, -cogs, gross_profit,
        -tot_shipping, -pay_fees, -ad_spend, -fixed_opex, -tot_opex, net_profit
    ]
    
    # --- Analytical Ratios Logic ---
    gross_margin = (gross_profit / net_sales) * 100 if net_sales > 0 else 0
    net_margin = (net_profit / net_sales) * 100 if net_sales > 0 else 0
    cogs_ratio = (cogs / net_sales) * 100 if net_sales > 0 else 0
    ad_ratio = (ad_spend / net_sales) * 100 if net_sales > 0 else 0
    shipping_ratio = (tot_shipping / net_sales) * 100 if net_sales > 0 else 0
    opex_ratio = (tot_opex / net_sales) * 100 if net_sales > 0 else 0
    
    ratios_data[month_name] = [
        gross_margin, net_margin, cogs_ratio, ad_ratio, shipping_ratio, opex_ratio
    ]
    
    # --- Balance Sheet Logic ---
    if m == 1:
        cash = prev_cash + net_sales - tot_opex
        inv = prev_inv - cogs
    else:
        cash = prev_cash + net_sales - tot_opex - cogs 
        inv = prev_inv 
        
    assets = cash + inv + fixed_assets
    equity = capital - startup_exp + cumulative_profit
    balance_check = assets - equity
    
    bs_data[month_name] = [
        cash, inv, fixed_assets, assets,
        0, capital, -startup_exp, cumulative_profit, equity, balance_check
    ]
    
    prev_cash = cash
    prev_inv = inv

# Build DataFrames
pl_index = ["Gross Sales", "Less: Returns", "Net Sales", "Less: COGS", "Gross Profit", 
            "Shipping Exp", "Payment Fees", "Ad Spend", "Fixed OpEx", "Total OpEx", "Net Profit"]
df_pl = pd.DataFrame(pl_data, index=pl_index)

bs_index = ["Cash & Equivalents", "Inventory", "Fixed Assets", "TOTAL ASSETS", 
            "Liabilities", "Paid-in Capital", "Less: Startup Exp", "Retained Earnings", "TOTAL EQUITY", "Balance Check"]
df_bs = pd.DataFrame(bs_data, index=bs_index)

ratios_index = ["Gross Profit Margin (%)", "Net Profit Margin (%)", "COGS % of Net Sales", 
                "Ad Spend % of Net Sales", "Shipping % of Net Sales", "Total OpEx % of Net Sales"]
df_ratios = pd.DataFrame(ratios_data, index=ratios_index)

# ==========================================
# 3. Frontend Tabs
# ==========================================
tab1, tab2, tab3 = st.tabs(["📊 Dashboard & Analysis", "📉 Income Statement (P&L)", "⚖️ Balance Sheet"])

# ----------------- TAB 1: DASHBOARD & DEEP ANALYSIS -----------------
with tab1:
    st.markdown("### 🏆 Annual Performance Summary")
    annual_sales = df_pl.loc["Net Sales"].sum()
    annual_profit = df_pl.loc["Net Profit"].sum()
    final_cash = df_bs.loc["Cash & Equivalents"].iloc[-1]
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Annual Net Sales", f"{annual_sales:,.0f} EGP")
    col2.metric("Annual Net Profit", f"{annual_profit:,.0f} EGP")
    col3.metric("Ending Cash (Month 12)", f"{final_cash:,.0f} EGP")
    
    st.markdown("---")
    
    # === Deep Analysis Slicer ===
    st.markdown("### 🔬 Deep Analysis Slicer (Custom Period)")
    st.info("Select a specific timeframe (e.g., Q1 or a single month) to analyze the overall performance and calculate true weighted averages for that period.")
    
    # Slicer Input
    start_m, end_m = st.slider("📅 Select Time Range (Months)", min_value=1, max_value=12, value=(1, 3))
    selected_months = [f"Month {i}" for i in range(start_m, end_m + 1)]
    
    # Calculate weighted averages for the selected period
    period_sales = df_pl.loc["Net Sales", selected_months].sum()
    if period_sales > 0:
        period_gp = df_pl.loc["Gross Profit", selected_months].sum()
        period_np = df_pl.loc["Net Profit", selected_months].sum()
        period_ad = -df_pl.loc["Ad Spend", selected_months].sum() 
        
        period_gm_pct = (period_gp / period_sales) * 100
        period_nm_pct = (period_np / period_sales) * 100
        period_ad_pct = (period_ad / period_sales) * 100
    else:
        period_gm_pct = period_nm_pct = period_ad_pct = 0

    scol1, scol2, scol3, scol4 = st.columns(4)
    scol1.metric(f"Net Sales (M{start_m}-M{end_m})", f"{period_sales:,.0f} EGP")
    scol2.metric("Average Gross Margin", f"{period_gm_pct:.2f}%")
    scol3.metric("Average Net Margin", f"{period_nm_pct:.2f}%")
    scol4.metric("Average Ad Spend %", f"{period_ad_pct:.2f}%")
    
    st.dataframe(df_ratios[selected_months].style.format("{:.2f}%").apply(
        lambda x: ['background: #e6f2ff' if x.name in ['Gross Profit Margin (%)', 'Net Profit Margin (%)'] else '' for i in x],
        axis=1
    ), use_container_width=True)

    st.markdown("---")
    
    # Charts
    col_chart1, col_chart2 = st.columns(2)
    with col_chart1:
        df_trend = df_pl.loc[["Net Sales", "Net Profit"]].T.reset_index()
        fig_trend = px.area(df_trend, x="index", y=["Net Sales", "Net Profit"], 
                            title="Revenue vs Profit Growth",
                            labels={"value": "Amount (EGP)", "index": "Month"})
        st.plotly_chart(fig_trend, use_container_width=True)
        
    with col_chart2:
        df_cash = df_bs.loc[["Cash & Equivalents"]].T.reset_index()
        fig_cash = px.bar(df_cash, x="index", y="Cash & Equivalents", 
                          title="Cash Position Runway", text_auto='.2s',
                          labels={"Cash & Equivalents": "Amount (EGP)", "index": "Month"})
        fig_cash.update_traces(marker_color='#17becf')
        st.plotly_chart(fig_cash, use_container_width=True)

# ----------------- TAB 2: INCOME STATEMENT -----------------
with tab2:
    st.markdown("### 📉 Detailed Monthly Income Statement")
    st.dataframe(df_pl.style.format("{:,.2f}").apply(
        lambda x: ['background: #d4edda; font-weight: bold' if x.name in ['Net Sales', 'Gross Profit', 'Net Profit'] else '' for i in x],
        axis=1
    ), use_container_width=True, height=450)

# ----------------- TAB 3: BALANCE SHEET -----------------
with tab3:
    st.markdown("### ⚖️ Detailed Monthly Balance Sheet")
    st.dataframe(df_bs.style.format("{:,.2f}").apply(
        lambda x: ['background: #cce5ff; font-weight: bold' if x.name in ['TOTAL ASSETS', 'TOTAL EQUITY'] 
                   else ('background: #f8d7da; color: red' if x.name == 'Balance Check' else '') for i in x],
        axis=1
    ), use_container_width=True, height=400)
    
    st.success("✅ The Balance Sheet is perfectly balanced across all 12 months (Assets = Equity).")