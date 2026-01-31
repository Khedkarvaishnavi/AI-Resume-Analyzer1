# import pdfplumber
# from pdf2image import convert_from_path
# import pytesseract

# def extract_text_from_pdf(path):
#     text = ""

#     # ---------- TEXT PDF ----------
#     try:
#         with pdfplumber.open(path) as pdf:
#             for page in pdf.pages:
#                 t = page.extract_text()
#                 if t:
#                     text += t
#     except:
#         pass

#     # ---------- OCR FALLBACK ----------
#     if len(text.strip()) < 50:
#         images = convert_from_path(path)
#         for img in images:
#             text += pytesseract.image_to_string(img)

#     return text.strip()


import pdfplumber
from pdf2image import convert_from_path
import pytesseract

#  CHANGE this if poppler is in a different location
POPPLER_PATH = r"C:\poppler\Library\bin"

def extract_text_from_pdf(path):
    text = ""

    # ---------- TEXT PDF ----------
    try:
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                t = page.extract_text()
                if t:
                    text += t + " "
    except Exception as e:
        print("PDFPlumber error:", e)

    # ---------- OCR FALLBACK ----------
    if len(text.strip()) < 150:
        try:
            images = convert_from_path(
                path,
                poppler_path=POPPLER_PATH
            )
            for img in images:
                text += pytesseract.image_to_string(img)
        except Exception as e:
            print("OCR error:", e)

    return text.strip()
