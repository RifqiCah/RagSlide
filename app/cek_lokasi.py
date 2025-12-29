import sys
import os

print("--- DIAGNOSA JALUR ---")
try:
    import langchain
    print(f"✅ LangChain ditemukan di: {langchain.__file__}")
    print(f"📂 Folder induknya: {os.path.dirname(langchain.__file__)}")
except ImportError:
    print("❌ LangChain tidak ditemukan sama sekali.")

print("\n--- ISI FOLDER PROJECT ---")
print(os.listdir("."))