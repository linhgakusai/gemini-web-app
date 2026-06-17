import streamlit as st
from dotenv import load_dotenv
import os
import base64
import google.genai as genai

load_dotenv()

st.set_page_config(page_title="Gemini AIアシスタント", page_icon="🤖")

@st.cache_resource
def init_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return None, "GEMINI_API_KEY が .env ファイルに設定されていません。"
    try:
        client = genai.Client(api_key=api_key)
        return client, None
    except Exception as e:
        return None, f"Gemini クライアントの初期化に失敗しました: {e}"

client, init_error = init_client()

st.title("🤖 Gemini AIアシスタント")

if init_error:
    st.error(init_error)
    st.stop()

MODEL = "gemini-2.5-flash"

tab1, tab2 = st.tabs(["📝 AI文章生成", "📷 画像OCR（文字起こし）"])

with tab1:
    st.header("AI文章生成")
    prompt = st.text_area("プロンプトを入力してください", height=200, placeholder="例：量子コンピュータについてわかりやすく説明してください。")

    if st.button("生成する", key="generate"):
        if not prompt.strip():
            st.warning("プロンプトを入力してください。")
        else:
            with st.spinner("生成中..."):
                try:
                    response = client.models.generate_content(
                        model=MODEL,
                        contents=prompt,
                    )
                    st.subheader("生成結果")
                    st.write(response.text)
                except Exception as e:
                    st.error(f"生成中にエラーが発生しました: {e}")

with tab2:
    st.header("画像OCR（文字起こし）")
    uploaded_file = st.file_uploader("画像をアップロードしてください", type=["jpg", "jpeg", "png", "webp", "gif"])

    if uploaded_file:
        st.image(uploaded_file, caption="アップロードされた画像", use_container_width=True)

    if st.button("OCR実行", key="ocr"):
        if not uploaded_file:
            st.warning("画像をアップロードしてください。")
        else:
            with st.spinner("画像を解析中..."):
                try:
                    image_bytes = uploaded_file.read()
                    mime_type = uploaded_file.type or "image/jpeg"

                    ocr_prompt = (
                        "この画像に含まれるすべての文字を正確に抽出してください。\n"
                        "以下の形式で回答してください：\n\n"
                        "【抽出テキスト全容】\n"
                        "（画像内のすべてのテキストをそのまま転記）\n\n"
                        "【重要キーワード】\n"
                        "（抽出したテキストから重要なキーワードを箇条書きでリストアップ）"
                    )

                    response = client.models.generate_content(
                        model=MODEL,
                        contents=[
                            {
                                "parts": [
                                    {
                                        "inline_data": {
                                            "mime_type": mime_type,
                                            "data": base64.b64encode(image_bytes).decode("utf-8"),
                                        }
                                    },
                                    {"text": ocr_prompt},
                                ]
                            }
                        ],
                    )
                    st.subheader("OCR結果")
                    st.write(response.text)
                except Exception as e:
                    st.error(f"OCR処理中にエラーが発生しました: {e}")
