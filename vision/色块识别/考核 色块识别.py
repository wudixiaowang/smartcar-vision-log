# 系统先将图像由 RGB 转为 HSV 空间,通过设定 H、S、V 阈值分割出目标色块;
# 再经形态学开闭运算去除噪点并填补空洞;
# 最后用轮廓检测提取色块外接矩形,以矩形中心作为色块位置输出

import cv2
import numpy as np
from pathlib import Path

FOLDER = Path(r"D:\User_Desktop\shuru")
OUT = Path(r"D:\User_Desktop\shuchu")
OUT.mkdir(exist_ok=True)

files = sorted(FOLDER.glob("*.*"))
print("共", len(files), "个文件")

for p in files:
    img = cv2.imdecode(np.fromfile(str(p), dtype=np.uint8), cv2.IMREAD_COLOR)        # ③
    if img is None:
        continue
    blur = cv2.GaussianBlur(img, (5, 5), 0)       # ④
    hsv = cv2.cvtColor(blur, cv2.COLOR_BGR2HSV)        # ⑤
    


    LOWER_P = np.array([125, 100, 15]);  UPPER_P = np.array([165, 255, 255])
    LOWER_Y = np.array([28, 100, 28]);   UPPER_Y = np.array([50, 255, 255])
    LOWER_B = np.array([85, 60, 25]);  UPPER_B = np.array([124, 255, 255])   # 青蓝都有:实测 H≈95 S≈84,上限压在紫色之下
    

    mask_p = cv2.inRange(hsv, LOWER_P, UPPER_P)
    mask_y = cv2.inRange(hsv, LOWER_Y, UPPER_Y)
    mask_b = cv2.inRange(hsv, LOWER_B, UPPER_B)
    mask = cv2.bitwise_or(mask_p, mask_y, mask_b)        
    

    def on_mouse(event, x, y, flags, param):          
        if event == cv2.EVENT_LBUTTONDOWN:
            h, s, v = hsv[y, x]                       
            print(f"H={h} S={s} V={v}")

    cv2.namedWindow("image")
    cv2.setMouseCallback("image", on_mouse)

    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))   # 框多大面积

    clean = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)     # 开:抹小白点
    clean = cv2.morphologyEx(clean, cv2.MORPH_CLOSE, kernel)   # 闭:补黑洞

    contours, _ = cv2.findContours(clean, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    for c in contours:                             # 每个白斑逐个审
        if cv2.contourArea(c) < 500:              # 面积太小 → 扔掉(噪点)
            continue
        rect = cv2.minAreaRect(c)                  # 最小外接矩形
        (cx, cy), (w, h), angle = rect             # 中心、宽高、旋转角 minAreaRect 返回的就是 (中心点, (宽, 高), 角度)
        box = cv2.boxPoints(rect).astype(int)      # 把"矩形"换成 4 个顶点的坐标(浮点数),.astype(int) 转成整数给画图用;
        block = np.zeros(mask.shape, np.uint8)          # 把这块轮廓填实,统计里面各颜色像素谁多
        cv2.drawContours(block, [c], -1, 255, -1)
        n_p = cv2.countNonZero(cv2.bitwise_and(mask_p, block))
        n_y = cv2.countNonZero(cv2.bitwise_and(mask_y, block))
        n_b = cv2.countNonZero(cv2.bitwise_and(mask_b, block))
        counts = {"purple": n_p, "yellow": n_y, "blue": n_b}
        label = max(counts, key=counts.get)

        cv2.drawContours(img, [box], -1, (0, 0, 0), 2)                    # 黑框
        cv2.circle(img, (int(cx), int(cy)), 4, (0, 0, 255), -1)           # 红色中心点
        tx, ty = int(box[:, 0].min()), int(box[:, 1].min()) - 12          # 标签写在框左上角
        cv2.putText(img, label, (tx, max(ty, 30)),                        # putText 不支持中文,用英文
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 0), 3)
        print(f"{label:6s} 中心 ({int(cx)}, {int(cy)}) 面积 {cv2.contourArea(c):.0f}")


   
    ok, buf = cv2.imencode(p.suffix, img)
    buf.tofile(str(OUT / f"{p.stem}_result{p.suffix}"))

    cv2.imshow("image", img)
    cv2.imshow("hsv", hsv)
    cv2.imshow("mask", mask)
    if cv2.waitKey(0) & 0xFF == ord("q"):
        break
   