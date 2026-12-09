# Demonstração pública — Eixão do Lazer Analytics v0.4.5

Interface v0.4.5, pipeline v0.3.0. O aplicativo usa o Gold local quando presente e, em um clone sem Gold local, usa `demo_publica/indicadores.json`. Este arquivo contém exclusivamente os resultados agregados Q01–Q06 do lote sintético demo01, reexportados do log Beeline da execução de 07/12/2026. O campo `exported_at` registra a reexportação, não uma nova execução Hive. Não são distribuídos registros individuais, datasets Bronze/Silver, credenciais ou logs. Os resultados não representam demanda real.

## Streamlit Community Cloud

- Repositório: `leoosalles/eixao-lazer-analytics`
- Branch: `main`
- Main file path: `app.py`
- Python: 3.12
- Dependências: `requirements.txt` (versões observadas no ambiente local)
- Secrets: nenhum

A aplicação pública não executa Hadoop/Hive ou coleta dados. Acesse `https://share.streamlit.io/` para fazer o deploy e escolha o subdomínio, sujeito à disponibilidade. Teste o acesso anônimo antes de divulgar.

## Execução local da demonstração

Em um clone sem a pasta `local/`, instale `requirements.txt` em um ambiente virtual e execute `python -m streamlit run app.py`. Para reprodução do pipeline, leia `README_v030.md`. A identidade visual está documentada em `README_v045.md`.
