import os
import tempfile
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from emotion_engine import get_groq_client
from music_engine import generate_music_plan
from chord_database import CHORD_SHAPES, draw_chord_image, format_chord_tab
from guitar_engine import generate_strumming_midi, render_guitar_tone, GUITAR_TONES

load_dotenv()

st.set_page_config(
    page_title="EmoChord AI｜把心情變成音樂",
    page_icon="🎸",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Noto+Sans+TC:wght@400;500;600;700;800&display=swap');
:root { color-scheme: dark; }
.stApp {
  background:
    radial-gradient(ellipse at 8% 0%, rgba(133,91,181,.22), transparent 35%),
    radial-gradient(ellipse at 95% 15%, rgba(65,119,139,.15), transparent 32%),
    #111018;
  color: #f5f1fa;
  font-family: 'DM Sans','Noto Sans TC',sans-serif;
}
.block-container { max-width: 1120px; padding-top: 2rem; padding-bottom: 4rem; }
h1,h2,h3,p,label,span { font-family: 'DM Sans','Noto Sans TC',sans-serif; }
.hero {
  padding: 2.1rem 2.2rem; border: 1px solid rgba(208,187,236,.17);
  border-radius: 24px; background: linear-gradient(120deg,rgba(104,73,139,.28),rgba(35,42,57,.42));
  margin-bottom: 1.5rem;
}
.eyebrow { color:#c6a8ec; font-size:.78rem; letter-spacing:.18em; font-weight:700; }
.hero h1 { font-size: clamp(2.2rem,5vw,3.7rem); line-height:1.12; margin:.55rem 0 .7rem; color:#fff; font-weight:800; }
.hero p { color:#c7bfd2; font-size:1.03rem; margin:0; max-width:650px; line-height:1.8; }
.section-kicker { color:#b99ade; font-size:.76rem; letter-spacing:.12em; font-weight:700; margin-bottom:.35rem; }
.panel {
  background:rgba(35,31,47,.78); border:1px solid rgba(204,183,228,.13);
  border-radius:18px; padding:1.15rem 1.3rem; margin:.5rem 0 1rem;
}
.metric {
  background:linear-gradient(145deg,rgba(110,82,145,.25),rgba(38,44,57,.45));
  border:1px solid rgba(207,186,232,.15); border-radius:16px;
  padding:1rem 1.1rem; min-height:100px;
}
.metric-label { color:#bdb2ca; font-size:.78rem; margin-bottom:.35rem; }
.metric-value { color:#fff; font-size:1.55rem; font-weight:700; }
.chord-chip {
 display:inline-block; padding:.55rem .9rem; margin:.25rem .35rem .25rem 0;
 border:1px solid rgba(194,160,229,.35); border-radius:12px;
 background:rgba(139,103,177,.17); color:#f4eaff; font-weight:700; font-size:1.05rem;
}
.small-muted { color:#a9a1b4; font-size:.84rem; }
.stTextArea textarea {
 background:#211d2c !important; color:#f7f2fc !important;
 border:1px solid #514363 !important; border-radius:13px !important;
}
.stSelectbox div[data-baseweb="select"] > div, .stNumberInput input {
 background:#211d2c; border-color:#514363; border-radius:10px;
}
.stButton button, .stDownloadButton button {
 background:linear-gradient(100deg,#9a75c7,#7665b6); color:white;
 border:0; border-radius:12px; min-height:46px; font-weight:700;
}
.stButton button:hover, .stDownloadButton button:hover { border:0; filter:brightness(1.12); color:white; }
div[data-testid="stTabs"] button { color:#c9bfd5; }
div[data-testid="stTabs"] button[aria-selected="true"] { color:#e4c8ff; }
hr { border-color:rgba(204,183,228,.15); }
footer {visibility:hidden;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <div class="eyebrow">EMOCHORD AI · YOUR FEELINGS, YOUR SOUND</div>
  <h1>把心情，變成一段音樂。</h1>
  <p>不需要懂樂理，也不需要會作曲。寫下此刻的感受，讓 AI 將情緒轉化成四個和弦、一段吉他節奏，以及可以下載的音樂片段。</p>
</div>
""", unsafe_allow_html=True)

if "music_plan" not in st.session_state:
    st.session_state.music_plan = None
if "midi_bytes" not in st.session_state:
    st.session_state.midi_bytes = None
if "wav_bytes" not in st.session_state:
    st.session_state.wav_bytes = None

with st.container():
    st.markdown('<div class="section-kicker">01 — START WITH A FEELING</div>', unsafe_allow_html=True)
    st.subheader("現在的你，心裡有什麼？")
    with st.form("create_music", clear_on_submit=False):
        user_feeling = st.text_area(
            "描述你的心情",
            placeholder="例如：最近很想念一個人，想起以前一起走過的地方，心裡有點不捨……",
            height=125,
            label_visibility="collapsed",
        )
        st.markdown('<div class="section-kicker">02 — SHAPE YOUR SOUND</div>', unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        with col1:
            interpretation = st.selectbox(
                "情緒詮釋",
                ["依照文字自由詮釋", "悲傷與遺憾", "溫柔與懷念", "壓抑與掙扎", "快樂與期待", "平靜與釋懷"],
            )
            style = st.selectbox(
                "音樂風格",
                ["Acoustic Strumming", "Acoustic Fingerstyle", "Piano Ballad", "Pop"],
            )
            complexity = st.selectbox("編曲複雜度", ["簡單", "中等", "豐富"])
        with col2:
            intensity = st.slider("情緒強度", 1, 10, 7)
            tempo = st.selectbox("音樂速度", ["依照情緒自動決定", "慢板", "中板", "快板"])
            tone_label = st.selectbox("播放音色", list(GUITAR_TONES.keys()))
        tab_enabled = st.checkbox("同時顯示吉他和弦指法與 TAB", value=True)
        submitted = st.form_submit_button("✦ 生成我的情緒音樂", use_container_width=True)

if submitted:
    if not user_feeling.strip():
        st.warning("先寫下一點心情吧，哪怕只有一句話也可以。")
    else:
        try:
            with st.spinner("EmoChord AI 正在理解你的文字、設計和弦……"):
                client = get_groq_client()
                settings = {
                    "user_text": user_feeling.strip(),
                    "interpretation": interpretation,
                    "intensity": intensity,
                    "tempo": tempo,
                    "style": style,
                    "complexity": complexity,
                    "tab": tab_enabled,
                }
                plan = generate_music_plan(settings, client)
                st.session_state.music_plan = plan
                st.session_state.tone_label = tone_label
                st.session_state.tab_enabled = tab_enabled
                st.session_state.midi_bytes = None
                st.session_state.wav_bytes = None
        except Exception as exc:
            st.error(f"生成時發生問題：{exc}")
            st.info("請確認已設定有效的 Groq API Key，並檢查網路連線。")

plan = st.session_state.music_plan
if plan:
    st.divider()
    st.markdown('<div class="section-kicker">YOUR PERSONAL SOUND</div>', unsafe_allow_html=True)
    st.header("這是你的情緒音樂")
    st.markdown(f'<div class="panel"><div class="small-muted">AI 的音樂詮釋</div><div style="font-size:1.12rem;line-height:1.8;color:#f4edf9">{plan.get("emotion_interpretation","")}</div><p class="small-muted" style="margin-top:.6rem">{plan.get("arrangement_reason","")}</p></div>', unsafe_allow_html=True)

    m1, m2, m3 = st.columns(3)
    with m1:
        st.markdown(f'<div class="metric"><div class="metric-label">TEMPO</div><div class="metric-value">{plan["bpm"]} <span style="font-size:.85rem">BPM</span></div></div>', unsafe_allow_html=True)
    with m2:
        st.markdown(f'<div class="metric"><div class="metric-label">KEY</div><div class="metric-value">{plan["key"]}</div></div>', unsafe_allow_html=True)
    with m3:
        st.markdown(f'<div class="metric"><div class="metric-label">STYLE</div><div class="metric-value" style="font-size:1.05rem">{plan["style"]}</div></div>', unsafe_allow_html=True)

    st.markdown("#### 和弦進行")
    st.markdown("".join(f'<span class="chord-chip">{ch}</span>' for ch in plan["chords"]), unsafe_allow_html=True)
    st.caption(f'刷弦節奏：{plan.get("strumming_pattern","D-DU-UDU")}　·　每個和弦一小節')

    tab1, tab2, tab3 = st.tabs(["🎸 和弦指法與 TAB", "🎼 音樂檔案", "✍️ 編曲細節"])
    with tab1:
        unsupported = [ch for ch in plan["chords"] if ch not in CHORD_SHAPES]
        if unsupported:
            st.warning("資料庫目前不支援：" + ", ".join(unsupported) + "。不會自行編造指法。")
        else:
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
                image_path = tmp.name
            try:
                draw_chord_image(plan["chords"], image_path)
                st.image(image_path, use_container_width=True)
            finally:
                Path(image_path).unlink(missing_ok=True)
            if st.session_state.tab_enabled:
                st.markdown("**吉他 TAB／指法文字**")
                st.code(format_chord_tab(plan["chords"]), language="text")
            else:
                st.info("這次創作沒有勾選顯示 TAB。")

    with tab2:
        st.write("選擇音色後，產生四個和弦的吉他刷弦片段。MIDI 可下載；若電腦已安裝 FluidSynth 並設定 SoundFont，也能輸出 WAV。")
        if st.button("🎵 產生吉他音樂", use_container_width=True):
            try:
                with st.spinner("正在製作音樂片段……"):
                    with tempfile.TemporaryDirectory() as tmpdir:
                        midi_path = str(Path(tmpdir) / "EmoChord_Music.mid")
                        generate_strumming_midi(
                            plan["chords"], bpm=plan["bpm"], filename=midi_path,
                            instrument_program=GUITAR_TONES[st.session_state.tone_label],
                        )
                        st.session_state.midi_bytes = Path(midi_path).read_bytes()
                        sf2 = os.getenv("SOUNDFONT_PATH", "").strip()
                        if sf2:
                            wav_path = str(Path(tmpdir) / "EmoChord_Music.wav")
                            render_guitar_tone(midi_path, wav_path, st.session_state.tone_label, sf2)
                            st.session_state.wav_bytes = Path(wav_path).read_bytes()
                        else:
                            st.session_state.wav_bytes = None
                st.success("音樂片段已經準備好了！")
            except Exception as exc:
                st.error(f"音樂產生失敗：{exc}")

        if st.session_state.midi_bytes:
            st.download_button("⬇️ 下載 MIDI 音樂檔", st.session_state.midi_bytes,
                               file_name="EmoChord_Music.mid", mime="audio/midi",
                               use_container_width=True)
        if st.session_state.wav_bytes:
            st.audio(st.session_state.wav_bytes, format="audio/wav")
            st.download_button("⬇️ 下載 WAV 音檔", st.session_state.wav_bytes,
                               file_name="EmoChord_Music.wav", mime="audio/wav",
                               use_container_width=True)
        elif st.session_state.midi_bytes:
            st.info("MIDI 已可下載。若要直接在網站播放 WAV，請在 .env 設定 SOUNDFONT_PATH 指向 .sf2 音色庫。")

    with tab3:
        st.markdown("**旋律／節奏方向**")
        st.write(plan.get("melody_description", ""))
        st.markdown("**編曲說明**")
        st.write(plan.get("arrangement_reason", ""))
        st.markdown("**和弦順序**")
        st.write(" → ".join(plan["chords"]))

st.divider()
st.markdown('<p style="text-align:center;color:#8f879c;font-size:.8rem">EMOCHORD AI · Turn emotions into sound, one chord at a time.</p>', unsafe_allow_html=True)
