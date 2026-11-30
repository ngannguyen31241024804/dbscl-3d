import streamlit as st
import data as D
from map_view import render_map

st.set_page_config(page_title="ĐBSCL 3D", page_icon="🌾", layout="wide")
st.markdown("<style>.block-container{max-width:1300px;padding-top:1.2rem}</style>", unsafe_allow_html=True)

df = D.load_master()
with st.sidebar:
    st.header("Thông số hiển thị")
    years = st.slider("Năm", int(df.year.min()), int(df.year.max()), (2010, 2024))
    season = st.selectbox("Mùa vụ", D.SEASONS, index=0)
    st.caption("Các thông số trong popup được tính theo năm và mùa vụ đã chọn.")

st.title("🌾 ĐBSCL THU NHỎ")
st.caption("ĐÂY LÀ SẢN PHẨM CỦA NHÓM 12 - LƯU Ý: HÌNH ẢNH CHỈ MANG TÍNH CHẤT MINH HỌA, HƯ CẤU")
d = D.apply_filters(df, years, season, sorted(df.province_new.unique()))
render_map(D.province_summary(d), f"{season}, {years[0]}–{years[1]}")
