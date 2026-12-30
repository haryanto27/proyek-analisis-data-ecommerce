import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import seaborn as sns
import streamlit as st

# Konfigurasi halaman Streamlit
st.set_page_config(
    page_title="E-Commerce Data Analysis Dashboard",
    page_icon="🛒",
    layout="wide",
)

sns.set_theme(style="whitegrid")


@st.cache_data
def load_data():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(base_dir, "main_data.csv")
    df = pd.read_csv(file_path)
    df["order_purchase_timestamp"] = pd.to_datetime(df["order_purchase_timestamp"])
    df["order_delivered_customer_date"] = pd.to_datetime(df["order_delivered_customer_date"])
    df["order_estimated_delivery_date"] = pd.to_datetime(df["order_estimated_delivery_date"])
    return df


main_df = load_data()

# ==================== SIDEBAR FILTER ====================
with st.sidebar:
    st.title("🛒 E-Commerce Analytics")
    st.markdown("Filter interaktif untuk mengeksplorasi performa penjualan, pengiriman, dan segmen pelanggan.")

    min_date = main_df["order_purchase_timestamp"].min().date()
    max_date = main_df["order_purchase_timestamp"].max().date()

    date_range = st.date_input(
        "Rentang Tanggal Pembelian",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    all_states = sorted(main_df["customer_state"].dropna().unique().tolist())
    selected_states = st.multiselect(
        "Pilih Negara Bagian (State)",
        options=all_states,
        default=[],
        placeholder="Semua State (Default)",
    )

# Terapkan filter tanggal & state secara aman
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

filtered_df = main_df[
    (main_df["order_purchase_timestamp"].dt.date >= start_date)
    & (main_df["order_purchase_timestamp"].dt.date <= end_date)
].copy()

if selected_states:
    filtered_df = filtered_df[filtered_df["customer_state"].isin(selected_states)]

# ==================== HEADER & KPI METRICS ====================
st.title("📊 Dashboard Analisis Data E-Commerce (2017–2018)")
st.caption(f"Periode Aktif: **{start_date}** s.d. **{end_date}** | Wilayah: **{', '.join(selected_states) if selected_states else 'Seluruh Negara Bagian (Brasil)'}**")

if filtered_df.empty:
    st.warning("Tidak ada data transaksi pada kombinasi filter yang dipilih. Silakan ubah rentang tanggal atau filter wilayah.")
    st.stop()

total_revenue = filtered_df["price"].sum()
total_orders = filtered_df["order_id"].nunique()
total_customers = filtered_df["customer_unique_id"].nunique()

delivered_orders = (
    filtered_df[filtered_df["order_status"] == "delivered"]
    .drop_duplicates(subset=["order_id"])
    .dropna(subset=["delivery_delay_days"])
)
on_time_rate = (
    (delivered_orders["delivery_status"] == "Tepat Waktu").mean() * 100
    if not delivered_orders.empty
    else 0.0
)
avg_review = (
    filtered_df.drop_duplicates(subset=["order_id"])["review_score"].mean()
)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Pendapatan (Revenue)", f"R$ {total_revenue:,.2f}")
col2.metric("Total Pesanan Unik", f"{total_orders:,}")
col3.metric("Ketepatan Pengiriman", f"{on_time_rate:.2f}%")
col4.metric("Rata-Rata Skor Ulasan", f"{avg_review:.2f} / 5.00")

st.divider()

# ==================== TABS VISUALISASI ====================
tab1, tab2, tab3 = st.tabs([
    "1️⃣ Kategori Produk & Tren Bulanan",
    "2️⃣ Ketepatan Pengiriman & Ulasan",
    "3️⃣ Geografis & Segmentasi RFM",
])

# --- TAB 1: PRODUK & TREN ---
with tab1:
    st.subheader("Tren Pendapatan & Pesanan Bulanan")
    monthly_df = (
        filtered_df.groupby("order_month", as_index=False)
        .agg(total_revenue=("price", "sum"), total_orders=("order_id", "nunique"))
        .sort_values("order_month")
    )

    fig_trend, ax_trend = plt.subplots(figsize=(12, 4))
    sns.lineplot(
        data=monthly_df,
        x="order_month",
        y="total_revenue",
        marker="o",
        linewidth=2.5,
        color="#1f77b4",
        ax=ax_trend,
    )
    ax_trend.set_xlabel("Bulan")
    ax_trend.set_ylabel("Total Pendapatan (R$)")
    ax_trend.tick_params(axis="x", rotation=45)
    ax_trend.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, pos: f"R$ {x/1e3:,.0f}K"))
    sns.despine()
    st.pyplot(fig_trend, use_container_width=True)

    st.subheader("Performa Kategori Produk (Tertinggi vs Terendah)")
    cat_df = (
        filtered_df.groupby("product_category_name_english", as_index=False)
        .agg(total_revenue=("price", "sum"), total_orders=("order_id", "nunique"))
        .sort_values(by="total_revenue", ascending=False)
    )

    c_left, c_right = st.columns(2)
    with c_left:
        st.markdown("**Top 10 Kategori Pendapatan Tertinggi**")
        top10 = cat_df.head(10)
        fig_top, ax_top = plt.subplots(figsize=(7, 5))
        colors_top = ["#1f77b4" if i < 3 else "#9ecae1" for i in range(len(top10))]
        sns.barplot(
            data=top10,
            x="total_revenue",
            y="product_category_name_english",
            hue="product_category_name_english",
            palette=colors_top,
            legend=False,
            ax=ax_top,
        )
        ax_top.set_xlabel("Total Pendapatan (R$)")
        ax_top.set_ylabel("")
        sns.despine()
        st.pyplot(fig_top, use_container_width=True)

    with c_right:
        st.markdown("**Bottom 10 Kategori Pendapatan Terendah**")
        bottom10 = cat_df.tail(10).sort_values(by="total_revenue", ascending=True)
        fig_bot, ax_bot = plt.subplots(figsize=(7, 5))
        colors_bot = ["#d9534f" if i < 3 else "#f4a582" for i in range(len(bottom10))]
        sns.barplot(
            data=bottom10,
            x="total_revenue",
            y="product_category_name_english",
            hue="product_category_name_english",
            palette=colors_bot,
            legend=False,
            ax=ax_bot,
        )
        ax_bot.set_xlabel("Total Pendapatan (R$)")
        ax_bot.set_ylabel("")
        sns.despine()
        st.pyplot(fig_bot, use_container_width=True)

