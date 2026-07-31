from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from utils import (
    apply_page_config,
    dataset_from_sidebar,
    demo_notice,
    download_csv,
    number,
    page_header,
    percentage,
    progress_status,
    sidebar_brand,
)

apply_page_config("PMB", "🎯")
sidebar_brand()
page_header(
    "Penerimaan Mahasiswa Baru",
    "Monitoring target, funnel penerimaan, efektivitas promosi, dan capaian program studi.",
    "🎯",
)
demo_notice()

required = {
    "Tahun",
    "Gelombang",
    "Program Studi",
    "Target",
    "Pendaftar",
    "Lulus Seleksi",
    "Registrasi",
    "Sumber Promosi",
    "Wilayah",
}
df = dataset_from_sidebar(
    "Unggah data PMB",
    "data_pmb_fiss.csv",
    required,
    key="upload_pmb",
)

for col in ["Tahun", "Target", "Pendaftar", "Lulus Seleksi", "Registrasi"]:
    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
df["Tahun"] = df["Tahun"].astype(int)

with st.sidebar:
    st.markdown("---")
    years = sorted(df["Tahun"].unique(), reverse=True)
    programs = sorted(df["Program Studi"].unique())
    waves = sorted(df["Gelombang"].unique())
    selected_year = st.selectbox("Tahun", years)
    selected_programs = st.multiselect("Program Studi", programs, default=programs)
    selected_waves = st.multiselect("Gelombang", waves, default=waves)

filtered = df[
    (df["Tahun"] == selected_year)
    & df["Program Studi"].isin(selected_programs)
    & df["Gelombang"].isin(selected_waves)
].copy()

if filtered.empty:
    st.warning("Tidak ada data sesuai filter.")
    st.stop()

targets = filtered.groupby(["Tahun", "Program Studi"], as_index=False)["Target"].max()
total_target = targets["Target"].sum()
total_pendaftar = filtered["Pendaftar"].sum()
total_lulus = filtered["Lulus Seleksi"].sum()
total_registrasi = filtered["Registrasi"].sum()
capaian = percentage(total_registrasi, total_target)
conversion = percentage(total_registrasi, total_pendaftar)

cols = st.columns(6)
cols[0].metric("Target", number(total_target))
cols[1].metric("Pendaftar", number(total_pendaftar))
cols[2].metric("Lulus Seleksi", number(total_lulus))
cols[3].metric("Registrasi", number(total_registrasi))
cols[4].metric("Capaian Target", f"{capaian:.1f}%")
cols[5].metric("Konversi", f"{conversion:.1f}%")

st.progress(min(capaian / 100, 1.0), text=f"Status: {progress_status(capaian)}")

program_activity = filtered.groupby("Program Studi", as_index=False).agg(
    Pendaftar=("Pendaftar", "sum"),
    Lulus_Seleksi=("Lulus Seleksi", "sum"),
    Registrasi=("Registrasi", "sum"),
)
program_summary = targets.groupby("Program Studi", as_index=False)["Target"].sum().merge(
    program_activity, on="Program Studi", how="left"
)
program_summary["Capaian (%)"] = (
    program_summary["Registrasi"]
    .div(program_summary["Target"].replace(0, pd.NA))
    .mul(100)
    .fillna(0)
    .round(1)
)
program_summary["Status"] = program_summary["Capaian (%)"].apply(progress_status)

tab1, tab2, tab3, tab4 = st.tabs(
    ["Ringkasan", "Funnel", "Efektivitas Promosi", "Data & Ekspor"]
)

with tab1:
    left, right = st.columns(2)
    with left:
        comparison = program_summary.melt(
            id_vars="Program Studi",
            value_vars=["Target", "Registrasi"],
            var_name="Indikator",
            value_name="Jumlah",
        )
        fig = px.bar(
            comparison,
            x="Program Studi",
            y="Jumlah",
            color="Indikator",
            barmode="group",
            text_auto=True,
        )
        fig.update_layout(legend_title_text="")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        fig = px.pie(
            program_summary,
            names="Program Studi",
            values="Registrasi",
            hole=.45,
            title="Komposisi Registrasi",
        )
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        program_summary.rename(columns={"Lulus_Seleksi": "Lulus Seleksi"}),
        use_container_width=True,
        hide_index=True,
    )

with tab2:
    funnel = pd.DataFrame(
        {
            "Tahap": ["Pendaftar", "Lulus Seleksi", "Registrasi"],
            "Jumlah": [total_pendaftar, total_lulus, total_registrasi],
        }
    )
    fig = px.funnel(funnel, x="Jumlah", y="Tahap")
    st.plotly_chart(fig, use_container_width=True)

    wave_summary = filtered.groupby("Gelombang", as_index=False).agg(
        Pendaftar=("Pendaftar", "sum"),
        Registrasi=("Registrasi", "sum"),
    )
    wave_long = wave_summary.melt(
        id_vars="Gelombang",
        value_vars=["Pendaftar", "Registrasi"],
        var_name="Indikator",
        value_name="Jumlah",
    )
    fig = px.line(
        wave_long,
        x="Gelombang",
        y="Jumlah",
        color="Indikator",
        markers=True,
    )
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    promo = filtered.groupby("Sumber Promosi", as_index=False).agg(
        Pendaftar=("Pendaftar", "sum"),
        Registrasi=("Registrasi", "sum"),
    )
    promo["Konversi (%)"] = (
        promo["Registrasi"]
        .div(promo["Pendaftar"].replace(0, pd.NA))
        .mul(100)
        .fillna(0)
        .round(1)
    )
    left, right = st.columns(2)
    with left:
        fig = px.bar(
            promo.sort_values("Registrasi", ascending=False),
            x="Sumber Promosi",
            y="Registrasi",
            text_auto=True,
            title="Registrasi berdasarkan Sumber Promosi",
        )
        st.plotly_chart(fig, use_container_width=True)
    with right:
        fig = px.bar(
            promo.sort_values("Konversi (%)", ascending=False),
            x="Sumber Promosi",
            y="Konversi (%)",
            text_auto=".1f",
            title="Konversi Pendaftar menjadi Registrasi",
        )
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(promo, use_container_width=True, hide_index=True)

with tab4:
    st.dataframe(filtered, use_container_width=True, hide_index=True)
    download_csv(filtered, "data_pmb_terfilter.csv")
