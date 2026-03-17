from textblob import TextBlob

def analizar_aspectos(texto, es_positivo=True):
    texto = texto.lower()
    aspectos_pos = {
        "Alta Calidad": ["excelente", "bueno", "calidad", "original", "duradero", "perfecto", "increible", "mejor", "impecable", "bonito", "recomiendo"],
        "Envío Veloz": ["rápido", "antes", "veloz", "llegó pronto", "entrega", "empaquetado", "envío", "tiempo"],
        "Buen Precio": ["barato", "económico", "precio", "oferta", "vale", "costo", "accesible", "ajustado"],
        "Funcionalidad": ["fácil", "sencillo", "práctico", "funciona", "cumple", "genial", "bien"]
    }
    aspectos_neg = {
        "Calidad Baja": ["material", "frágil", "rompió", "feo", "malo", "pésimo", "defectuoso", "rayado", "usado"],
        "Envío Lento": ["tardó", "tarde", "paquete", "demora", "golpeado", "sucio", "retraso"],
        "Precio Caro": ["caro", "costo", "estafa", "dinero", "carisimo", "robo"],
        "Falla Técnica": ["batería", "lento", "falla", "sirve", "error", "calienta", "descarga", "pantalla"]
    }
    
    diccionario = aspectos_pos if es_positivo else aspectos_neg
    for cat, palabras in diccionario.items():
        if any(p in texto for p in palabras):
            return cat
    return "Opinión General"

def predecir_complejo(texto):
    t = texto.lower()
    # Análisis de polaridad con TextBlob
    analysis = TextBlob(texto)
    score = analysis.sentiment.polarity
    
    # Alertas negativas inmediatas
    alertas_negativas = ["malo", "pésimo", "no sirve", "estafa", "decepción", "dañado", "roto", "fallo", "horrible"]
    
    if any(p in t for p in alertas_negativas) or score < -0.1:
        return "NEGATIVO", [analizar_aspectos(t, es_positivo=False)]
    
    # Lógica para NEUTRAL (Poca emoción o comentarios muy cortos/objetivos)
    if -0.1 <= score <= 0.1 and not any(p in t for p in ["excelente", "perfecto", "bueno", "bien"]):
        return "NEUTRAL", ["Sin comentarios específicos"]
    
    return "POSITIVO", [analizar_aspectos(t, es_positivo=True)]