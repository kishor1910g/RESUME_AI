"""Verify the installation. Run:  python check_env.py"""
import importlib
from importlib.metadata import version
import sqlite3
import sys

PACKAGES = [("flask", "Flask"), ("pymupdf", "PyMuPDF"), ("docx", "python-docx"),
            ("reportlab", "reportlab"), ("numpy", "numpy"),
            ("sklearn", "scikit-learn"), ("torch", "torch"),
            ("transformers", "transformers"),
            ("sentence_transformers", "sentence-transformers")]


def main():
    ok = sys.version_info[:2] == (3, 10)
    print(f"[{'OK' if ok else 'WARN'}] Python {sys.version.split()[0]}")
    print(f"[OK] SQLite {sqlite3.sqlite_version}")

    failed = []
    for module, name in PACKAGES:
        try:
            importlib.import_module(module)
            print(f"[OK] {name} {version(name)}")
        except Exception as error:  # DLL errors are not ImportError
            failed.append(name)
            print(f"[FAIL] {name}: {error}")

    if "sentence-transformers" not in failed:
        print("Loading the AI model (first run downloads about 90 MB)...")
        try:
            from sentence_transformers import SentenceTransformer
            import config
            model = SentenceTransformer(config.MODEL_NAME, device="cpu")
            size = len(model.encode("test sentence"))
            print(f"[OK] AI model ready ({size}-dimension vectors)")
        except Exception as error:
            print(f"[WARN] AI model did not load: {error}")
            print("       Check your internet connection and run this again.")

    print("\nRESULT:", "FAILED - " + ", ".join(failed) if failed
          else "All packages installed.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
