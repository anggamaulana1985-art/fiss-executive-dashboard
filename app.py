from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from utils import (
    apply_page_config,
    demo_notice,
    number,
    page_header,
    percentage,
    read_default_csv,
    rupiah,
    sidebar_brand,
)

apply_page_config("Executive Summary", "📊")
sidebar_brand()
page_header(
    "FISS Executive Dashboard",
    "Ringkasan kinerja strategis untuk mendukung keputusan pimpinan fakultas.",
    "📊",
)
demo_notice()

pmb = read_default_csv("data_pmb_fiss.csv")
rkat = read_default_csv("data_rkat.csv")
sdm = read_default_csv("data_sdm.csv")
akademik = read_default_csv("data_akademik.csv")
tridarma = read_default_csv("data_tridarma.csv")
akreditasi = read_default_csv("data_akreditasi.csv", parse_dates=["Berlaku Sampai"])

all_years = sorted(
    set(pmb["Tahun"])
    | set(rkat["Tahun"])
    | set(akademik["Tahun"])
    | set(tridarma["Tahun"]),
    reverse=True,
)

with st.sidebar:
    st.markdown("---")
    selected_year = st.selectbox("Tahun Dashboard", all_years, index=0)

pmb_y = pmb[pmb["Tahun"] == selected_year].copy()
rkat_y = rkat[rkat["Tahun"] == selected_year].copy()
akad_y = akademik[akademik["Tahun"] == selected_year].copy()
tri_y = tridarma[tridarma["Tahun"] == selected_year].copy()

program_targets = (
    pmb_y.groupby("Program Studi", as_index=False)["Target"].max()
    if not pmb_y.empty
    else pd.DataFrame(columns=["Program Studi", "Target"])
)
pmb_target = program_targets["Target"].sum()
pmb_registrasi = pmb_y["Registrasi"].sum()
pmb_capaian = percentage(pmb_registrasi, pmb_target)

pagu = rkat_y["Pagu"].sum()
realisasi = rkat_y["Realisasi"].sum()
serapan = percentage(realisasi, pagu)

mahasiswa_aktif = akad_y["Mahasiswa Aktif"].sum()
risiko_do = akad_y["Risiko DO"].sum()

dosen_tetap = int((sdm["Status"] == "Dosen Tetap").sum())
dosen_s3 = int((sdm["Pendidikan"] == "S3").sum())

publikasi = int(tri_y["Publikasi Sinta"].sum() + tri_y["Publikasi Scopus"].sum())
hki = int(tri_y["HKI"].sum())

akreditasi["Sisa Hari"] = (
    akreditasi["Berlaku Sampai"] - pd.Timestamp.today().normalize()
).dt.days
akreditasi_mendesak = int((akreditasi["Sisa Hari"] <= 365).sum())
iku_total = akreditasi["Total IKU"].sum()
iku_tercapai = akreditasi["IKU Tercapai"].sum()
iku_capaian = percentage(iku_tercapai, iku_total)

cols = st.columns(6)
cols[0].metric("Capaian PMB", f"{pmb_capaian:.1f}%", f"{number(pmb_registrasi)} registrasi")
cols[1].metric("Serapan Anggaran", f"{serapan:.1f}%", rupiah(realisasi))
cols[2].metric("Mahasiswa Aktif", number(mahasiswa_aktif), f"{number(risiko_do)} risiko DO")
cols[3].metric("Dosen Tetap", number(dosen_tetap), f"{number(dosen_s3)} bergelar S3")
cols[4].metric("Publikasi & HKI", number(publikasi + hki), f"{number(publikasi)} publikasi")
cols[5].metric("Capaian IKU", f"{iku_capaian:.1f}%", f"{akreditasi_mendesak} akreditasi mendesak")

st.markdown("### Gambaran Kinerja per Program Studi")

