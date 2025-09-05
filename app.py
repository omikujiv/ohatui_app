import streamlit as st
import datetime as dt
import pickle
import ephem

# ==========================
# 月齢を計算する関数
# ==========================
def calc_moon_age(year: int, month: int, day: int) -> float:
    """年月日から月齢（日単位, 小数点あり）を計算"""
    known_new_moon = dt.datetime(2000, 1, 6, 18, 14)
    current = dt.datetime(year, month, day)
    days = (current - known_new_moon).days + (current - known_new_moon).seconds / 86400
    synodic_month = 29.530588853
    return days % synodic_month

def calc_moon_age(year: int, month: int, day: int) -> float:
    """月齢を計算する"""
    date = dt.date(year, month, day)
    obs = dt.Observer()
    obs.date = date
    moon = ephem.Moon(obs)
    return moon.phase  # 小数で返る（例: 8.8）

# ==========================
# 時刻 ⇔ 分 の変換関数
# ==========================
def hhmm_to_minutes(hhmm: str) -> int:
    hour, minute = map(int, hhmm.split(":"))
    return hour * 60 + minute

def minutes_to_hhmm(minutes: int) -> str:
    hour = minutes // 60
    minute = minutes % 60
    return f"{hour:02d}:{minute:02d}"

# ==========================
# モデルのロード
# ==========================
with open("model.pkl", "rb") as f:
    model = pickle.load(f)

# ==========================
# Streamlit UI
# ==========================
st.title("🌅 おはツイ予測アプリ")

st.write("入力された年月日・曜日・前日おはツイ時刻・最終ツイ時刻から、当日のおはツイ時刻を予測します。")

# 入力UI
year = st.number_input("年", min_value=2020, max_value=2030, value=2025)
month = st.number_input("月", min_value=1, max_value=12, value=9)
day = st.number_input("日", min_value=1, max_value=31, value=5)
weekday = st.selectbox("曜日", ["月", "火", "水", "木", "金", "土", "日"])

time_options = [f"{h:02d}:{m:02d}" for h in range(24) for m in range(0, 60, 5)]
prev_ohatui_time = st.selectbox("前日おはツイ時刻", time_options)
last_tweet_time = st.selectbox("最終ツイ時刻", time_options)

# 予測ボタン
if st.button("予測する"):
    prev_minutes = hhmm_to_minutes(prev_ohatui_time)
    last_minutes = hhmm_to_minutes(last_tweet_time)
    moon_age = calc_moon_age(year, month, day)
    weekday_idx = ["月", "火", "水", "木", "金", "土", "日"].index(weekday)

    # モデル入力ベクトル
    X_input = [[year, month, day, weekday_idx, prev_minutes, last_minutes, moon_age]]

    # 予測
    pred_minutes = model.predict(X_input)[0]
    pred_time = minutes_to_hhmm(int(pred_minutes))

    # 結果表示
    st.success(f"予測おはツイ時刻: **{pred_time}**")
    #st.caption(f"この日の月齢は {moon_age:.1f} 日です")
