import os
from pathlib import Path

import requests
import pandas as pd
from dotenv import load_dotenv

# プロジェクトのルートディレクトリ
ROOT = Path(__file__).resolve().parents[1]

# API認証情報の読み込み
load_dotenv(ROOT / "API.env")

CHANNEL_ID = os.getenv("THINGSPEAK_CHANNEL_ID")
READ_KEY = os.getenv("THINGSPEAK_READ_KEY")

if not CHANNEL_ID or not READ_KEY:
    raise SystemExit("API.envの設定を確認してください")

# ThingSpeak REST API
URL = f"https://api.thingspeak.com/channels/{CHANNEL_ID}/feeds.json"

# データの取得
try:
    response = requests.get(
        URL,
        params={
            "api_key": READ_KEY,
            "results": 2880
        },
        timeout=15
    )
except requests.RequestException:
    raise SystemExit("ThingSpeakへの接続に失敗しました")

if response.status_code != 200:
    raise SystemExit(f"HTTPエラー: {response.status_code}")

feeds = response.json().get("feeds", [])

if not feeds:
    raise SystemExit("測定データがありません")

df = pd.DataFrame(feeds)

# UTCから日本時間への変換
df["created_at"] = pd.to_datetime(
    df["created_at"], utc=True
).dt.tz_convert("Asia/Tokyo").dt.tz_localize(None)

# フィールド名の変更
df = df.rename(columns={
    "created_at": "timestamp",
    "field1": "power_mw",
    "field2": "voltage_v",
    "field3": "current_ma"
})

columns = [
    "timestamp",
    "entry_id",
    "power_mw",
    "voltage_v",
    "current_ma"
]

df = df.reindex(columns=columns)

# 数値型への変換
for col in columns[2:]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# 時系列順に並べ替え
df = df.sort_values("timestamp")

# CSV出力
output = ROOT / "data" / "solar_data.csv"
output.parent.mkdir(exist_ok=True)

df.to_csv(output, index=False, encoding="utf-8-sig")

print("ThingSpeak データ取得成功")
print(f"取得件数: {len(df)}")
print(f"保存先: {output}")
print(df.tail())