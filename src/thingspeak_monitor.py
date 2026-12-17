import sys
import time
import subprocess
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]
READER = ROOT / "src" / "thingspeak_reader.py"

INTERVAL = 30

print("=== ThingSpeak 自動監視システム ===")
print(f"更新間隔: {INTERVAL}秒")
print("Ctrl+C で停止")

try:
    while True:
        start = time.monotonic()

        print(f"\n[{datetime.now():%Y-%m-%d %H:%M:%S}]")

        try:
            subprocess.run(
                [sys.executable, str(READER)],
                cwd=ROOT,
                check=True,
                timeout=60
            )

        except subprocess.TimeoutExpired:
            print("[ERROR] 通信タイムアウト")

        except subprocess.CalledProcessError:
            print("[ERROR] データ取得失敗")

        elapsed = time.monotonic() - start
        time.sleep(max(0, INTERVAL - elapsed))

except KeyboardInterrupt:
    print("\n監視システムを停止しました")