pmb_program = pmb_y.groupby("Program Studi", as_index=False).agg(
    Registrasi=("Registrasi", "sum")
)
pmb_program = pmb_program.merge(program_targets, on="Program Studi", how="left")
pmb_program["Capaian PMB (%)"] = (
    pmb_program["Registrasi"]
    .div(pmb_program["Target"].replace(0, pd.NA))
    .mul(100)
    .fillna(0)
)

akad_program = akad_y[
    ["Program Studi", "Mahasiswa Aktif", "Risiko DO", "Lulus Tepat Waktu (%)"]
].copy()

rkat_program = rkat_y.groupby("Unit", as_index=False).agg(
    Pagu=("Pagu", "sum"),
    Realisasi=("Realisasi", "sum"),
)
rkat_program["Serapan (%)"] = (
    rkat_program["Realisasi"]
    .div(rkat_program["Pagu"].replace(0, pd.NA))
    .mul(100)
    .fillna(0)
)
rkat_program = rkat_program.rename(columns={"Unit": "Program Studi"})

overview = (
    pmb_program.merge(akad_program, on="Program Studi", how="outer")
    .merge(
        rkat_program[["Program Studi", "Serapan (%)"]],
        on="Program Studi",
        how="left",
    )
)
overview = overview[overview["Program Studi"] != "Fakultas"].fillna(0)

chart_df = overview.melt(
    id_vars="Program Studi",
    value_vars=["Capaian PMB (%)", "Serapan (%)", "Lulus Tepat Waktu (%)"],
    var_name="Indikator",
    value_name="Persentase",
)

left, right = st.columns([1.5, 1])

with left:
    fig = px.bar(
        chart_df,
        x="Program Studi",
        y="Persentase",
        color="Indikator",
        barmode="group",
        text_auto=".1f",
        range_y=[0, max(110, chart_df["Persentase"].max() + 10)],
    )
    fig.update_layout(legend_title_text="")
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.markdown("#### Agenda Prioritas Otomatis")
    alerts: list[str] = []

    if pmb_capaian < 50:
        alerts.append(
            f"Capaian PMB baru {pmb_capaian:.1f}%. Promosi digital dan tindak lanjut calon mahasiswa perlu dipercepat."
        )
    if serapan < 50:
        alerts.append(
            f"Serapan anggaran berada pada {serapan:.1f}%. Periksa kegiatan yang belum dimulai atau terlambat."
        )
    if mahasiswa_aktif and percentage(risiko_do, mahasiswa_aktif) >= 3:
        alerts.append(
            f"Terdapat {number(risiko_do)} mahasiswa berisiko DO. Perlu daftar tindak lanjut per program studi."
        )
    if akreditasi_mendesak:
        alerts.append(
            f"{akreditasi_mendesak} program studi memiliki masa akreditasi kurang dari atau sama dengan satu tahun."
        )
    if iku_capaian < 80:
        alerts.append(
            f"Capaian IKU baru {iku_capaian:.1f}%. Fokuskan sumber daya pada indikator yang belum tercapai."
        )

    if alerts:
        for item in alerts:
            st.markdown(f'<div class="priority-box">{item}</div>', unsafe_allow_html=True)
    else:
        st.markdown(
            '<div class="success-box">Seluruh indikator utama berada dalam rentang pemantauan normal.</div>',
            unsafe_allow_html=True,
        )

st.markdown("### Ringkasan Anggaran")
budget_cols = st.columns(3)
budget_cols[0].metric("Total Pagu", rupiah(pagu))
budget_cols[1].metric("Realisasi", rupiah(realisasi))
budget_cols[2].metric("Sisa Anggaran", rupiah(pagu - realisasi))

st.dataframe(
    overview[
        [
            "Program Studi",
            "Target",
            "Registrasi",
            "Capaian PMB (%)",
            "Mahasiswa Aktif",
            "Risiko DO",
            "Lulus Tepat Waktu (%)",
            "Serapan (%)",
        ]
    ].round(1),
    use_container_width=True,
    hide_index=True,
)

st.caption(
    "Gunakan menu sidebar untuk membuka analisis lengkap setiap bidang. "
    "Executive Summary membaca data bawaan dari seluruh modul."
)
