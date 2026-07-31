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
    sidebar_brand,
)

apply_page_config("SDM", "👥")
sidebar_brand()
page_header(
    "Sumber Daya Manusia",
    "Profil dosen, kualifikasi, jabatan akademik, sertifikasi, BKD, beban mengajar, dan proyeksi pensiun.",
    "👥",
)
demo_notice()

required = {
    "ID SDM",
    "Nama",
    "Program Studi",
    "Status",
    "Pendidikan",
    "Jabatan Akademik",
    "Sertifikasi",
    "Status BKD",
    "Beban SKS",
    "Tahun Pensiun",
}
df = dataset_from_sidebar(
    "Unggah data SDM",
    "data_sdm.csv",
    required,
    key="upload_sdm",
)

for col in ["Beban SKS", "Tahun Pensiun"]:
    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

with st.sidebar:
    st.markdown("---")
    programs = sorted(df["Program Studi"].unique())
    statuses = sorted(df["Status"].unique())
    selected_programs = st.multiselect("Program Studi", programs, default=programs)
    selected_statuses = st.multiselect("Status", statuses, default=statuses)

filtered = df[
    df["Program Studi"].isin(selected_programs)
    & df["Status"].isin(selected_statuses)
].copy()

if filtered.empty:
    st.warning("Tidak ada data sesuai filter.")
    st.stop()

total = len(filtered)
tetap = int((filtered["Status"] == "Dosen Tetap").sum())
s3 = int((filtered["Pendidikan"] == "S3").sum())
certified = int((filtered["Sertifikasi"] == "Sudah").sum())
bkd_ok = int((filtered["Status BKD"] == "Memenuhi").sum())
avg_load = filtered["Beban SKS"].mean()

cols = st.columns(6)
cols[0].metric("Total Dosen", number(total))
cols[1].metric("Dosen Tetap", number(tetap))
cols[2].metric("Bergelar S3", f"{percentage(s3, total):.1f}%")
cols[3].metric("Tersertifikasi", f"{percentage(certified, total):.1f}%")
cols[4].metric("BKD Memenuhi", f"{percentage(bkd_ok, total):.1f}%")
cols[5].metric("Rata-rata Beban", f"{avg_load:.1f} SKS")

tab1, tab2, tab3 = st.tabs(["Profil SDM", "Agenda Pengembangan", "Data & Ekspor"])

with tab1:
    left, right = st.columns(2)

    with left:
        by_program = filtered.groupby(
            ["Program Studi", "Status"], as_index=False
        ).size()
        fig = px.bar(
            by_program,
            x="Program Studi",
            y="size",
            color="Status",
            barmode="group",
            text_auto=True,
            labels={"size": "Jumlah"},
            title="Dosen per Program Studi",
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        by_rank = filtered.groupby("Jabatan Akademik", as_index=False).size()
        fig = px.pie(
            by_rank,
            names="Jabatan Akademik",
            values="size",
            hole=.45,
            title="Komposisi Jabatan Akademik",
        )
        st.plotly_chart(fig, use_container_width=True)

    education = filtered.groupby(
        ["Program Studi", "Pendidikan"], as_index=False
    ).size()
    fig = px.bar(
        education,
        x="Program Studi",
        y="size",
        color="Pendidikan",
        barmode="stack",
        text_auto=True,
        labels={"size": "Jumlah"},
        title="Kualifikasi Pendidikan",
    )
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    current_year = pd.Timestamp.today().year
    action = filtered[
        (filtered["Sertifikasi"] != "Sudah")
        | (filtered["Status BKD"] != "Memenuhi")
        | (filtered["Jabatan Akademik"] == "Tenaga Pengajar")
        | (filtered["Tahun Pensiun"] <= current_year + 3)
        | (filtered["Beban SKS"] > 16)
    ].copy()

    def agenda(row):
        items = []
        if row["Sertifikasi"] != "Sudah":
            items.append("Percepatan sertifikasi")
        if row["Status BKD"] != "Memenuhi":
            items.append("Tindak lanjut BKD")
        if row["Jabatan Akademik"] == "Tenaga Pengajar":
            items.append("Pengusulan jabatan akademik")
        if row["Tahun Pensiun"] <= current_year + 3:
            items.append("Suksesi/rekrutmen")
        if row["Beban SKS"] > 16:
            items.append("Redistribusi beban")
        return "; ".join(items)

    action["Agenda"] = action.apply(agenda, axis=1)

    if action.empty:
        st.success("Tidak ada agenda SDM prioritas berdasarkan aturan simulasi.")
    else:
        st.dataframe(
            action[
                [
                    "ID SDM",
                    "Nama",
                    "Program Studi",
                    "Status",
                    "Pendidikan",
                    "Jabatan Akademik",
                    "Sertifikasi",
                    "Status BKD",
                    "Beban SKS",
                    "Tahun Pensiun",
                    "Agenda",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )

with tab3:
    st.dataframe(filtered, use_container_width=True, hide_index=True)
    download_csv(filtered, "data_sdm_terfilter.csv")
