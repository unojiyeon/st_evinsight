import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

# 페이지 설정
st.set_page_config(
    page_title="EV Insight Dashboard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 그린 포인트 컬러 설정
GREEN_POINT = "#2ECC71"
GREEN_DARK = "#27AE60"

# 스타일링 (CSS)
st.markdown(f"""
    <style>
    .main {{
        background-color: #F8F9FA;
    }}
    .metric-card {{
        background-color: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        border-left: 5px solid {GREEN_POINT};
    }}
    h1, h2, h3 {{
        color: #2C3E50;
    }}
    .stButton>button {{
        background-color: {GREEN_POINT};
        color: white;
        border-radius: 5px;
    }}
    </style>
    """, unsafe_allow_html=True)

# 데이터 로드 함수 (캐싱 적용)
@st.cache_data
def load_data():
    data_path = "data"
    df_sessions = pd.read_csv(os.path.join(data_path, "ev-charging-forecasting-with-weather-data-LA.csv"))
    df_specs = pd.read_parquet(os.path.join(data_path, "electric_vehicles_spec_2025.parquet"))
    df_pop = pd.read_parquet(os.path.join(data_path, "Electric_Vehicle_Population_Data.parquet"))
    df_patterns = pd.read_parquet(os.path.join(data_path, "ev_charging_patterns.parquet"))
    return df_sessions, df_specs, df_pop, df_patterns

try:
    df_sessions, df_specs, df_pop, df_patterns = load_data()
except Exception as e:
    st.error(f"데이터 로드 중 오류 발생: {e}")
    st.stop()

# 사이드바 내비게이션
st.sidebar.title("⚡ EV Insights")
st.sidebar.markdown("---")
menu = st.sidebar.radio(
    "메뉴 선택",
    ["📊 종합 개요", "🔌 충전 세션 분석", "🚗 차량 스펙 비교", "📈 보급 현황", "👤 사용자 패턴"]
)

# 1. 종합 개요
if menu == "📊 종합 개요":
    st.title("전기차 데이터 종합 대시보드")
    st.markdown("전기차 시장 트렌드와 충전 서비스 현황을 한눈에 파악할 수 있는 대시보드입니다.")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("총 분석 파일", "9개", delta="All Data")
    with col2:
        st.metric("전기차 보급 수", f"{len(df_pop):,}대", delta="Growth")
    with col3:
        st.metric("분석 모델 수", f"{df_specs['model'].nunique()}개", delta="Diverse")
    with col4:
        st.metric("평균 충전량", f"{df_sessions['kWhDelivered'].mean():.2f} kWh", delta="Sessions")

    st.markdown("---")
    
    col_left, col_right = st.columns(2)
    with col_left:
        st.subheader("연도별 전기차 보급 추이")
        fig = px.line(df_pop['Model Year'].value_counts().sort_index(), color_discrete_sequence=[GREEN_POINT])
        fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig, use_container_width=True)
        
    with col_right:
        st.subheader("전기차 타입 비중")
        fig = px.pie(df_pop, names='Electric Vehicle Type', color_discrete_sequence=[GREEN_POINT, "#BDC3C7"])
        fig.update_traces(hole=.4, hoverinfo="label+percent+name")
        st.plotly_chart(fig, use_container_width=True)

# 2. 충전 세션 분석
elif menu == "🔌 충전 세션 분석":
    st.title("충전 세션 및 날씨 분석")
    
    # 필터
    weather_filter = st.sidebar.multiselect("날씨 조건 선택", options=df_sessions['weather_conditions'].unique(), default=df_sessions['weather_conditions'].unique()[:3])
    filtered_sessions = df_sessions[df_sessions['weather_conditions'].isin(weather_filter)]
    
    st.subheader("날씨 조건별 충전량 분석")
    fig = px.box(filtered_sessions, x='weather_conditions', y='kWhDelivered', color_discrete_sequence=[GREEN_POINT])
    st.plotly_chart(fig, use_container_width=True)
    
    st.subheader("충전량 분포 히스토그램")
    fig = px.histogram(df_sessions, x='kWhDelivered', nbins=50, color_discrete_sequence=[GREEN_DARK])
    st.plotly_chart(fig, use_container_width=True)

