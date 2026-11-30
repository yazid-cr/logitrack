import base64
import io
from PIL import Image
import os


def charger_image_base64(chemin_fichier: str) -> str:
    """
    Charge une image depuis un fichier et la convertit en base64.

    Args:
        chemin_fichier: Chemin vers le fichier image

    Returns:
        str: Image encodée en base64
    """
    with open(chemin_fichier, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def image_bytes_to_base64(image_bytes: bytes) -> str:
    """Convertit des bytes d'image en base64."""
    return base64.b64encode(image_bytes).decode("utf-8")


def preprocesser_image(image_bytes: bytes, max_size: int = 1920) -> bytes:
    """
    Prétraite une image pour l'optimiser avant envoi au VLM.
    - Redimensionne si trop grande
    - Convertit en JPEG pour réduire la taille

    Args:
        image_bytes: Bytes de l'image source
        max_size: Taille maximale (largeur ou hauteur)

    Returns:
        bytes: Image traitée
    """
    img = Image.open(io.BytesIO(image_bytes))

    # Convertir en RGB si nécessaire (pour JPEG)
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")

    # Redimensionner si trop grande
    if max(img.width, img.height) > max_size:
        ratio = max_size / max(img.width, img.height)
        new_w = int(img.width * ratio)
        new_h = int(img.height * ratio)
        img = img.resize((new_w, new_h), Image.LANCZOS)

    # Sauvegarder en JPEG
    output = io.BytesIO()
    img.save(output, format="JPEG", quality=85, optimize=True)
    return output.getvalue()


def extraire_texte_pdf(chemin_pdf: str) -> str:
    """
    Extrait le texte d'un fichier PDF.

    Args:
        chemin_pdf: Chemin vers le fichier PDF

    Returns:
        str: Texte extrait
    """
    try:
        import pypdf
        texte = ""
        with open(chemin_pdf, "rb") as f:
            reader = pypdf.PdfReader(f)
            for page in reader.pages:
                texte += page.extract_text() + "\n"
        return texte.strip()
    except Exception as e:
        return f"Erreur extraction PDF : {str(e)}"


def extraire_texte_image_ocr(chemin_image: str) -> str:
    """
    Extrait le texte d'une image via OCR (Tesseract).

    Args:
        chemin_image: Chemin vers le fichier image

    Returns:
        str: Texte extrait
    """
    try:
        import pytesseract
        img = Image.open(chemin_image)
        texte = pytesseract.image_to_string(img, lang="fra")
        return texte.strip()
    except Exception as e:
        return f"Erreur OCR : {str(e)}"
