try:
    import pdfplumber
    print("pdfplumber: OK")
except ImportError:
    print("pdfplumber: NOT INSTALLED")

try:
    import fitz
    print("PyMuPDF (fitz): OK")
except ImportError:
    print("PyMuPDF (fitz): NOT INSTALLED")

try:
    from sentence_transformers import SentenceTransformer
    print("sentence-transformers: OK")
except ImportError:
    print("sentence-transformers: NOT INSTALLED")

try:
    import faiss
    print("faiss: OK")
except ImportError:
    print("faiss: NOT INSTALLED")

try:
    import torch
    print("torch: OK")
except ImportError:
    print("torch: NOT INSTALLED")

try:
    import transformers
    print("transformers: OK")
except ImportError:
    print("transformers: NOT INSTALLED")

try:
    import gradio
    print("gradio: OK")
except ImportError:
    print("gradio: NOT INSTALLED")

print("Import test completed.")
