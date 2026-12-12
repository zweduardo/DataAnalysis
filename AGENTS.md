# DataInsights

Regras globais: `~/projects/AGENTS.md`.

## O que é
DataInsights é um workspace acessível de análise exploratória de dados, feito para pesquisadores e equipes tirarem respostas úteis de arquivos CSV/Excel sem formação em estatística.

- Perfila saúde dos dados: valores ausentes, duplicatas, outliers e tipos de coluna.
- Aplica limpeza conservadora e reproduzível, sem alterar o arquivo original.
- Sugere escalonamento, encoding e checagem de features redundantes.
- Gera estatísticas descritivas, correlações (Pearson, Spearman, Kendall ou automática), comparações entre grupos e associações categóricas.
- Ranqueia os achados em linguagem simples, mostra heatmap por padrão (gráficos customizados opcionais) e exporta o dataset limpo.

## Stack
Python + Streamlit; pandas, numpy, scipy, scikit-learn, plotly, statsmodels, chardet e openpyxl (ver `requirements.txt`).

## Estrutura
- `app.py` — interface Streamlit e orquestração do pipeline.
- `modules/` — carregamento de arquivos, profiling, limpeza, feature engineering, estatística e insights.
- `utils/` — traduções, helpers de plotagem e de estatística pura.
- `tests/` — verificações do pipeline principal (`test_core.py`).
- `config.py` e `assets/` — configuração da aplicação e estilos.
- `sample_data/` (amostra `demo_health.csv`) e `outputs/` (planilhas e previews de demonstração).

## Como rodar e testar
```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```
Abra `http://localhost:8501` e envie um CSV ou Excel; use `sample_data/demo_health.csv` para um teste rápido. Os testes do pipeline ficam em `tests/`.

## Cuidados
- Cálculos determinísticos e auditáveis; os insights são baseados em regras, não em conclusões opacas geradas.
- A limpeza nunca modifica o arquivo enviado; o resultado é exportado à parte.
- Interface bilíngue (textos em `utils/translations.py`).
- Licença ainda não definida no README — definir antes de publicar.
- Logs de execução em `streamlit.log` e `streamlit-error.log`.

## Fluxo Git
Nunca commitar na branch principal: branch nova, `pre-commit` sem `--no-verify`, pull request. O merge é feito pelo dono do repositório.

## Skills relevantes
Ligados em `.claude/skills` e `.agents/skills` (origem: `~/projects/_skills`).
- `new-project`
- `code-review-and-quality`
- `modern-python`
- `python-testing-patterns`
- `developing-with-streamlit`
- `pandas-pro`
- `frontend-design`