# --- TAB 2: PENGIRIMAN & ULASAN ---
with tab2:
    st.subheader("Pengaruh Ketepatan Waktu Pengiriman terhadap Skor Ulasan")
    deliv_review_df = delivered_orders.dropna(subset=["review_score"]).copy()

    if deliv_review_df.empty:
        st.info("Data ulasan pesanan terkirim tidak tersedia pada filter ini.")
    else:
        col_d1, col_d2 = st.columns(2)
        summary_deliv = (
            deliv_review_df.groupby("delivery_status", as_index=False)
            .agg(order_count=("order_id", "count"), avg_review=("review_score", "mean"))
        )
        summary_deliv["pct"] = summary_deliv["order_count"] / summary_deliv["order_count"].sum() * 100

        with col_d1:
            fig_d1, ax_d1 = plt.subplots(figsize=(6, 4.2))
            sns.barplot(
                data=summary_deliv,
                x="delivery_status",
                y="pct",
                hue="delivery_status",
                palette={"Tepat Waktu": "#2ca02c", "Terlambat": "#d9534f"},
                legend=False,
                ax=ax_d1,
            )
            ax_d1.set_title("Proporsi Ketepatan Pengiriman (%)", fontweight="bold")
            ax_d1.set_xlabel("")
            ax_d1.set_ylabel("Persentase (%)")
            ax_d1.set_ylim(0, 108)
            for container in ax_d1.containers:
                ax_d1.bar_label(container, fmt="%.2f%%", padding=3, fontweight="bold")
            sns.despine()
            st.pyplot(fig_d1, use_container_width=True)

        with col_d2:
            bins = [-np.inf, 0, 3, 7, np.inf]
            labels = ["Tepat Waktu", "Terlambat 1–3 Hr", "Terlambat 4–7 Hr", "Terlambat > 7 Hr"]
            deliv_review_df["delay_bin"] = pd.cut(deliv_review_df["delivery_delay_days"], bins=bins, labels=labels)
            bin_summary = (
                deliv_review_df.groupby("delay_bin", observed=False, as_index=False)
                .agg(avg_score=("review_score", "mean"), count=("order_id", "count"))
            )

            fig_d2, ax_d2 = plt.subplots(figsize=(6, 4.2))
            sns.barplot(
                data=bin_summary,
                x="delay_bin",
                y="avg_score",
                hue="delay_bin",
                palette=["#2ca02c", "#f0ad4e", "#e67e22", "#d9534f"],
                legend=False,
                ax=ax_d2,
            )
            ax_d2.set_title("Skor Ulasan Berdasarkan Durasi Keterlambatan", fontweight="bold")
            ax_d2.set_xlabel("")
            ax_d2.set_ylabel("Rata-Rata Review Score")
            ax_d2.set_ylim(0, 5.3)
            for container in ax_d2.containers:
                ax_d2.bar_label(container, fmt="%.2f", padding=3, fontweight="bold")
            sns.despine()
            st.pyplot(fig_d2, use_container_width=True)

