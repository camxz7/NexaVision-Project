"""Adaptación de resultados de manos sin perder puntos sin clasificación."""

def format_hands(landmarks, gestures, convert):
    results = []
    for index, hand in enumerate(landmarks):
        categories = gestures[index] if index < len(gestures) else []
        category = categories[0] if categories else None
        results.append({
            "p": convert(hand),
            "name": category.category_name if category else "",
            "score": category.score if category else 0,
        })
    return results
