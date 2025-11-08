import pytesseract
from pdf2image import convert_from_bytes

def extract_text_from_pdf(file):
    images = convert_from_bytes(
        file.read(),
        poppler_path=r"C:\Users\navee\Desktop\Release-25.07.0-0\poppler-25.07.0\Library\bin"
    )

    text = ""
    for img in images:
        text += pytesseract.image_to_string(img)
    return text
