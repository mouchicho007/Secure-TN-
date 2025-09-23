import openai
import os

# Assurez-vous que OPENAI_API_KEY est défini dans les variables d'environnement de Render
openai.api_key = os.getenv("OPENAI_API_KEY")

def generate_explanation(alert):
    """Construit un prompt et interroge un LLM pour obtenir une explication."""
    
    prompt = f"""
    Tu es "Manus", un expert en cybersécurité de classe mondiale.
    Analyse l'alerte de sécurité suivante et fournis une explication claire et concise en français.
    
    L'explication doit inclure :
    1.  **Résumé de la Menace** : Qu'est-ce qui s'est passé, en termes simples ?
    2.  **Impact Potentiel** : Quel est le risque pour l'entreprise ? (ex: vol de données, prise de contrôle d'un compte).
    3.  **Étapes de Remédiation Recommandées** : Une liste d'actions concrètes que l'analyste doit entreprendre.

    Voici les détails de l'alerte :
    - Titre : {alert.title}
    - Description : {alert.description}
    - Sévérité : {alert.severity}
    - Horodatage : {alert.timestamp.isoformat()}

    Fournis la réponse au format Markdown.
    """
    
    try:
        # Vérifier si la clé API est définie
        if not openai.api_key:
            return "Erreur: La clé API OpenAI n'est pas configurée. Impossible de générer l'explication."

        response = openai.ChatCompletion.create(
            model="gpt-4-turbo", # ou un autre modèle performant
            messages=[
                {"role": "system", "content": "Tu es Manus, un expert en cybersécurité."}, # Rôle du système
                {"role": "user", "content": prompt}
            ]
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Erreur lors de la génération de l'explication : {e}"


