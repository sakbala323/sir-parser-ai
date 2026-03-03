from paddleocr import PaddleOCR

# ✅ Enable angle classification HERE
ocr = PaddleOCR(lang="ta", use_angle_cls=True)


def extract_text(image_path):

    result = ocr.predict(image_path)

    lines = []

    # New PaddleOCR output format
    for block in result:
        for line in block["rec_texts"]:
            lines.append(line)

    return lines
