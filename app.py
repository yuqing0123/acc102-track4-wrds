import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# 页面设置
st.set_page_config(page_title="ACC102 Track4 - Financial Analyzer", layout="wide")
st.title("📊 ACC102 Track4: WRDS Financial Dashboard")
st.subheader("西交利物浦大学 · 经济与金融专业")

# 读取并处理数据（和你之前的Notebook逻辑完全一致）
@st.cache_data
def load_data():
    df = pd.read_csv("financial_data.csv")
    df = df.dropna(subset=["SALE", "NI", "AT", "SEQ"])
    df["year"] = pd.to_datetime(df["DATADATE"], format="%Y%m%d").dt.year
    df["ROE"] = df["NI"] / df["SEQ"]
    df["ROA"] = df["NI"] / df["AT"]
    df["Profit_Margin"] = df["NI"] / df["SALE"]
    return df

df = load_data()

# 侧边栏筛选器
st.sidebar.header("⚙️ 筛选设置")
selected_companies = st.sidebar.multiselect(
    "选择要分析的公司",
    options=df["TIC"].unique(),
    default=df["TIC"].unique()
)

min_year, max_year = int(df["year"].min()), int(df["year"].max())
year_range = st.sidebar.slider(
    "选择年份范围",
    min_value=min_year,
    max_value=max_year,
    value=(min_year, max_year)
)

# 应用筛选
filtered_df = df[
    (df["TIC"].isin(selected_companies)) &
    (df["year"].between(year_range[0], year_range[1]))
]

# 选择要展示的指标
metric = st.selectbox(
    "选择财务指标",
    ["ROE (净资产收益率)", "ROA (总资产收益率)", "Profit_Margin (销售净利率)"]
)
metric_col = metric.split(" ")[0]

# 展示数据表格
st.subheader("📋 筛选后的数据")
st.dataframe(filtered_df[["TIC", "year", metric_col]].round(4))

# 展示交互式折线图
st.subheader("📈 趋势对比图")
fig, ax = plt.subplots(figsize=(10, 5))
for company in selected_companies:
    company_data = filtered_df[filtered_df["TIC"] == company]
    ax.plot(company_data["year"], company_data[metric_col], marker="o", label=company)

ax.set_title(f"{metric} 趋势 ({year_range[0]}-{year_range[1]})")
ax.set_xlabel("年份")
ax.set_ylabel(metric)
ax.legend()
ax.grid(True)
st.pyplot(fig)

# 关键指标汇总
st.subheader("📊 指标汇总")
summary = filtered_df.groupby("TIC")[metric_col].agg(["mean", "min", "max"]).round(4)
st.dataframe(summary)