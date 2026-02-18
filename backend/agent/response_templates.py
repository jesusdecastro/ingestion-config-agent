"""Response templates for multi-language support."""

from typing import Dict


class ResponseTemplates:
    """Multi-language response templates for agent messages."""

    TEMPLATES: Dict[str, Dict[str, str]] = {
        "en": {
            "contract_valid": "✅ I've generated a valid ODCS contract. {reason}\n\nReview the proposed changes below and click Accept to apply them.",
            "contract_generated": "✅ I've generated an ODCS contract. {reason}\n\nThe contract is ready to use. You can review and refine it in the IDE if needed.",
            "contract_with_issues": "⚠️ I've generated an ODCS contract but it has validation issues. {reason}\n\nReview and fix the issues before accepting.",
        },
        "es": {
            "contract_valid": "✅ He generado un contrato ODCS válido. {reason}\n\nRevisa los cambios propuestos y haz clic en Aceptar para aplicarlos.",
            "contract_generated": "✅ He generado un contrato ODCS. {reason}\n\nEl contrato está listo para usar. Puedes revisarlo y refinarlo en el IDE si es necesario.",
            "contract_with_issues": "⚠️ He generado un contrato ODCS pero tiene problemas de validación. {reason}\n\nRevisa y corrige los problemas antes de aceptar.",
        },
        "fr": {
            "contract_valid": "✅ J'ai généré un contrat ODCS valide. {reason}\n\nExaminez les modifications proposées et cliquez sur Accepter pour les appliquer.",
            "contract_generated": "✅ J'ai généré un contrat ODCS. {reason}\n\nLe contrat est prêt à l'emploi. Vous pouvez le réviser et l'affiner dans l'IDE si nécessaire.",
            "contract_with_issues": "⚠️ J'ai généré un contrat ODCS mais il a des problèmes de validation. {reason}\n\nExaminez et corrigez les problèmes avant d'accepter.",
        },
    }

    @classmethod
    def get_template(cls, language: str, template_key: str, **kwargs) -> str:
        """
        Get formatted template for language.

        :param language: Language code (en, es, fr)
        :param template_key: Template key
        :param kwargs: Format arguments
        :returns: Formatted template string
        """
        # Default to English if language not supported
        lang_templates = cls.TEMPLATES.get(language, cls.TEMPLATES["en"])
        template = lang_templates.get(template_key, cls.TEMPLATES["en"][template_key])
        return template.format(**kwargs)

    @classmethod
    def detect_language(cls, text: str) -> str:
        """
        Detect language from text.

        :param text: Input text
        :returns: Language code (en, es, fr)
        """
        text_lower = text.lower()

        # Spanish indicators
        spanish_words = [
            "genera",
            "crea",
            "haz",
            "contrato",
            "por favor",
            "necesito",
            "quiero",
            "ayuda",
            "validar",
        ]
        if any(word in text_lower for word in spanish_words):
            return "es"

        # French indicators
        french_words = [
            "générer",
            "créer",
            "contrat",
            "s'il vous plaît",
            "besoin",
            "veux",
            "aide",
            "valider",
        ]
        if any(word in text_lower for word in french_words):
            return "fr"

        # Default to English
        return "en"
