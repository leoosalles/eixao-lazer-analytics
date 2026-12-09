# Eixão do Lazer Analytics — v0.4.5

Projeto Integrador V-B — PUC Goiás.

Pipeline de Engenharia de Dados com Python,
Apache Hadoop/HDFS, HiveQL e Streamlit.

## Versão atual

- Interface visual v0.4.5.
- Pipeline de dados v0.3.0.
- 300 publicações sintéticas processadas.
- Seis consultas analíticas HiveQL.
- 27 testes automatizados.
- Suporte à demonstração pública na nuvem.

Os resultados são exclusivamente demonstrativos
e não representam demanda real de mercado.

## Documentação

- [Identidade visual](README_v045.md)
- [Implantação na nuvem](README_DEPLOY.md)
- [Pipeline de dados](README_v030.md)

---

## Histórico de desenvolvimento

# Eixão do Lazer Analytics — v0.4.0

![Eixão do Lazer Analytics](assets/cabecalho.webp)

Projeto Integrador V-B — PUC Goiás.

Pipeline de Engenharia de Dados para análise temática
de mídias sociais relacionadas ao Eixão do Lazer,
utilizando Python, Apache Hadoop/HDFS, Apache Hive,
HiveQL e Streamlit.

## Versão atual — v0.4.0

- Nova identidade visual inspirada em Brasília.
- Logomarca com ipês, aves do Cerrado e bicicletas.
- Dashboard com navegação lateral.
- Indicadores organizados em cartões.
- Gráficos analíticos interativos.
- Preservação da arquitetura e dos resultados do Hive.
- Controle de qualidade e rastreabilidade.

## Documentação

- [Versão 0.4.0](README_v040.md)
- [Versão 0.3.0](README_v030.md)

## Transparência metodológica

A solução foi executada com 300 registros sintéticos
e seis consultas HiveQL.

Os resultados demonstram a funcionalidade técnica
do pipeline, mas não representam demanda real
de mercado ou comportamento observado.

A integração com dados reais de mídias sociais
constitui uma possibilidade de evolução do projeto.

---

## Histórico de desenvolvimento

O conteúdo a seguir documenta as versões anteriores.

# Eixão do Lazer Analytics — v0.3.0

Projeto Integrador V-B — PUC Goiás.

## Versão atual

Consulte primeiro o [README da versão 0.3.0](README_v030.md).

A solução foi executada em ambiente Hadoop/HDFS,
Apache Hive e Streamlit, utilizando 300 registros sintéticos.

Foram executadas seis consultas HiveQL e aprovados
15 testes automatizados.

A coleta de dados reais permanece pendente.
Os resultados não representam demanda real de mercado.

As dependências instaladas no ambiente validado estão
registradas em `requirements-lock.txt`.

O conteúdo abaixo preserva o histórico de desenvolvimento
das versões anteriores.

---

# Eixão do Lazer Analytics — etapa inicial

Projeto Integrador V-B — PUC Goiás. Este pacote inicial contém somente a sondagem temática, não a solução extensionista final. Python 3.9+; biblioteca padrão. Nenhuma credencial necessária para tentar o endpoint público.

Na raiz do projeto, execute `python -m unittest discover -s tests -v` e `python scripts/diagnostico_cobertura.py --dias 90 --paginas 1 --limite 50` (Windows: substitua `python` por `py -3` se necessário; Linux/macOS: `python3`).

O relatório agregado em `local/diagnostico/` registra falhas separadamente de buscas vazias. Não salva posts, URLs, URIs, DIDs, nomes ou credenciais. As classes são candidatas lexicais e precisam de avaliação humana de precisão. A soma por consulta não é o total único: use o consolidado deduplicado. Não extrapole a amostra para toda a rede ou frequentadores do Eixão. Se houver HTTP 401/403/429, interrompa e relate, sem contornar a restrição. Não confunda esta sondagem com coleta final ou execução HiveQL.

Referências de estudo (nenhum código copiado): https://github.com/thallesbruno/bluesky-analytics ; https://github.com/thallesbruno/bluesky-trends ; https://docs.bsky.app/ ; https://bsky.network/docs/jetstream/ .

Arquitetura a confirmar após diagnóstico: Python, HDFS, HiveServer2/Beeline, exportação de agregados e Streamlit. Infraestrutura e esquema definitivo ainda não definidos.

## Atualização 0.2.0 — gerador, ingestão e HiveQL

A versão 0.1.0 (sondagem e testes) foi preservada. Execute na raiz do projeto com Python 3.9+; não há dependências Python externas nesta etapa. Não execute comandos de instalação até confirmar o ambiente.

