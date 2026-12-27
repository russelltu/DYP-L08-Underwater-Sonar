"""DYP-L081MTW V3.0：唯讀三回波記錄與離線分析。"""
import argparse
import csv
import math
import statistics
import struct
import time
from datetime import datetime
from pathlib import Path

FIELDS = "time register tx rx valid D1_mm D2_mm D3_mm A1_mV A2_mV A3_mV".split()


def crc(data):
    value = 0xffff
    for byte in data:
        value ^= byte
        for _ in range(8):
            value = (value >> 1) ^ (0xa001 if value & 1 else 0)
    return value.to_bytes(2, "little")


# 站號 1，功能碼 03，一次讀取 0x0123 到 0x0128
BODY = bytes.fromhex("01 03 01 23 00 06")
QUERY = BODY + crc(BODY)


def decode(frame):
    if len(frame) != 17 or frame[:3] != bytes.fromhex("01 03 0c"):
        return None
    if crc(frame[:-2]) != frame[-2:]:
        return None
    return struct.unpack(">6H", frame[3:-2])


def capture(port, seconds, hz):
    import serial
    folder = Path("logs")
    folder.mkdir(exist_ok=True)
    path = folder / datetime.now().strftime("L08_%Y%m%d_%H%M%S_%f.csv")
    with (serial.Serial(port, 115200, timeout=0.18, write_timeout=1) as device,
          path.open("x", newline="") as out):
        writer = csv.writer(out)
        writer.writerow(FIELDS)
        print(path, flush=True)
        start = time.monotonic()
        try:
            while time.monotonic() - start < seconds:
                sent = time.monotonic()
                device.write(QUERY)
                frame = device.read(17)
                values = decode(frame)
                writer.writerow([time.time(), "0x123", QUERY.hex(" "), frame.hex(" "),
                                 values is not None, *(values or [""] * 6)])
                out.flush()
                print(round(sent-start, 2), values if values else "無有效封包", flush=True)
                time.sleep(max(0, min(start+seconds, sent+1/hz)-time.monotonic()))
        except KeyboardInterrupt:
            print("已停止，保留已記錄資料")
    return path


def summarize(path):
    frames = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if bytes.fromhex(row.get("tx", "")) == QUERY:
                frames.append(decode(bytes.fromhex(row["rx"])))
    if not frames:
        raise ValueError("找不到三回波整組查詢")
    good = [v for v in frames if v is not None]
    print(path.name, "有效封包", len(good), "/", len(frames))
    for i in range(3):
        pairs = [(v[i], v[i+3]) for v in good if 50 <= v[i] <= 8000]
        print("回波", i+1, "有效筆數", len(pairs))
        if good:
            print(f"有效率（收到有效封包）{len(pairs)/len(good):.2%}，全部請求 {len(pairs)/len(frames):.2%}")
        for label, col in zip(["距離 mm", "振幅 mV"], zip(*pairs)):
            print(label, "最小 / 中位 / 最大", min(col), statistics.median(col), max(col))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--port", help="例如 COM6")
    mode.add_argument("--analyze", type=Path, help="三回波 CSV")
    p.add_argument("--seconds", type=float, default=30)
    p.add_argument("--hz", type=float, default=10)
    args = p.parse_args()
    if not (0 < args.hz <= 30 and math.isfinite(args.seconds) and args.seconds > 0):
        p.error("頻率須大於 0 且不超過 30 Hz，秒數須為正有限值")
    summarize(args.analyze or capture(args.port, args.seconds, args.hz))
