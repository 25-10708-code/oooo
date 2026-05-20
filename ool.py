import streamlit as st
from openai import OpenAI
from PIL import Image, ImageDraw, ImageFont
import json
import io
import requests

# 1. 스트림릿 페이지 설정 (감성적인 다크 모드 스타일)
st.set_page_config(page_title="CineMood OST", page_icon="🎬", layout="centered")

# 간단한 커스텀 CSS로 분위기 연출
st.markdown("""
    <style>
    .main { background-color: #121212; color: #FFFFFF; }
    h1, h2, h3 { color: #E50914; } /* 넷플릭스 레드 포인트 */
    .stButton>button { background-color: #E50914; color: white; border-radius: 20px; }
    </style>
    """, unsafe_allow_html=True)

st.title("🎬 CineMood OST")
st.subheader("오늘 당신의 하루를 영화로 만든다면?")
st.write("오늘 있었던 일이나 감정을 한 두 줄로 적어보세요. AI가 당신의 하루를 위로할 영화 OST를 선물합니다.")

# 2. API 키 입력 (Streamlit Secrets를 사용하거나 화면에서 입력받기)
# 보안을 위해 실제 배포시에는 st.secrets["OPENAI_API_KEY"]를 사용하는 것이 좋습니다.
openai_key = st.sidebar.text_input("OpenAI API Key를 입력하세요", type="password")

if not openai_key:
    st.info("💡 서비스를 이용하시려면 왼쪽 사이드바에 OpenAI API Key를 입력해 주세요.")
else:
    client = OpenAI(api_key=openai_key)

    # 3. 사용자 일기 입력
    diary_input = st.text_area("✍️ 오늘의 기록", placeholder="예: 오늘 중요한 미팅이 있었는데 생각보다 말을 잘 못해서 속상했다. 퇴근길에 하늘을 보니 노을이 예뻐서 그나마 위로가 되었다.")

    if st.button("내 하루를 영화로 만들기"):
        if not diary_input.strip():
            st.warning("일기를 한 줄 이상 작성해 주세요!")
        else:
            with st.spinner("🧠 당신의 하루를 감상하고 OST를 고르는 중입니다..."):
                try:
                    # 4. Prompt 설계 (JSON 형태로 엄격하게 출력 요구 -> 오류 방지)
                    prompt = f"""
                    사용자의 일기를 읽고, 그날의 감정 선(종합 감정 평가)을 분석한 뒤, 이 하루에 가장 잘 어울리는 영화 OST 3곡을 추천해 주세요.
                    
                    [사용자 일기]
                    "{diary_input}"
                    
                    반드시 아래의 JSON 형식을 정확하게 지켜서 답변하세요. 다른 설명은 하지 마세요.
                    {{
                        "emotion_summary": "오늘의 감정 분석 요약 (한 줄)",
                        "movie_title": "오늘 하루를 가상의 영화로 표현한 제목",
                        "ost_list": [
                            {{"title": "곡 제목 1", "movie": "영화 제목 1", "reason": "추천 이유 1"}},
                            {{"title": "곡 제목 2", "movie": "영화 제목 2", "reason": "추천 이유 2"}},
                            {{"title": "곡 제목 3", "movie": "영화 제목 3", "reason": "추천 이유 3"}}
                        ]
                    }}
                    """

                    response = client.chat.completions.create(
                        model="gpt-4o-mini", # 가성비와 속도가 좋은 모델 선택
                        messages=[{"role": "user", "content": prompt}],
                        response_format={"type": "json_object"} # JSON 출력 강제
                    )
                    
                    # 결과 파싱
                    result = json.loads(response.choices[0].message.content)
                    
                    emotion_summary = result.get("emotion_summary")
                    virtual_movie = result.get("movie_title")
                    ost_list = result.get("ost_list", [])

                    # 5. 결과 화면 출력
                    st.success("Analysis Complete!")
                    st.markdown(### 📊 오늘의 감정 선: *{emotion_summary}*")
                    st.markdown(f"### 🎬 당신의 오늘을 영화로 만든다면:\n## **<{virtual_movie}>**")
                    
                    st.write("---")
                    st.subheader("🎵 추천 영화 OST 3선")
                    
                    for idx, ost in enumerate(ost_list):
                        st.markdown(f"**{idx+1}. {ost['title']}** (영화 '{ost['movie']}')")
                        st.caption(f"💡 {ost['reason']}")
                    
                    st.write("---")
                    
                    # 6. 바이럴용 영화 포스터 스타일 이미지 생성 (Pillow)
                    st.subheader("📸 SNS 공유용 무비 카드")
                    
                    # 이미지 생성 (가로 800 * 세로 1000 - 인스타 피드/스토리용)
                    img = Image.new('RGB', (800, 1000), color='#1a1a1a')
                    draw = ImageDraw.Draw(img)
                    
                    # 포스터 스타일 라인 및 배경 꾸미기
                    draw.rectangle([40, 40, 760, 960], outline='#E50914', width=3)
                    
                    # 텍스트 배치 (한글 깨짐 방지를 위해 기본 폰트 대신 시스템 폰트나 나눔폰트 사용 권장)
                    # 여기서는 에러 방지를 위해 기본 폰트를 쓰지만, 예쁜 포스터를 위해선 나눔바른고딕 등의 .ttf 파일 경로를 넣는 것이 좋습니다.
                    try:
                        # 맥
