from config import CORRELATION_STRONG


def _fmt_p(p):
    return "< 0.001" if p < 0.001 else f"= {p:.3f}"


def generate_insights(profile, correlations, group_results, redundancies, lang="pt-BR"):
    pt = lang == "pt-BR"
    insights = []
    for _, row in correlations.head(20).iterrows():
        if abs(row.r) >= CORRELATION_STRONG:
            direction = "positiva" if row.r > 0 else "negativa"
            strength = "forte"
            text = (
                f"{row.a} e {row.b} têm uma correlação {strength} e {direction} (r = {row.r:.2f})."
                if pt
                else (
                    f"{row.a} and {row.b} "
                    f"have a strong {('positive' if row.r > 0 else 'negative')} "
                    f"correlation (r = {row.r:.2f})."
                )
            )
            insights.append(
                {
                    "kind": "link",
                    "score": abs(row.r) * 100 + (1 - row.p_value) * 10,
                    "text": text,
                    "technical": f"{row.method.title()}, p {_fmt_p(row.p_value)}",
                }
            )
    for _, row in redundancies.iterrows():
        text = (
            f"{row.a} e {row.b} parecem medir quase a mesma coisa (r = {row.r:.2f}). "
            "Considere usar apenas uma."
            if pt
            else (
                f"{row.a} and {row.b} appear to measure nearly the same thing (r = {row.r:.2f}). "
                "Consider keeping only one."
            )
        )
        insights.append(
            {
                "kind": "repeat",
                "score": abs(row.r) * 95,
                "text": text,
                "technical": "Feature redundancy",
            }
        )
    for _, row in group_results.head(10).iterrows():
        text = (
            f"{row.numeric} varia de forma relevante entre os grupos de {row.category}."
            if pt
            else f"{row.numeric} differs meaningfully across {row.category} groups."
        )
        insights.append(
            {
                "kind": "bolt",
                "score": (1 - row.p_value) * 80,
                "text": text,
                "technical": f"{row.test}, p {_fmt_p(row.p_value)}",
            }
        )
    for alert in profile["alerts"]:
        insights.append(
            {
                "kind": "warning",
                "score": 45,
                "text": alert["text"],
                "technical": "Data quality alert",
            }
        )
    return sorted(insights, key=lambda x: x["score"], reverse=True)
