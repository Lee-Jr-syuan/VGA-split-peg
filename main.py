# VGA拼接系統

import cv2
import numpy as np
import os

# --- 設定參數 ---
TARGET_Q = "Q1"  # 修改此處切換資料夾 (Q1, Q2...Q7)
BASE_PATH = f"./{TARGET_Q}"
FILES = ["A", "B", "C", "D"]
WIDTH, HEIGHT = 640, 360  # 單個畫面的寬高
FPS = 30

def get_file_path(q_name, suffix):
    """根據規則尋找檔案，支援影片與圖片"""
    prefix = q_name[1:] # 取得數字部分
    filename_base = f"{prefix}{suffix}"
    valid_exts = ['.mp4', '.avi', '.mov', '.jpg', '.png', '.jpeg']
    
    for ext in valid_exts:
        path = os.path.join(BASE_PATH, filename_base + ext)
        if os.path.exists(path):
            return path, ext in ['.mp4', '.avi', '.mov']
    return None, False

def main():
    caps = []
    is_video = []
    
    # 1. 初始化讀取器
    for f_suffix in FILES:
        path, is_vid = get_file_path(TARGET_Q, f_suffix)
        if path:
            if is_vid:
                caps.append(cv2.VideoCapture(path))
            else:
                img = cv2.imread(path)
                caps.append(cv2.resize(img, (WIDTH, HEIGHT)))
            is_video.append(is_vid)
        else:
            # 若檔案不存在，放一張黑圖
            caps.append(np.zeros((HEIGHT, WIDTH, 3), np.uint8))
            is_video.append(False)

    out = None
    recording = False
    print("操作說明: [R] 開始錄影 | [S] 停止錄影 | [Q] 退出")

    while True:
        frames = []
        for i, cap in enumerate(caps):
            if is_video[i]:
                ret, frame = cap.read()
                if not ret: # 影片結束則重頭播放
                    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    ret, frame = cap.read()
                frames.append(cv2.resize(frame, (WIDTH, HEIGHT)))
            else:
                # 圖片直接使用
                frames.append(cap)

        # 2. 拼接畫面 (2x2)
        top_row = np.hstack((frames[0], frames[1]))
        bottom_row = np.hstack((frames[2], frames[3]))
        canvas = np.vstack((top_row, bottom_row))

        # 3. 顯示與錄影處理
        display_canvas = canvas.copy()
        if recording:
            cv2.circle(display_canvas, (30, 30), 15, (0, 0, 255), -1)
            cv2.putText(display_canvas, "REC", (55, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            out.write(canvas)

        cv2.imshow(f"System - {TARGET_Q}", display_canvas)

        # 4. 鍵盤指令
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('r') and not recording:
            fourcc = cv2.VideoWriter_fourcc(*'XVID')
            out = cv2.VideoWriter(f'output_{TARGET_Q}.avi', fourcc, FPS, (WIDTH*2, HEIGHT*2))
            recording = True
            print("錄影開始...")
        elif key == ord('s') and recording:
            recording = False
            out.release()
            print("錄影儲存完畢。")

    # 釋放資源
    for c in caps:
        if isinstance(c, cv2.VideoCapture):
            c.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()