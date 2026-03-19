import streamlit as st
from openai import OpenAI
import tempfile
from pathlib import Path

st.set_page_config(page_title="AI英会話（録音版）", page_icon="🎤")
st.title("AI英会話（録音して送る版）")

client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

# 録音ウィジェット
# Streamlit公式の音声入力。録音後にデータを返す
audio_value = st.audio_input("🎙️ 英語で話してください", sample_rate=16000)

if audio_value is not None:
    st.audio(audio_value)

    if st.button("AIに送る", type="primary"):
        try:
            with st.spinner("音声を文字起こし中..."):
                # UploadedFileを一時ファイルに保存
                suffix = Path(audio_value.name).suffix if audio_value.name else ".wav"
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_audio:
                    tmp_audio.write(audio_value.read())
                    temp_audio_path = tmp_audio.name

                with open(temp_audio_path, "rb") as f:
                    transcript = client.audio.transcriptions.create(
                        model="gpt-4o-transcribe",
                        file=f,
                    )

                user_text = transcript.text
                st.write("🧑‍💬 あなた:", user_text)

            with st.spinner("AIが返答を作成中..."):
                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {
                            "role": "system",
                            "content": (
                                "You are a friendly English conversation partner. "
                                "Reply in natural, simple English. Keep replies short."
                            ),
                        },
                        {
                            "role": "user",
                            "content": user_text,
                        },
                    ],
                )

                ai_text = response.choices[0].message.content
                st.write("🤖 AI:", ai_text)

            with st.spinner("音声を生成中..."):
                speech = client.audio.speech.create(
                    model="gpt-4o-mini-tts",
                    voice="alloy",
                    input=ai_text,
                )

                with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp_mp3:
                    tmp_mp3.write(speech.read())
                    temp_mp3_path = tmp_mp3.name

                st.audio(temp_mp3_path, format="audio/mpeg")

        except Exception as e:
            st.error(f"エラー: {e}")
else:
    st.caption("録音すると、ここに再生プレイヤーが出ます。")