```sh
python -m unittest discover -s tests -v
python scripts/diagnostico_cobertura.py --dias 90 --paginas 1 --limite 50
python -m scripts.gerar_sinteticos --n 300 --seed 42 --inicio 2026-09-01 --fim 2026-11-30 --lote demo01
python -m scripts.ingestao --origem sintetico --arquivo local/sintetico/demo01/posts.jsonl --inicio 2026-09-01 --fim 2026-11-30 --lote demo01 --procedencia gerador-0.2.0
python -m scripts.ingestao --origem sintetico --arquivo local/sintetico/demo01/fixtures.jsonl --inicio 2026-09-01 --fim 2026-11-30 --lote teste01 --procedencia fixtures
```

Os dados válidos são determinísticos para mesma semente, intervalo e quantidade na mesma versão Python; a data real de geração fica no manifesto e varia. Casos de teste ficam em arquivo/lote distinto. O lote válido deve ter 300 aceitos, zero rejeitados; o lote de testes 10 entradas, 2 aceitas e 8 rejeitadas. Não use teste01 no dashboard. Os números são propriedades do gerador, não observações de mercado.

### Contrato de entrada
JSONL (um objeto por linha) ou CSV UTF-8 com cabeçalho: `post_id,created_at,platform,text,hashtags,lang,likes,comments,shares,origin,source`. Em JSONL hashtags é lista de strings; em CSV use lista separada por vírgula entre aspas. Métricas nulas são `null` ou campo vazio no CSV. Datas ISO 8601 com fuso. `origin`: sintetico, real_api, real_publico, real_organizacao. `platform` e `source`: identificadores técnicos sem espaços, ex. `instagram`, `export_autorizado`. Identificador de autor não é necessário e é descartado. `--procedencia` identifica licença/autorização ou referência da fonte sem dados pessoais. Não converta bases de granularidade distinta para publicações artificiais. Para bases públicas ou organização é necessário mapear o esquema real para o contrato antes de importar; o CLI não adivinha colunas.

Para Bluesky existe adaptador integrado ao método de pesquisa da v0.1.0; somente após sondagem bem-sucedida e avaliação dos termos. Defina `PSEUDONYM_KEY` no ambiente local, segredo estável de pelo menos 32 caracteres, nunca no Git. Exemplo Bash: `export PSEUDONYM_KEY=$(python -c 'import secrets; print(secrets.token_hex(32))')` (gere uma vez e armazene com segurança para reprocessamentos). No PowerShell: `$env:PSEUDONYM_KEY = python -c "import secrets; print(secrets.token_hex(32))"`.

```sh
python -m scripts.ingestao --origem real_api --bluesky --inicio 2026-09-01 --fim 2026-11-30 --lote bsky01 --procedencia bluesky-searchPosts
```

Falhas HTTP interrompem o lote e retornam código 2 quando parcial ou vazio; examine `qualidade.json`. Não interprete falha como zero publicações. A deduplicação opera por plataforma e ID dentro de cada lote, não entre lotes. Cada lote é isolado e não pode ser sobrescrito. Bronze real é projeção minimizada, sem texto original, URI, autor ou hashtags não controladas: não permite reclassificar texto sem recuperar novamente a fonte; dados sintéticos mantêm entrada de demonstração na Bronze. Silver é TSV sem cabeçalho, com nulos `\N`, sem texto livre. As categorias lexicais não são prova de localização física ou intenção. Somente tags de vocabulário controlado são persistidas. A coleta não implementa sincronização de exclusões/edições, portanto não é um serviço contínuo. Não publique `local/` nem datasets.

### HDFS/Hive (condicional: não validado em integração)
Após confirmar HDFS, cliente configurado e permissões do usuário Hive sobre a Silver, no Bash da raiz:

```sh
bash scripts/carregar_hdfs.sh sintetico demo01
```

O script verifica `fs.defaultFS` com esquema hdfs://, não sobrescreve lotes e restringe permissões. Se falhar após criar o diretório, não apague volumes: diagnostique e escolha outro lote. Acesso ao Hive depende da identidade efetiva do serviço. Não amplie acesso à Bronze. O comando abaixo é um exemplo para HiveServer2 em localhost e HDFS `hdfs://localhost:9000` (substitua pelos endereços efetivamente confirmados):

```sh
beeline -u 'jdbc:hive2://localhost:10000/default' --hivevar db=eixao_sintetico_demo01 --hivevar silver_path=hdfs://localhost:9000/eixao/sintetico/demo01/silver -f hive/01_tabela.sql
beeline -u 'jdbc:hive2://localhost:10000/default' --hivevar db=eixao_sintetico_demo01 -f hive/02_consultas.sql
```

Use nome de banco novo por lote. Nunca reutilize o mesmo banco com outra origem. Confira LOCATION, contagem e tipos. Q01–Q06 são consultas candidatas; não executadas no Hive nesta versão. Dashboard e exportação Gold ainda pendentes. A documentação de referência é Apache Hadoop, Apache Hive e os repositórios docentes bluesky-analytics e bluesky-trends (conceitos, sem cópia de código).
