"""Save the fictional resumes as files.  Run:  python make_samples.py"""
import os

import sample_data

FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_resumes")


def main():
    os.makedirs(FOLDER, exist_ok=True)
    for name, content in sample_data.files():
        with open(os.path.join(FOLDER, name), "wb") as handle:
            handle.write(content)
    with open(os.path.join(FOLDER, "Scanned_no_text.pdf"), "wb") as handle:
        handle.write(sample_data.pdf_bytes(""))  # behaves like a scan
    print("Sample resumes created in", FOLDER)


if __name__ == "__main__":
    main()
