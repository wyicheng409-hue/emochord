"""AI arrangement-plan generation."""
import json
from chord_database import CHORD_SHAPES

ALLOWED_CHORDS = [
    "G", "D", "Em", "C", "Am", "Bm", "A", "E",
    "F", "Dm", "G7", "D7"
]


def generate_music_plan(settings, client):
    """Ask Groq for a four-chord arrangement, then validate its constraints."""
    prompt = f"""
你是 EmoChord AI 的音樂編曲引擎。

使用者心情：{settings['user_text']}
情緒詮釋：{settings['interpretation']}
情緒強度：{settings['intensity']}/10
速度偏好：{settings['tempo']}
音樂風格：{settings['style']}
編曲複雜度：{settings['complexity']}
是否需要 TAB：{settings['tab']}

規則：
1. 必須使用四個和弦。
2. 和弦只能從這份清單選擇：{ALLOWED_CHORDS}
3. 簡單編曲優先使用常見開放和弦。
4. 若速度自動決定，請選擇 76 到 92 BPM。
5. 音樂必須符合使用者選擇的情緒詮釋。
6. 不要擅自改變使用者的情緒選擇。
7. 只輸出 JSON，不要加入其他文字。

JSON 格式：
{{
 "emotion_interpretation":"",
 "bpm":84,
 "key":"G Major",
 "chords":["G","D","Em","C"],
 "style":"Acoustic Strumming",
 "strumming_pattern":"D-DU-UDU",
 "melody_description":"",
 "arrangement_reason":"",
 "tab_enabled":true
}}
"""
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        temperature=0.5,
    )
    result = json.loads(response.choices[0].message.content)

    chords = result.get("chords", [])
    if len(chords) != 4:
        raise ValueError("和弦數量必須為四個。")
    invalid = [chord for chord in chords if chord not in ALLOWED_CHORDS or chord not in CHORD_SHAPES]
    if invalid:
        raise ValueError(f"AI 產生了不支援的和弦（不在允許清單或指法資料庫中）：{invalid}")
    bpm = result.get("bpm")
    if not isinstance(bpm, int) or not 50 <= bpm <= 180:
        raise ValueError("BPM 必須是 50 到 180 的整數。")

    result["tab_enabled"] = bool(settings["tab"])
    return result
