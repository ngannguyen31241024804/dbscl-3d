"""Các hàm trả về figure Plotly. Nhận DataFrame đã lọc."""
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from data import CENTROIDS

GREEN, RED, GREY = "#1b6b4a", "#b23a2e", "#8a8f87"
LAYOUT = dict(template="plotly_white", font=dict(family="Georgia, serif"),
              margin=dict(l=10, r=10, t=50, b=10), paper_bgcolor="rgba(0,0,0,0)")


def map3d(summ, metric="production_t", title=""):
    """Bản đồ 3D tạm thời: cột 3D tại tâm tỉnh. Chiều cao = sản lượng, màu = chênh lệch năng suất."""
    fig = go.Figure()
    s = summ.dropna(subset=[metric]).copy()
    top = s[metric].max() or 1
    for _, r in s.iterrows():
        lon, lat = CENTROIDS[r.province]
        h = r[metric] / top
        fig.add_trace(go.Scatter3d(x=[lon, lon], y=[lat, lat], z=[0, h], mode="lines",
                                   line=dict(width=14, color=[r.yield_anomaly] * 2 if np.isfinite(r.yield_anomaly) else [0, 0],
                                             colorscale="RdYlGn", cmin=-5, cmax=5),
                                   hovertemplate=f"<b>{r.province}</b><br>Sản lượng TB: {r.production_t:,.0f} t<br>"
                                                 f"Chênh lệch năng suất TB: {r.yield_anomaly:+.2f}<extra></extra>",
                                   showlegend=False))
        fig.add_trace(go.Scatter3d(x=[lon], y=[lat], z=[h], mode="text", text=[r.province],
                                   textposition="top center", showlegend=False, hoverinfo="skip"))
    fig.update_layout(**LAYOUT, height=520, title=title,
                      scene=dict(xaxis_title="Kinh độ", yaxis_title="Vĩ độ", zaxis=dict(title="Sản lượng (chuẩn hóa)", showticklabels=False),
                                 aspectmode="manual", aspectratio=dict(x=1.3, y=1, z=0.6),
                                 camera=dict(eye=dict(x=1.4, y=-1.6, z=0.9))))
    return fig


def ranking(summ):
    col, label = ("risk_score", "Risk score (từ notebook)") if "risk_score" in summ else ("yield_anomaly", "Chênh lệch năng suất TB (tạ/ha)")
    s = summ.dropna(subset=[col]).sort_values(col, ascending=(col == "yield_anomaly"))
    fig = px.bar(s, x=col, y="province", orientation="h", color=col,
                 color_continuous_scale="RdYlGn" if col == "yield_anomaly" else "Reds",
                 labels={col: label, "province": ""}, hover_data={"worst_anomaly": ":.1f", "neg_share": ":.0f"})
    fig.update_layout(**LAYOUT, height=420, title=f"Xếp hạng tỉnh – {label}", coloraxis_showscale=False,
                      yaxis=dict(autorange="reversed"))
    return fig


def climate(d):
    c = d.dropna(subset=["rain_mm"])
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.08,
                        subplot_titles=("Lượng mưa lệch so với chuẩn (%)", "Nhiệt độ lệch so với chuẩn (°C)"))
    g = c.groupby("year")[["rain_anom_pct", "temp_anom_c"]].mean().reset_index()
    fig.add_bar(x=g.year, y=g.rain_anom_pct, marker_color=np.where(g.rain_anom_pct >= 0, "#3b7ea1", "#c98b3c"), row=1, col=1)
    fig.add_bar(x=g.year, y=g.temp_anom_c, marker_color=np.where(g.temp_anom_c >= 0, RED, "#3b7ea1"), row=2, col=1)
    fig.update_layout(**LAYOUT, height=460, showlegend=False, title="Khí hậu (trung bình các tỉnh đã chọn)")
    return fig


def yield_lines(d):
    fig = px.line(d.dropna(subset=["yield_ta_ha"]), x="year", y="yield_ta_ha", color="province", markers=True,
                  labels={"yield_ta_ha": "Năng suất (tạ/ha)", "year": "", "province": "Tỉnh"})
    fig.update_layout(**LAYOUT, height=440, title="Năng suất lúa theo năm", legend=dict(orientation="h", y=-0.2))
    return fig


def climate_vs_yield(d):
    c = d.dropna(subset=["rain_anom_pct", "yield_anomaly"])
    fig = px.scatter(c, x="rain_anom_pct", y="yield_anomaly", color="temp_anom_c", color_continuous_scale="RdBu_r",
                     hover_data=["province", "year"],
                     labels={"rain_anom_pct": "Mưa lệch chuẩn (%)", "yield_anomaly": "Chênh lệch năng suất (tạ/ha)", "temp_anom_c": "Nhiệt độ lệch (°C)"})
    fig.update_layout(**LAYOUT, height=440, title="Mưa lệch chuẩn và năng suất")
    return fig
