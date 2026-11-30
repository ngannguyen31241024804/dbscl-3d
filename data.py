"""Đọc và chuẩn bị dữ liệu. Không thay đổi số liệu gốc trong master.csv."""
from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent
SEASONS = ["đông xuân", "hè thu + thu đông", "cả năm"]

# Tọa độ XẤP XỈ (lon, lat) của trung tâm tỉnh – chỉ dùng cho bản đồ 3D tạm thời.
# Thay bằng GeoJSON/địa hình thật từ notebook khi có.
CENTROIDS = {
    "An Giang": (105.17, 10.52), "Kiên Giang": (105.00, 10.10), "Bạc Liêu": (105.72, 9.28),
    "Cà Mau": (105.15, 9.18), "Cần Thơ": (105.78, 10.03), "Hậu Giang": (105.64, 9.78),
    "Sóc Trăng": (105.97, 9.60), "Long An": (106.20, 10.60), "Bến Tre": (106.38, 10.24),
    "Trà Vinh": (106.34, 9.93), "Vĩnh Long": (105.97, 10.25), "Tiền Giang": (106.35, 10.36),
    "Đồng Tháp": (105.63, 10.46),
}


@st.cache_data
def load_master() -> pd.DataFrame:
    return pd.read_csv(ROOT / "data" / "master.csv")


@st.cache_data
def load_risk() -> pd.DataFrame | None:
    """Tùy chọn: data/risk_scores.csv gồm cột province, season, year, risk_score
    (xuất trực tiếp từ notebook) – khi có file, web dùng đúng điểm số đó."""
    p = ROOT / "data" / "risk_scores.csv"
    return pd.read_csv(p) if p.exists() else None


def apply_filters(df, years, season, provinces_new):
    m = (df.year.between(*years)) & (df.season == season) & (df.province_new.isin(provinces_new))
    out = df[m].copy()
    risk = load_risk()
    if risk is not None:
        out = out.merge(risk, on=["province", "season", "year"], how="left")
    return out


def province_summary(d: pd.DataFrame) -> pd.DataFrame:
    g = d.groupby(["province", "province_new"]).agg(
        production_t=("production_t", "mean"),
        yield_ta_ha=("yield_ta_ha", "mean"),
        yield_anomaly=("yield_anomaly", "mean"),
        worst_anomaly=("yield_anomaly", "min"),
        neg_share=("yield_anomaly", lambda s: (s.dropna() < 0).mean() * 100 if s.notna().any() else float("nan")),
        rain_anom_pct=("rain_anom_pct", "mean"),
        temp_anom_c=("temp_anom_c", "mean"),
        n=("yield_anomaly", "count"),
    ).reset_index()
    if "risk_score" in d:
        g = g.merge(d.groupby("province").risk_score.mean().rename("risk_score").reset_index(), on="province")
    return g
