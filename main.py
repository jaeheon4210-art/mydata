import streamlit as st
import pandas as pd
import plotly.express as px

# 페이지 설정
st.set_page_config(
    page_title="서울 100년 기온 변화 분석",
    page_icon="🌡️",
    layout="wide"
)

st.title("🌡️ 서울 100년 기온 변화 분석")
st.markdown("지난 100년간 서울의 연평균 기온 변화 추이를 확인하는 데이터 시각화 앱입니다.")

# 데이터 로드 함수 (캐싱 적용)
@st.cache_data
def load_data():
    url = "https://raw.githubusercontent.com/greatsong/modudata/main/data/seoul.csv"
    try:
        df = pd.read_csv(url, encoding="utf-8")
    except UnicodeDecodeError:
        df = pd.read_csv(url, encoding="cp949")
    
    # 열 이름 정제 (공백 및 (℃) 단위 제거)
    df.columns = [col.strip().replace("(℃)", "").replace(" ", "") for col in df.columns]
    
    # 날짜 데이터 변환
    df["날짜"] = pd.to_datetime(df["날짜"])
    df["연도"] = df["날짜"].dt.year
    
    # 수치 데이터 변환
    for col in ["평균기온", "최저기온", "최고기온"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
            
    return df

with st.spinner("데이터를 불러오는 중입니다..."):
    df = load_data()

# 연도별 평균 집계
yearly_df = df.groupby("연도").agg(
    연평균기온=("평균기온", "mean"),
    연최저기온평균=("최저기온", "mean"),
    연최고기온평균=("최고기온", "mean")
).reset_index()

# 진행 중인 최근 연도 제외
max_year = yearly_df["연도"].max()
yearly_df = yearly_df[yearly_df["연도"] < max_year]

# 사이드바 설정
st.sidebar.header("⚙️ 옵션 설정")
start_year, end_year = st.sidebar.slider(
    "조회 연도 범위 선택",
    min_value=int(yearly_df["연도"].min()),
    max_value=int(yearly_df["연도"].max()),
    value=(int(yearly_df["연도"].min()), int(yearly_df["연도"].max()))
)

filtered_df = yearly_df[(yearly_df["연도"] >= start_year) & (yearly_df["연도"] <= end_year)]

# 요약 지표
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("분석 기간", f"{start_year}년 ~ {end_year}년")
with col2:
    avg_temp = filtered_df["연평균기온"].mean()
    st.metric("기간 전체 평균기온", f"{avg_temp:.1f} °C")
with col3:
    max_temp_year = filtered_df.loc[filtered_df["연평균기온"].idxmax()]
    st.metric("가장 따뜻했던 해", f"{int(max_temp_year['연도'])}년", f"{max_temp_year['연평균기온']:.1f} °C")
with col4:
    min_temp_year = filtered_df.loc[filtered_df["연평균기온"].idxmin()]
    st.metric("가장 추웠던 해", f"{int(min_temp_year['연도'])}년", f"{min_temp_year['연평균기온']:.1f} °C")

st.markdown("---")

# 라인 차트 생성
st.subheader("📈 연도별 기온 변화 추이")

fig = px.line(
    filtered_df,
    x="연도",
    y=["연평균기온", "연최저기온평균", "연최고기온평균"],
    labels={"value": "기온 (°C)", "variable": "구분", "연도": "연도"},
    title=f"서울 연도별 평균 기온 추이 ({start_year} - {end_year})"
)

fig.update_traces(mode="lines+markers")
fig.update_layout(
    hovermode="x unified",
    legend=dict(title=None, orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
)

st.plotly_chart(fig, use_container_width=True)

# 데이터표 출력
with st.expander("📄 데이터 원본 및 연도별 집계표 보기"):
    st.dataframe(filtered_df.style.format({"연평균기온": "{:.1f}", "연최저기온평균": "{:.1f}", "연최고기온평균": "{:.1f}"}))
