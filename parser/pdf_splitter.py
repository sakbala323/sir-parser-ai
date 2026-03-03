from pdf2image import convert_from_path
import os

UPLOAD_DIR = "uploads"


def pdf_to_images(pdf_path, debug=False):

    if not os.path.exists(UPLOAD_DIR):
        os.makedirs(UPLOAD_DIR)

    print("Converting PDF to images...")

    images = convert_from_path(pdf_path, dpi=300)

    paths = []

    for i, img in enumerate(images):
        path = os.path.join(UPLOAD_DIR, f"page_{i}.png")
        img.save(path, "PNG")

        print(f"Saved page image: {path}")

        # Optional debug visualization
        if debug and i == 0:
            img.show()

        paths.append(path)

    print(f"Total pages converted: {len(paths)}")

    return paths