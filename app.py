from flask import Flask, request
from parser.pdf_splitter import pdf_to_images
from parser.ocr_engine import extract_text
from parser.voter_parser import parse_voters
from parser.block_detector import detect_voter_blocks
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import pandas as pd
import os
import traceback
import threading

app = Flask(__name__)

UPLOAD_DIR = "uploads"
OUTPUT_DIR = "output"

# ✅ Global OCR lock (important)
ocr_lock = threading.Lock()


@app.route("/parse", methods=["POST"])
def parse_pdf():

    try:
        print("\n===== NEW REQUEST RECEIVED =====")
        print("Incoming files:", request.files)

        if "file" not in request.files:
            return {"error": "No file uploaded"}, 400

        file = request.files.get("file")

        if file.filename == "":
            return {"error": "Empty filename"}, 400

        os.makedirs(UPLOAD_DIR, exist_ok=True)
        os.makedirs(OUTPUT_DIR, exist_ok=True)

        pdf_path = os.path.join(UPLOAD_DIR, "input.pdf")
        file.save(pdf_path)

        print("File saved successfully:", pdf_path)

        # -------------------------
        # PDF → IMAGE
        # -------------------------
        pages = pdf_to_images(pdf_path, debug=False)

        voters = []

        # -------------------------
        # PAGE LOOP
        # -------------------------
        for page in pages:

            print("Detecting voter blocks...")
            blocks = detect_voter_blocks(page)

            print("Starting parallel OCR...")

            def ocr_worker(block):

                with ocr_lock:
                    text_lines = extract_text(block)

                voter = parse_voters(text_lines)
                return voter

            with ThreadPoolExecutor(max_workers=6) as executor:
                results = executor.map(ocr_worker, blocks)

            for v in results:
                if v:
                    voters.append(v)

        print(f"✅ Total voters extracted: {len(voters)}")

        voters = sorted(
            voters, key=lambda x: int(x["serial_no"]) if x.get("serial_no") else 99999
        )

        # -------------------------
        # EXPORT EXCEL
        # -------------------------

        df = pd.DataFrame(voters)

        if not df.empty:

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            excel_path = os.path.join(OUTPUT_DIR, f"voters_{timestamp}.xlsx")

            try:
                df.to_excel(excel_path, index=False)
                print("Excel created:", excel_path)

            except PermissionError:
                print("⚠ Excel file open. Creating alternate file...")
                excel_path = os.path.join(OUTPUT_DIR, f"voters_backup_{timestamp}.xlsx")
                df.to_excel(excel_path, index=False)
                print("Backup Excel created:", excel_path)

        else:
            print("WARNING: No voter data extracted")

        return {"status": "success", "voters_found": len(voters)}

    except Exception as e:
        print("\n🔥 ERROR OCCURRED")
        traceback.print_exc()
        return {"error": str(e)}, 500


if __name__ == "__main__":
    print("Starting SIR Parser Server...")
    app.run(host="0.0.0.0", port=5001, debug=False, use_reloader=False)
