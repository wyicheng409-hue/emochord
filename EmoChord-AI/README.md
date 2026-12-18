# EmoChord AI

把 Colab 中的 EmoChord AI 原型整理成可在電腦執行、也可部署到 Streamlit Community Cloud 的網站。

## 功能
- 輸入心情文字，使用 Groq AI 產生四和弦音樂方案
- 自訂情緒詮釋、情緒強度、速度、音樂風格與編曲複雜度
- 顯示和弦指法圖與 TAB（只使用資料庫內已收錄的指法）
- 產生並下載吉他刷弦 MIDI
- 設定 FluidSynth 與 SoundFont 後，可輸出、播放及下載 WAV

## A. 在 Windows 本機啟動

1. 安裝 Python 3.10 或更新版本。
2. 解壓縮專案，在 VS Code 開啟 `EmoChord-AI` 資料夾。
3. 開啟 VS Code 終端機，依序執行：

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

如果 PowerShell 阻擋虛擬環境啟動，可改用 VS Code 的 Command Prompt 終端機，再執行：

```cmd
.venv\Scripts\activate.bat
```

4. 複製 `.env.example` 並改名為 `.env`，填入自己的 Groq API Key：

```text
GROQ_API_KEY=你的_Groq_API_Key
```

5. 啟動網站：

```powershell
streamlit run app.py
```

瀏覽器會開啟 `http://localhost:8501`。

## B. 部署成公開網站（Streamlit Community Cloud）

1. 將整個專案資料夾上傳到自己的 GitHub repository。
2. 到 https://share.streamlit.io/ 登入。
3. 選擇該 repository、branch 與 `app.py`，按 Deploy。
4. 在 Streamlit Cloud 的 App Settings → Secrets 加入：

```toml
GROQ_API_KEY = "你的_Groq_API_Key"
```

5. 儲存後網站會重新啟動，並提供公開網址。

**注意：** 不要把 `.env` 或 API Key 上傳到 GitHub。`.gitignore` 已排除 `.env`。

## C. 啟用 WAV 輸出（選用）

MIDI 產生不需要 FluidSynth。WAV 需要另外安裝 FluidSynth，並取得相容的 General MIDI SoundFont（`.sf2`）。

在 `.env` 增加：

```text
SOUNDFONT_PATH=C:\你的路徑\soundfont.sf2
```

確認路徑指向實際存在的 `.sf2` 檔案。部署到 Streamlit Cloud 時也要提供可用的 FluidSynth 與 SoundFont 環境；否則仍可使用 MIDI 下載。

## 專案檔案

- `app.py`：網站介面與使用流程
- `emotion_engine.py`：Groq API 連線、情緒分析資料結構
- `music_engine.py`：AI 四和弦編曲與規則驗證
- `chord_database.py`：和弦指法資料庫、指法圖與 TAB
- `guitar_engine.py`：MIDI 產生、選用的 WAV 合成
- `requirements.txt`：Python 套件
- `.env.example`：環境變數範例

## MVP 範圍
目前定位為「情緒 → 四和弦 → 吉他音樂片段」，不是完整歌曲製作器，也不提供完整 TAB 編輯功能。
