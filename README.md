# Eixão do Lazer Analytics

![Eixão do Lazer Analytics](assets/cabecalho.webp)

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Hadoop](https://img.shields.io/badge/Apache-Hadoop-FFCC00)
![Hive](https://img.shields.io/badge/Apache_Hive-4.0.1-FDEE21)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white)
![Version](https://img.shields.io/badge/Version-v0.4.5-0866B5)
![Tests](https://img.shields.io/badge/Tests-27%2F27-success)
![License](https://img.shields.io/badge/License-MIT-blue)

[![Acessar dashboard](https://img.shields.io/badge/ACESSAR-DASHBOARD-0866B5?style=for-the-badge&logo=streamlit&logoColor=white)](https://eixao-lazer-analytics.streamlit.app)

**Dashboard público:**
https://eixao-lazer-analytics.streamlit.app

## Sobre o projeto

Projeto desenvolvido na disciplina Projeto Integrador V-B
do curso de Big Data e Inteligência Artificial da PUC Goiás.

A solução aplica Engenharia de Dados à análise temática
de mídias sociais relacionadas ao Eixão do Lazer,
em Brasília, visando subsidiar o planejamento empresarial.

A implementação foi validada com dados sintéticos,
utilizando Python, Apache Hadoop/HDFS, Apache Hive,
MapReduce e Streamlit.

## Arquitetura

```mermaid
flowchart LR
    A[Fontes de dados] --> B[Ingestão Python]
    B --> C[Bronze HDFS]
    C --> D[Tratamento e validação]
    D --> E[Silver HDFS]
    E --> F[Apache Hive / HiveQL]
    F --> G[MapReduce]
    G --> H[Gold: agregados]
    H --> I[Dashboard Streamlit]
    I --> J[Streamlit Community Cloud]
```

O processamento Hadoop/Hive é executado localmente.
A aplicação pública consome os resultados agregados
persistidos, sem executar consultas Hive em tempo real.

## Tecnologias

| Tecnologia | Aplicação |
|---|---|
| Python | Ingestão, tratamento e automação |
| Apache Hadoop / HDFS | Armazenamento |
| Apache Hive 4.0.1 | Processamento analítico |
| HiveQL | Consultas e agregações |
| MapReduce | Execução de trabalhos analíticos |
| Pandas | Organização dos resultados |
| Streamlit | Interface analítica |
| Git e GitHub | Controle de versão |
| Streamlit Community Cloud | Hospedagem pública |

## Indicadores e análises

| Consulta | Finalidade |
|---|---|
| Q01 | Distribuição temática |
| Q02 | Evolução temporal das publicações |
| Q03 | Hashtags do vocabulário controlado |
| Q04 | Cobertura lexical |
| Q05 | Evolução temporal de vestuário e acessórios |
| Q06 | Curtidas médias por categoria |

## Validação técnica

| Indicador | Resultado |
|---|---:|
| Publicações sintéticas processadas | 300 |
| Registros aceitos | 300 |
| Registros rejeitados | 0 |
| Aceitação na ingestão | 100% |
| Consultas HiveQL executadas | 6 |
| Trabalhos MapReduce registrados | 12 |
| Testes automatizados aprovados | 27/27 |

Os testes automatizados foram novamente executados
com sucesso em 9 de dezembro de 2026, no Ubuntu/WSL2.

## Estrutura do repositório

```text
.
├── assets/
├── demo_publica/
├── hive/
├── scripts/
├── tests/
├── .streamlit/
├── app.py
├── requirements.txt
├── requirements-lock.txt
└── README.md
```

## Executar o dashboard

Requisitos: Python 3.12 e Git.

```bash
git clone https://github.com/leoosalles/eixao-lazer-analytics.git
cd eixao-lazer-analytics

python3 -m venv .venv
source .venv/bin/activate

python -m pip install -r requirements.txt

python -m unittest discover -s tests -v

python -m streamlit run app.py
```

Acesse http://localhost:8501.

O modo demonstrativo utiliza agregados sintéticos
disponíveis em `demo_publica/indicadores.json`
e não exige um ambiente Hadoop ativo.

Para reproduzir o pipeline completo, consulte
a documentação técnica da versão v0.3.0.

## Transparência metodológica

Os dados utilizados na demonstração são sintéticos
e não possuem calibração empírica.

Os resultados não representam frequentadores,
vendas, demanda real de mercado ou atividade
efetivamente observada no Eixão do Lazer.

A integração com fontes reais, inclusive Instagram,
depende de acesso autorizado e validação metodológica.

O repositório público disponibiliza código-fonte,
documentação e agregados sintéticos demonstrativos,
sem os datasets de entrada ou logs de execução.

A identidade visual é própria do projeto acadêmico,
inspirada na paisagem de Brasília, sem representar
vínculo institucional ou endosso do GDF.

## Documentação

- [Pipeline de dados](README_v030.md)
- [Identidade visual inicial](README_v040.md)
- [Interface atual](README_v045.md)
- [Implantação na nuvem](README_DEPLOY.md)

## Histórico de versões

| Versão | Descrição |
|---|---|
| [v0.3.0](../../tree/v0.3.0) | Versão acadêmica |
| [v0.4.0](../../tree/v0.4.0) | Nova identidade visual |
| [v0.4.5](../../tree/v0.4.5) | Interface refinada e demonstração pública |

## Autor

Leonardo Salles de Oliveira

Projeto Integrador V-B — PUC Goiás.

## Licença

Distribuído sob a [licença MIT](LICENSE).
