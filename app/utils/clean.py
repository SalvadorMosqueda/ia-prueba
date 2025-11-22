import re

def clean_text(text: str) -> str:
    # Quitar markdown **bold**
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    # Quitar markdown *italic*
    text = re.sub(r"\*(.*?)\*", r"\1", text)
    # Quitar emojis comunes (rápido y suficiente)
    text = re.sub(r"[^\w\s\.,;:!?íóéáñÍÓÉÁÑ/()-]", "", text)
    # Quitar dobles espacios
    text = re.sub(r"\s+", " ", text).strip()
    return text