# --- TAB 3: GEOGRAFIS & RFM ---
with tab3:
    g_col1, g_col2 = st.columns([1.2, 1])

    with g_col1:
        st.subheader("Top 10 Negara Bagian Berdasarkan Pendapatan")
        state_df = (
            filtered_df.groupby("customer_state", as_index=False)
            .agg(total_revenue=("price", "sum"), unique_customers=("customer_unique_id", "nunique"))
            .sort_values(by="total_revenue", ascending=False)
            .head(10)
        )
        fig_st, ax_st = plt.subplots(figsize=(7, 4.5))
        sns.barplot(
            data=state_df,
            x="total_revenue",
            y="customer_state",
            hue="customer_state",
            palette="Blues_r",
            legend=False,
            ax=ax_st,
        )
        ax_st.set_xlabel("Total Pendapatan (R$)")
        ax_st.set_ylabel("State")
        sns.despine()
        st.pyplot(fig_st, use_container_width=True)

    with g_col2:
        st.subheader("Peta Sebaran Lokasi Pelanggan")
        map_df = (
            filtered_df[["customer_lat", "customer_lng"]]
            .dropna()
            .rename(columns={"customer_lat": "lat", "customer_lng": "lon"})
            .drop_duplicates()
        )
        if not map_df.empty:
            st.map(map_df.head(3000))
        else:
            st.info("Koordinat geografis tidak tersedia untuk filter ini.")

    st.subheader("Segmentasi Pelanggan (RFM Analysis)")
    rfm_base = (
        filtered_df.groupby(["order_id", "customer_unique_id", "order_purchase_timestamp"], as_index=False)
        .agg(order_revenue=("price", "sum"))
    )
    snap_date = rfm_base["order_purchase_timestamp"].max() + pd.Timedelta(days=1)
    rfm_table = (
        rfm_base.groupby("customer_unique_id", as_index=False)
        .agg(
            recency=("order_purchase_timestamp", lambda x: (snap_date - x.max()).days),
            frequency=("order_id", "nunique"),
            monetary=("order_revenue", "sum"),
        )
    )

    if len(rfm_table) >= 5:
        rfm_table["r_score"] = pd.qcut(rfm_table["recency"].rank(method="first"), q=5, labels=[5, 4, 3, 2, 1]).astype(int)
        rfm_table["f_score"] = np.where(rfm_table["frequency"] >= 3, 5, np.where(rfm_table["frequency"] == 2, 4, 2))
        rfm_table["m_score"] = pd.qcut(rfm_table["monetary"].rank(method="first"), q=5, labels=[1, 2, 3, 4, 5]).astype(int)

        def get_segment(r):
            if r["r_score"] >= 4 and r["f_score"] >= 4 and r["m_score"] >= 4:
                return "Champions"
            elif r["f_score"] >= 4:
                return "Loyal Customers"
            elif r["r_score"] >= 4 and r["m_score"] >= 4:
                return "High-Value Recent"
            elif r["r_score"] >= 4:
                return "Recent One-Time Buyers"
            elif r["r_score"] == 3:
                return "Need Attention"
            return "Hibernating / At Risk"

        rfm_table["Segment"] = rfm_table.apply(get_segment, axis=1)
        seg_summary = (
            rfm_table.groupby("Segment", as_index=False)
            .agg(
                Jumlah_Pelanggan=("customer_unique_id", "count"),
                Rata2_Recency_Hari=("recency", "mean"),
                Rata2_Frequency=("frequency", "mean"),
                Rata2_Monetary=("monetary", "mean"),
            )
            .sort_values(by="Jumlah_Pelanggan", ascending=False)
        )

        r_col1, r_col2 = st.columns([1.2, 1])
        with r_col1:
            fig_rfm, ax_rfm = plt.subplots(figsize=(7, 4))
            sns.barplot(
                data=seg_summary,
                x="Jumlah_Pelanggan",
                y="Segment",
                hue="Segment",
                palette="Blues_r",
                legend=False,
                ax=ax_rfm,
            )
            ax_rfm.set_xlabel("Jumlah Pelanggan Unik")
            ax_rfm.set_ylabel("")
            sns.despine()
            st.pyplot(fig_rfm, use_container_width=True)
        with r_col2:
            st.dataframe(
                seg_summary.style.format({
                    "Jumlah_Pelanggan": "{:,}",
                    "Rata2_Recency_Hari": "{:.1f}",
                    "Rata2_Frequency": "{:.2f}",
                    "Rata2_Monetary": "R$ {:,.2f}",
                }),
                use_container_width=True,
                hide_index=True,
            )
    else:
        st.info("Jumlah pelanggan unik terlalu sedikit untuk perhitungan kuantil RFM pada filter ini.")