# 3. 차량 스펙 비교
elif menu == "🚗 차량 스펙 비교":
    st.title("전기차 모델 사양 비교")
    
    # 필터
    brands = st.sidebar.multiselect("브랜드 선택", options=sorted(df_specs['brand'].unique()), default=['Tesla', 'Hyundai', 'Kia', 'BMW'])
    filtered_specs = df_specs[df_specs['brand'].isin(brands)]
    
    st.subheader("브랜드별 가속 성능 vs 최고 속도")
    fig = px.scatter(filtered_specs, x='acceleration_0_100_s', y='top_speed_kmh', color='brand', 
                     size='battery_capacity_kWh', hover_name='model',
                     color_discrete_sequence=px.colors.qualitative.Alphabet)
    st.plotly_chart(fig, use_container_width=True)
    
    if not filtered_specs.empty:
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("배터리 용량 vs 주행 거리")
            fig = px.scatter(filtered_specs, x='battery_capacity_kWh', y='range_km', color='brand', template='plotly_white')
            st.plotly_chart(fig, use_container_width=True)
        with col2:
            st.subheader("브랜드별 라인업 수")
            fig = px.bar(df_specs['brand'].value_counts().head(20), color_discrete_sequence=[GREEN_POINT])
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("선택한 브랜드에 해당하는 데이터가 없습니다. 사이드바에서 브랜드를 선택해 주세요.")

# 4. 보급 현황
elif menu == "📈 보급 현황":
    st.title("지역별 전기차 보급 현황")
    
    st.subheader("상위 15개 도시별 보급 수")
    top_cities = df_pop['City'].value_counts().head(15).reset_index()
    fig = px.bar(top_cities, x='City', y='count', color='count', color_continuous_scale='Greens')
    st.plotly_chart(fig, use_container_width=True)
    
    st.subheader("제조사별(Make) 시장 점유율 (Top 10)")
    top_makes = df_pop['Make'].value_counts().head(10)
    fig = px.pie(values=top_makes.values, names=top_makes.index, color_discrete_sequence=px.colors.sequential.Greens_r)
    st.plotly_chart(fig, use_container_width=True)

# 5. 사용자 패턴
elif menu == "👤 사용자 패턴":
    st.title("사용자 충전 행태 분석")
    
    st.subheader("시간대/사용자 유형별 누적 충전 에너지")
    tod_order = ['Morning', 'Afternoon', 'Evening', 'Night']
    df_patterns['Time of Day'] = pd.Categorical(df_patterns['Time of Day'], categories=tod_order, ordered=True)
    
    fig = px.bar(df_patterns, x='Time of Day', y='Energy Consumed (kWh)', color='User Type', 
                 barmode='group', color_discrete_sequence=['#27AE60', '#A9DFBF', '#1E8449'])
    st.plotly_chart(fig, use_container_width=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("요일별 충전 빈도")
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        df_patterns['Day of Week'] = pd.Categorical(df_patterns['Day of Week'], categories=day_order, ordered=True)
        fig = px.line(df_patterns['Day of Week'].value_counts().sort_index(), color_discrete_sequence=[GREEN_POINT])
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        st.subheader("충전 단가(USD) 분포")
        fig = px.violin(df_patterns, y='Charging Cost (USD)', box=True, points="all", color_discrete_sequence=[GREEN_DARK])
        st.plotly_chart(fig, use_container_width=True)

st.sidebar.markdown("---")
st.sidebar.info("💡 **Tip**: 그래프 위의 도구를 사용하여 줌인/줌아웃 및 이미지 저장이 가능합니다.")
