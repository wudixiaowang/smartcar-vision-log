from pathlib import Path
import cv2
from ultralytics import YOLO

INPUT = Path("D:/User_Desktop/input")
OUTPUT = Path("D:/User_Desktop/output")
OUTPUT.mkdir(exist_ok=True)

model = YOLO(r"D:\Hermes\vision\yolov8n.pt")

for result in model(INPUT, stream=True, conf=0.25):
    src = Path(result.path)
    out = OUTPUT / f"{src.stem}.jpg"

    ok, buf = cv2.imencode(".jpg", result.plot())
    if not ok:
        print(f"编码失败，跳过: {src.name}")
        continue
    out.write_bytes(buf.tobytes())

    names = [result.names[int(c)] for c in result.boxes.cls]
    print(f"{src.name} -> {out.name} | 检测到 {len(names)} 个: {names}")