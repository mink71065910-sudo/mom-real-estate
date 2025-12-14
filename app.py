import streamlit as st
from PIL import Image, ImageDraw, ImageFont
import os
import io
import requests

# ================= 1. 기본 설정 =================
st.set_page_config(page_title="어머니 부동산 사진 비서", page_icon="🏠")

# ================= 2. 폰트 자동 다운로드 함수 =================
def load_fonts():
    # 구글에서 제공하는 무료 폰트(나눔고딕) 주소
    font_urls = {
        "NanumGothic.ttf": "https://github.com/google/fonts/raw/main/ofl/nanumgothic/NanumGothic-Regular.ttf",
        "NanumGothicBold.ttf": "https://github.com/google/fonts/raw/main/ofl/nanumgothic/NanumGothic-Bold.ttf"
    }
    
    for filename, url in font_urls.items():
        if not os.path.exists(filename):
            response = requests.get(url)
            with open(filename, "wb") as f:
                f.write(response.content)
                
    return {
        "기본 글씨체 (나눔고딕)": "NanumGothic.ttf",
        "굵은 글씨체 (나눔고딕)": "NanumGothicBold.ttf"
    }

# 폰트 준비 (여기서 인터넷으로 다운받음)
FONTS = load_fonts()

# ================= 3. 이미지 처리 함수 =================
def add_text_to_image(image, text, font_path, font_size, text_color, stroke_width, stroke_color, position, opacity):
    img = image.convert("RGBA")
    width, height = img.size

    try:
        font = ImageFont.truetype(font_path, font_size)
    except:
        font = ImageFont.load_default()

    txt_layer = Image.new('RGBA', img.size, (255, 255, 255, 0))
    draw = ImageDraw.Draw(txt_layer)

    text_bbox = draw.textbbox((0, 0), text, font=font, align="center")
    text_width = text_bbox[2] - text_bbox[0]
    text_height = text_bbox[3] - text_bbox[1]

    # 위치 계산 (여기가 수정되었습니다!)
    if position == "정중앙":
        x, y = (width - text_width) / 2, (height - text_height) / 2
    elif position == "우측 하단":
        x, y = width - text_width - 50, height - text_height - 50
    elif position == "좌측 상단":
        x, y = 50, 50
    elif position == "우측 상단":
        x, y = width - text_width - 50, 50
    elif position == "좌측 하단":
        x, y = 50, height - text_height - 50

    r, g, b = text_color
    final_text_color = (r, g, b, int(255 * (opacity / 100))) 
    sr, sg, sb = stroke_color
    final_stroke_color = (sr, sg, sb, int(255 * (opacity / 100)))

    draw.text((x, y), text, font=font, fill=final_text_color, 
              stroke_width=stroke_width, stroke_fill=final_stroke_color, align="center")

    return Image.alpha_composite(img, txt_layer)

# ================= 4. 웹사이트 화면 구성 =================

st.title("🏠 부동산 사진 자동 편집기")
st.markdown("어머니, 사진을 넣고 글자만 입력하면 자동으로 만들어드려요! 😊")

st.header("1. 사진을 넣어주세요")
uploaded_files = st.file_uploader("사진을 드래그해서 놓으세요", type=['png', 'jpg', 'jpeg'], accept_multiple_files=True)

st.header("2. 디자인 설정")
col1, col2 = st.columns(2)

with col1:
    text_input = st.text_area("사진에 넣을 문구", value="더 팰리스트 데시앙\n할인 분양 소식 최고 기회")
    font_choice = st.selectbox("폰트 선택", list(FONTS.keys()))
    position_choice = st.selectbox("글자 위치", ["정중앙", "우측 하단", "좌측 상단", "우측 상단", "좌측 하단"])

with col2:
    font_size = st.slider("글자 크기", 20, 300, 100)
    stroke_width = st.slider("테두리 두께", 0, 20, 5)
    color_pick = st.color_picker("글자 색상", "#FFFFFF")
    text_color_rgb = tuple(int(color_pick.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
    opacity = st.slider("투명도", 0, 100, 100)

st.divider()
st.header("3. 결과 다운로드")

if uploaded_files:
    st.success(f"총 {len(uploaded_files)}장의 사진 작업 중...")
    
    for file in uploaded_files:
        image = Image.open(file)
        
        processed_image = add_text_to_image(
            image, text_input, FONTS[font_choice], font_size, 
            text_color_rgb, stroke_width, (0,0,0), position_choice, opacity
        )
        
        buf = io.BytesIO()
        processed_image.convert("RGB").save(buf, format="JPEG", quality=95)
        byte_im = buf.getvalue()
        
        c1, c2 = st.columns([1, 2])
        with c1:
            st.image(processed_image, caption="완성본", use_container_width=True)
        with c2:
            st.write(f"📂 파일명: **{file.name}**")
            st.download_button(
                label=f"💾 {file.name} 다운로드",
                data=byte_im,
                file_name=f"편집된_{file.name}",
                mime="image/jpeg"
            )
        st.divider()
else:
    st.info("👆 위에서 사진을 먼저 업로드해주세요.")