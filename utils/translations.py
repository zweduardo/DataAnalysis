TEXT = {
    "pt-BR": {
        "app_title": "DataInsight",
        "upload": "Envie um arquivo",
        "upload_help": "CSV ou Excel, até 10.000 linhas.",
        "language": "Idioma",
        "settings": "Configurações",
        "about": "Sobre",
        "about_text": "Análise exploratória acessível, com resultados automáticos.",
        "no_data": "Envie um arquivo para começar.",
        "preview": "Prévia dos dados",
        "profiling": "Saúde dos dados",
        "cleaning": "Tratamento",
        "analysis": "Análise",
        "findings": "Principais descobertas",
        "rows": "Linhas",
        "columns": "Colunas",
        "missing": "Valores faltantes",
        "duplicates": "Linhas duplicadas",
        "numeric": "Numéricas",
        "categorical": "Categóricas",
        "datetime": "Datas",
        "target": "Variável-alvo (opcional)",
        "target_help": (
            "Escolha uma variável para priorizar suas relações; "
            "sem escolha, a análise é exploratória."
        ),
        "download": "Baixar dados tratados",
        "reset": "Reverter tudo",
        "actions": "Ações aplicadas",
        "technical": "Detalhes técnicos",
        "no_findings": "Ainda não há descobertas relevantes.",
        "original": "Original",
        "working": "Tratado",
    },
    "en": {
        "app_title": "DataInsight",
        "upload": "Upload a file",
        "upload_help": "CSV or Excel, up to 10,000 rows.",
        "language": "Language",
        "settings": "Settings",
        "about": "About",
        "about_text": "Accessible exploratory analysis with automatic results.",
        "no_data": "Upload a file to begin.",
        "preview": "Data preview",
        "profiling": "Data health",
        "cleaning": "Cleaning",
        "analysis": "Analysis",
        "findings": "Top findings",
        "rows": "Rows",
        "columns": "Columns",
        "missing": "Missing values",
        "duplicates": "Duplicate rows",
        "numeric": "Numeric",
        "categorical": "Categorical",
        "datetime": "Datetime",
        "target": "Target variable (optional)",
        "target_help": (
            "Choose a variable to prioritize its relationships; "
            "leave empty for exploratory analysis."
        ),
        "download": "Download cleaned data",
        "reset": "Reset all",
        "actions": "Applied actions",
        "technical": "Technical details",
        "no_findings": "No relevant findings yet.",
        "original": "Original",
        "working": "Cleaned",
    },
}
TOOLTIPS = {
    "mean": {
        "pt-BR": "Soma dos valores dividida pela quantidade; valores extremos podem influenciá-la.",
        "en": "Sum of values divided by their count; extreme values can affect it.",
    },
    "median": {
        "pt-BR": "Valor central quando os dados são ordenados; é mais resistente a extremos.",
        "en": "Middle value after sorting; it is more resistant to extremes.",
    },
    "std": {
        "pt-BR": "Mostra quanto os valores se espalham em torno da média.",
        "en": "Shows how spread out values are around the mean.",
    },
    "correlation": {
        "pt-BR": "Mede o quanto duas variáveis variam juntas. Não prova causa e efeito.",
        "en": "Measures how two variables change together. It does not prove causation.",
    },
    "p_value": {
        "pt-BR": (
            "Indica quão compatível o resultado é com o acaso. "
            "Menor que 0,05 é geralmente considerado significativo."
        ),
        "en": (
            "Indicates how compatible a result is with chance. "
            "Below 0.05 is commonly considered significant."
        ),
    },
}


def t(key, lang="pt-BR"):
    return TEXT.get(lang, TEXT["pt-BR"]).get(key, key)


def tip(key, lang="pt-BR"):
    return TOOLTIPS.get(key, {}).get(lang, "")
