# Eixão do Lazer Analytics — interface v0.4.0

Atualização visual incremental para a base v0.3.0. Mantém o pipeline, HiveQL, exportador Gold e resultados existentes. Não altera a tag acadêmica v0.3.0. Nenhum dataset, log, credencial ou resultado agregado está incluído neste pacote.

## Conteúdo
- `app.py`: painel com cabeçalho ilustrado, indicadores coloridos, navegação lateral, visão geral em grade, gráficos interativos e páginas detalhadas.
- `assets/`: recortes do cabeçalho e decoração lateral da referência aprovada, sem gráficos ou indicadores, e CSS.
- `.streamlit/config.toml`: tema claro azul e branco.
- `scripts/dashboard_model.py`: leitura e preparação dos agregados existentes.
- `tests/test_dashboard_model.py`: cinco testes adicionais.

## Instalação no Ubuntu WSL

Pare o Streamlit anterior com Ctrl+C no terminal em que está rodando. Salve o ZIP na pasta Downloads do Windows. Use o diretório de trabalho original, onde existe `local/gold/sintetico/demo01/indicadores.json`, e não a cópia destinada ao GitHub. Não é necessário iniciar Hadoop/Hive para visualizar o Gold persistido.

```bash
source "$HOME/eixao-runtime/ambiente.sh"
cd "$EIXAO_PROJECT"
ZIP=/mnt/c/Users/leona/Downloads/eixao-atualizacao-visual-v0.4.0.zip
(
  set -e
  test -f app.py
  test -f local/gold/sintetico/demo01/indicadores.json
  test -f "$ZIP"
  TMP=$(mktemp -d)
  unzip -q "$ZIP" -d "$TMP"
  BACKUP="$HOME/eixao-backup-ui-$(date +%Y%m%d-%H%M%S)"
  mkdir "$BACKUP"
  for f in app.py assets/cabecalho.webp assets/lateral.webp assets/dashboard.css .streamlit/config.toml scripts/dashboard_model.py tests/test_dashboard_model.py README_v040.md; do
    if [ -e "$f" ]; then cp --parents -a "$f" "$BACKUP/"; fi
  done
  mkdir -p assets .streamlit scripts tests
  cp "$TMP/app.py" "$TMP/README_v040.md" .
  cp "$TMP/assets/"* assets/
  cp "$TMP/.streamlit/config.toml" .streamlit/
  cp "$TMP/scripts/dashboard_model.py" scripts/
  cp "$TMP/tests/test_dashboard_model.py" tests/
  printf 'Atualização copiada. Backup: %s\n' "$BACKUP"
)
```

Valide e execute usando o ambiente virtual existente:

```bash
"$HOME/eixao-runtime/dashboard-venv/bin/python" -m unittest discover -s tests -v
"$HOME/eixao-runtime/dashboard-venv/bin/python" -m streamlit run app.py \
  --server.address 127.0.0.1 --server.port 8501 \
  --server.headless true --browser.gatherUsageStats false
```

Abra http://localhost:8501. Confira os KPIs, navegação e granularidade diária/mensal. O painel preserva o caminho Gold original. As versões de dependências do ambiente já instalado não precisam ser alteradas; a implementação usa Streamlit e pandas, sem biblioteca nova declarada.

## Validação e limitações

Os 20 testes unitários passaram em uma cópia da base v0.3.0 neste ambiente de desenvolvimento. A leitura dos agregados foi verificada por reexportação temporária do log original com o manifesto e a qualidade fornecidos, sem reexecutar Hive: 300 publicações sintéticas, 89 menções, seis consultas, 12 trabalhos concluídos no log, 100% de aceitação. A navegação Python foi exercitada com uma interface simulada; não substitui um teste visual no Streamlit. O pacote não inclui resultados dessa reexportação. O Streamlit não estava instalado no ambiente de criação e a instalação não foi possível; renderização e interação no navegador precisam ser conferidas no WSL. CSS usa seletores internos do Streamlit e pode exigir ajustes se a versão mudar.

A Q04 usa as três classes lexicais de origem (não uma taxa inventada de termos cobertos). Q06 usa médias originais, não as cifras ilustrativas do mockup. A tabela mostra agregados por data, não registros individuais. A navegação lateral substitui as abas duplicadas do desenho de referência. O aviso de dados sintéticos permanece visível. Não houve implementação da API do Instagram.

## Versionamento

Apenas depois da validação visual, copie os oito arquivos listados para a pasta isolada de publicação, revise `git status`, adicione explicitamente os arquivos e crie um novo commit/tag v0.4.0. Não mova nem substitua a tag acadêmica v0.3.0. Não publique `local/`, dados ou logs. Esta atualização não modifica a versão HTML portátil que foi enviada à empresa.
