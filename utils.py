from __future__ import annotations

import base64
from pathlib import Path
from typing import Iterable

import pandas as pd
import streamlit as st

APP_DIR = Path(__file__).resolve().parent
DATA_DIR = APP_DIR / "data"
ASSET_DIR = APP_DIR / "assets"


def find_logo_path() -> Path | None:
    if not ASSET_DIR.exists():
        return None

    preferred_names = [
        "logo_fiss_unpas.png",
        "logo_fiss_unpas.jpg",
        "logo_fiss_unpas.jpeg",
        "logo_fiss.png",
        "logo_unpas.png",
    ]

    for name in preferred_names:
        candidate = ASSET_DIR / name
        if candidate.is_file():
            return candidate

    for candidate in sorted(ASSET_DIR.iterdir()):
        if candidate.is_file() and candidate.suffix.lower() in {
            ".png", ".jpg", ".jpeg", ".webp"
        }:
            return candidate

    return None


def image_data_uri(path: Path) -> str:
    mime_type = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
    }.get(path.suffix.lower(), "image/png")

    encoded = base64.b64encode(path.read_bytes()).decode("utf-8")
    return f"data:{mime_type};base64,{encoded}"


def apply_page_config(title: str, icon: str = "🎓") -> None:
    st.set_page_config(
        page_title=f"{title} | FISS Executive Dashboard",
        page_icon=icon,
        layout="wide",
        initial_sidebar_state="expanded",
    )


def apply_branding() -> None:
    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 1.4rem;
            padding-bottom: 2.5rem;
        }

        [data-testid="stSidebar"] {
            border-right: 1px solid #dbe4ee;
        }

        .fiss-header-wrap {
            display: flex;
            align-items: center;
            gap: 20px;
            width: 100%;
            margin-bottom: 1rem;
            overflow: visible;
        }

        .fiss-header-logo-box {
            flex: 0 0 135px;
            width: 135px;
            min-width: 135px;
            padding: 6px 10px;
            display: flex;
            align-items: center;
            justify-content: center;
            overflow: visible;
            box-sizing: border-box;
        }

        .fiss-header-logo {
            display: block;
            width: 100%;
            height: auto;
            max-height: 130px;
            object-fit: contain;
            object-position: center;
        }

        .fiss-banner {
            flex: 1 1 auto;
            min-width: 0;
            background: linear-gradient(
                100deg,
                #163a5f 0%,
                #245b87 62%,
                #c59a3d 100%
            );
            padding: 1.25rem 1.5rem;
            border-radius: 16px;
            color: white;
            margin: 0;
        }

        .fiss-banner h1 {
            margin: 0;
            font-size: 2rem;
        }

        .fiss-banner p {
            margin: .35rem 0 0 0;
            opacity: .92;
        }

        .notice-box {
            border-left: 5px solid #c59a3d;
            background: #fff8e8;
            padding: .9rem 1rem;
            border-radius: 8px;
            margin: .5rem 0 1rem 0;
        }

        .priority-box {
            border-left: 5px solid #b42318;
            background: #fff1f0;
            padding: .8rem 1rem;
            border-radius: 8px;
            margin-bottom: .6rem;
        }

        .success-box {
            border-left: 5px solid #067647;
            background: #ecfdf3;
            padding: .8rem 1rem;
            border-radius: 8px;
            margin-bottom: .6rem;
        }

        .small-muted {
            color: #667085;
            font-size: .9rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_header(title: str, subtitle: str, icon: str = "🎓") -> None:
    apply_branding()
    logo_path = find_logo_path()

    if logo_path is not None:
        logo_uri = image_data_uri(logo_path)
        st.markdown(
            f"""
            <div class="fiss-header-wrap">
                <div class="fiss-header-logo-box">
                    <img
                        src="{logo_uri}"
                        class="fiss-header-logo"
                        alt="Logo FISS UNPAS"
                    />
                </div>
                <div class="fiss-banner">
                    <h1>{icon} {title}</h1>
                    <p>{subtitle}</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
            <div class="fiss-banner">
                <h1>{icon} {title}</h1>
                <p>{subtitle}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def demo_notice() -> None:
    st.markdown(
        """
        <div class="notice-box">
        <strong>Mode demonstrasi.</strong> Seluruh angka bawaan merupakan
        data simulasi untuk menguji sistem. Ganti dengan data resmi setelah
        definisi indikator, penanggung jawab, dan hak akses disepakati.
        </div>
        """,
        unsafe_allow_html=True,
    )


@st.cache_data
def read_default_csv(
    filename: str,
    parse_dates: Iterable[str] | None = None,
) -> pd.DataFrame:
    path = DATA_DIR / filename
    return pd.read_csv(path, parse_dates=list(parse_dates or []))


def read_uploaded_file(uploaded_file) -> pd.DataFrame:
    name = uploaded_file.name.lower()

    if name.endswith(".csv"):
        return pd.read_csv(uploaded_file)

    if name.endswith(".xlsx") or name.endswith(".xls"):
        return pd.read_excel(uploaded_file)

    raise ValueError("Format yang didukung adalah CSV, XLSX, dan XLS.")


def dataset_from_sidebar(
    label: str,
    default_filename: str,
    required_columns: set[str],
    key: str,
    parse_dates: Iterable[str] | None = None,
) -> pd.DataFrame:
    with st.sidebar:
        st.markdown("---")
        st.subheader("Sumber Data")
        uploaded = st.file_uploader(
            label,
            type=["csv", "xlsx", "xls"],
            key=key,
            help="Nama kolom harus mengikuti template data bawaan.",
        )
        st.caption(f"Data bawaan: data/{default_filename}")

    try:
        if uploaded is None:
            df = read_default_csv(
                default_filename,
                parse_dates=parse_dates,
            ).copy()
        else:
            df = read_uploaded_file(uploaded)

            for column in parse_dates or []:
                if column in df.columns:
                    df[column] = pd.to_datetime(
                        df[column],
                        errors="coerce",
                    )
    except Exception as exc:
        st.error(f"Data tidak dapat dibaca: {exc}")
        st.stop()

    missing = sorted(required_columns - set(df.columns))

    if missing:
        st.error("Kolom wajib belum tersedia: " + ", ".join(missing))
        st.stop()

    return df


def rupiah(value: float) -> str:
    return "Rp" + f"{float(value):,.0f}".replace(",", ".")


def number(value: float) -> str:
    return f"{float(value):,.0f}".replace(",", ".")


def percentage(numerator: float, denominator: float) -> float:
    if not denominator:
        return 0.0

    return float(numerator) / float(denominator) * 100


def progress_status(value: float) -> str:
    if value >= 100:
        return "Tercapai"

    if value >= 80:
        return "Baik"

    if value >= 60:
        return "Perlu percepatan"

    return "Prioritas"


def download_csv(
    df: pd.DataFrame,
    filename: str,
    label: str = "Unduh data CSV",
) -> None:
    st.download_button(
        label=label,
        data=df.to_csv(index=False).encode("utf-8-sig"),
        file_name=filename,
        mime="text/csv",
    )


def sidebar_brand() -> None:
    logo_path = find_logo_path()

    with st.sidebar:
        if logo_path is not None:
            st.image(str(logo_path), use_container_width=True)
        else:
            st.warning(
                "Logo belum ditemukan. Masukkan file PNG/JPG ke folder assets."
            )

        st.markdown("## FISS Executive Dashboard")
        st.caption("Fakultas Ilmu Seni dan Sastra")
        st.info("Gunakan menu di atas untuk berpindah modul.")
