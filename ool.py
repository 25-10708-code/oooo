import streamlit as st
import json
import io
import urllib.request
from PIL import Image, ImageDraw, ImageFont

# 1. 스트림릿 페이지 설정 (감성적인 다크 모드 스타일)
st.set_page_config(page_title="CineMood OST", page_icon="🎬", layout="centered")

# 커스텀 CSS로 분위기 연출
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

# 2. API 키 입력 (화면에서 안전하게 입력받기)
openai_key = st.sidebar.text_input("OpenAI API Key를 입력하세요", type="password")

if not openai_key:
    st.info("💡 서비스를 이용하시려면 왼쪽 사이드바에 OpenAI API Key를 입력해 주세요.")
else:
    # 3. 사용자 일기 입력
    diary_input = st.text_area("✍️ 오늘의 기록", placeholder="예: 오늘 중요한 미팅이 있었는데 생각보다 말을 잘 못해서 속상했다. 퇴근길에 하늘을 보니 노을이 예뻐서 그나마 위로가 되었다.")

    if st.button("내 하루를 영화로 만들기"):
        if not diary_input.strip():
            st.warning("일기를 한 줄 이상 작성해 주세요!")
        else:
            with st.spinner("🧠 당신의 하루를 감상하고 OST를 고르는 중입니다..."):
                try:
                    # 4. Prompt 설계 (JSON 형태로 엄격하게 출력 요구)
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

                    # 외부 라이브러리(openai) 없이 직접 API API 호출하는 파이썬 기본 코드
                    url = "https://api.openai.com/v1/chat/completions"
                    headers = {
                        "Content-Type": "application/json",
                        "Authorization": f"Bearer {openai_key}"
                    }
                    data = {
                        "model": "gpt-4o-mini",
                        "messages": [{"role": "user", "content": prompt}],
                        "response_format": {"type": "json_object"}
                    }
                    
                    req = urllib.request.Request(
                        url, 
                        data=json.dumps(data).encode("utf-8"), 
                        headers=headers, 
                        method="POST"
                    )
                    
                    with urllib.request.urlopen(req) as response:
                        res_body = response.read().decode("utf-8")
                        api_result = json.loads(res_body)
                    
                    # API 응답 결과 파싱
                    content_str = api_result["choices"][0]["message"]["content"]
                    result = json.loads(content_str)
                    
                    emotion_summary = result.get("emotion_summary")
                    virtual_movie = result.get("movie_title")
                    ost_list = result.get("ost_list", [])

                    # 5. 결과 화면 출력
                    st.success("분석이 완료되었습니다!")
                    st.markdown(f"### 📊 오늘의 감정 선: *{emotion_summary}*")
                    st.markdown(f"### 🎬 당신의 오늘을 영화로 만든다면:\n## **<{virtual_movie}>**")
                    
                    st.write("---")
                    st.subheader("🎵 추천 영화 OST 3선")
                    
                    for idx, ost in enumerate(ost_list):
                        st.markdown(f"**{idx+1}. {ost['title']}** (영화 '{ost['movie']}')")
                        st.caption(f"💡 {ost['reason']}")
                    
                    st.write("---")
                    
                    # 6. 바이럴용 영화 포스터 스타일 이미지 생성 (Pillow는 파이썬 기본 포함인 경우가 많음)
                    st.subheader("📸 SNS 공유용 무비 카드")
                    
                    # 이미지 생성 (가로 800 * 세로 1000)
                    img = Image.new('RGB', (800, 1000), color='#1a1a1a')
                    draw = ImageDraw.Draw(img)
                    
                    # 테두리 선 그리기
                    draw.rectangle([40, 40, 760, 960], outline='#E50914', width=3)
                    
                    # 기본 폰트 로드
                    font_title = ImageFont.load_default()
                    
                    # 무비 카드 내 텍스트 그리기
                    draw.text((400, 150), "TODAY'S MOVIE", fill="#E50914", anchor="mm")
                    draw.text((400, 250), f"<{virtual_movie}>", fill="#FFFFFF", anchor="mm")
                    draw.text((400, 350), f"Emotion: {emotion_summary}", fill="#aaaaaa", anchor="mm")
                    
                    draw.text((400, 480), "--- SOUNDTRACKS ---", fill="#E50914", anchor="mm")
                    
                    y_offset = 560
                    for ost in ost_list:
                        draw.text((400, y_offset), f"{ost['title']} ({ost['movie']})", fill="#FFFFFF", anchor="mm")
                        y_offset += 80
                        
                    draw.text((400, 880), "CineMood OST | Record of my day", fill="#555555", anchor="mm")
                    
                    # 스트림릿에 이미지 표시
                    st.image(img, caption="인스타그램에 공유해보세요!", use_container_width=True)
                    
                    # 다운로드 버튼 기능
                    img_byte_arr = io.BytesIO()
                    img.save(img_byte_arr, format='PNG')
                    img_byte_arr = img_byte_arr.getvalue()
                    
                    st.download_button(
                        label="🎬 무비 카드 다운로드 받기",
                        data=img_byte_arr,
                        file_name="cinemood_poster.png",
                        mime="image/png"
                    )

                except Exception as e:
                    st.error(f"오류가 발생했습니다: {e}")
                    st.info("API 키가 올바른지, 혹은 OpenAI 서비스에 일시적인 문제가 없는지 확인해 주세요.")
