import cv2
import os

OUTPUT_DIR = "uploads/blocks"


def detect_voter_blocks(image_path):

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    _, thresh = cv2.threshold(gray, 160, 255, cv2.THRESH_BINARY_INV)

    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    blocks = []
    saved = []
    count = 0

    for cnt in contours:

        x, y, w, h = cv2.boundingRect(cnt)

        if 350 < w < 900 and 180 < h < 450:

            duplicate = False
            for sx, sy, _, _ in saved:
                if abs(x - sx) < 25 and abs(y - sy) < 25:
                    duplicate = True
                    break

            if duplicate:
                continue

            crop = img[y : y + h, x : x + w]

            # ======================
            # Preserve HEADER AREA
            # ======================

            header_height = int(h * 0.22)

            header = crop[0:header_height, :]

            body = crop[header_height:h, :]

            # mask only photo in BODY
            photo_x1 = int(w * 0.72)
            photo_x2 = w - 5
            photo_y1 = int((h - header_height) * 0.15)
            photo_y2 = h - header_height - 5

            body[photo_y1:photo_y2, photo_x1:photo_x2] = 255

            crop = cv2.vconcat([header, body])

            # =============================
            # SMART PHOTO MASK
            # =============================
            photo_x1 = int(w * 0.72)
            photo_x2 = w - 5
            photo_y1 = int(h * 0.25)
            photo_y2 = h - 5

            crop[photo_y1:photo_y2, photo_x1:photo_x2] = 255  # white mask

            path = f"{OUTPUT_DIR}/block_{count}.png"
            cv2.imwrite(path, crop)

            blocks.append(path)
            saved.append((x, y, w, h))
            count += 1

    print(f"Detected voter blocks: {count}")

    return sorted(blocks)
