"""Groq client setup and emotion-analysis data models."""
import os
from typing import List

from openai import OpenAI
from pydantic import BaseModel, Field


class MusicParameters(BaseModel):
    bpm: int = Field(ge=50, le=180)
    key: str
    style: str
    mood: str
    chords: List[str]


class EmotionAnalysis(BaseModel):
    emotions: List[str]
    emotion_intensity: int = Field(ge=1, le=10)
    mood_description: str
    music_parameters: MusicParameters
    ai_interpretation: str


def get_groq_client():
    """Create an OpenAI-compatible client for Groq using an environment secret."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        try:
            import streamlit as st
            api_key = st.secrets.get("GROQ_API_KEY")
        except Exception:
            api_key = None
    if not api_key:
        raise ValueError(
            "找不到 GROQ_API_KEY。請設定環境變數，或在 Streamlit Secrets 中設定。"
        )
    return OpenAI(api_key=api_key, base_url="https://api.groq.com/openai/v1")


def analyze_emotion(user_text, client=None):
    """Analyze a user's text as a creative interpretation, not a diagnosis."""
    if not user_text or not user_text.strip():
        raise ValueError("請先輸入你的心情。")
    client = client or get_groq_client()
    prompt = f"""
你是 EmoChord AI 的情緒音樂分析引擎。請將使用者文字轉換成音樂創作參數。
使用者文字：{user_text}

請分析最多三種可能情緒、情緒強度（1到10）、心情描述、BPM（50到180）、
調性、音樂風格、音樂氛圍，以及適合的四個和弦。
使用繁體中文。這是創作詮釋，不是心理診斷；不要把推測說成確定感受。
只輸出 JSON，格式如下：
{{
 "emotions":["懷念","不捨"],
 "emotion_intensity":7,
 "mood_description":"帶有回憶感的溫柔氛圍",
 "music_parameters":{{
   "bpm":84,"key":"A minor","style":"Acoustic Strumming",
   "mood":"Melancholic","chords":["Am","F","C","G"]
 }},
 "ai_interpretation":"以溫柔的和弦呈現懷念與不捨"
}}
"""
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        temperature=0.4,
    )
    return EmotionAnalysis.model_validate_json(response.choices[0].message.content)
