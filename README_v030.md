# Eixão do Lazer Analytics — atualização 0.3.0

Complemento ao README.md da versão 0.2.0. Preserva scripts de ingestão e HiveQL. A infraestrutura e seis consultas foram executadas no computador do estudante em 07/12/2026, com lote sintético demo01 (300 registros), conforme evidências do usuário. Coleta Bluesky: HTTP 403; não houve coleta real confirmada. O Instagram é extensão futura condicionada à autorização e aos dados disponíveis.

## Exportação Gold e dashboard

Na raiz do projeto pelo Ubuntu WSL, com o log já gerado e os JSON de qualidade/manifesto nos caminhos originais:

```bash
source "$HOME/eixao-runtime/ambiente.sh"
cd "$EIXAO_PROJECT"
python3 -m unittest discover -s tests -v
python3 -m scripts.exportar_gold --log local/evidencias/02_consultas_20261207_141742.log
```

Exporta seis CSV e indicadores.json em `local/gold/sintetico/demo01`. Não recalcula consultas; usa as tabelas do log Beeline em formato table, confere banco, versão, marcadores Q01–Q06, contagens e consistência entre agregados. O log deve ser o original do lote; os hashes identificam as fontes mas não comprovam por si sós a correspondência criptográfica entre log e dados HDFS. Não sobrescreve saída. Se necessário reexportar, use `--saida` com outro caminho para auditoria; o dashboard usa o caminho padrão.

```bash
sudo apt install -y python3-venv
python3 -m venv "$HOME/eixao-runtime/dashboard-venv"
"$HOME/eixao-runtime/dashboard-venv/bin/python" -m pip install -r requirements-dashboard.txt
"$HOME/eixao-runtime/dashboard-venv/bin/python" -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

Abra http://localhost:8501 no navegador Windows. Mantenha o terminal aberto. Para parar o dashboard: Ctrl+C. O dashboard não consulta Hive em tempo real; lê os resultados persistidos da execução. Dependências de dashboard devem ser instaladas e validadas no ambiente alvo; após a validação registre versões com `python -m pip freeze` usando o Python do ambiente virtual. Não versione dados ou logs.

## Reprodução das consultas (somente com infraestrutura já configurada)

```bash
source "$HOME/eixao-runtime/ambiente.sh"
cd "$EIXAO_PROJECT"
jps
hdfs dfsadmin -safemode get
ss -ltn | grep ':10000'
mkdir -p local/evidencias
( set -o pipefail; beeline -u 'jdbc:hive2://127.0.0.1:10000/default' -n "$(whoami)" -p local --force=false --outputformat=table --hivevar db=eixao_sintetico_demo01 -f hive/02_consultas.sql 2>&1 | tee "local/evidencias/02_consultas_$(date +%Y%m%d_%H%M%S).log" )
```

Use o novo nome no exportador. Não publique logs ou os arquivos Gold. O valor `local` não é uma credencial real; configuração HiveServer2 NONE e loopback para demonstração local apenas.

## Ambiente implantado

Windows 11 Pro / Ubuntu 24.04.3 WSL2 / Python 3.12.3 / OpenJDK 8 / Hadoop 3.3.6 / Hive 4.0.1. NameNode e DataNode em processos separados, replicação 1, sem HA; fs.defaultFS=hdfs://localhost:9000. HiveServer2 127.0.0.1:10000, Derby incorporado com esquema 4.0.0, engine mr, mapreduce.framework.name=local. Diretórios em `$HOME/eixao-runtime`. A configuração inicial de heap 256 MiB provocou OutOfMemoryError; correção validada com 2048 MiB. Em uma sessão nova, carregue ambiente.sh. Se serviços já estiverem ativos, não inicie novamente. Se estiverem parados, inicie NameNode e DataNode com `hdfs --daemon start namenode` e `hdfs --daemon start datanode`; confira `jps` e safe mode OFF; em seguida execute a partir de `$HOME/eixao-runtime` (somente se não houver HiveServer2 ativo):

```bash
nohup env HADOOP_HEAPSIZE=2048 HADOOP_HEAPSIZE_MAX=2048 hiveserver2 > "$HOME/eixao-runtime/logs/hiveserver2_$(date +%Y%m%d_%H%M%S).log" 2>&1 < /dev/null &
```

Verifique `jps`, `jcmd PID VM.flags` e a porta 10000. Não formate o NameNode nem reinicialize o esquema existente. Para instalação do zero: consulte documentação oficial das versões Apache; a configuração de instalação já utilizada será documentada separadamente. Não exponha serviços à rede externa.

## Limitações

Dados sintéticos sem calibração empírica; não inferir demanda, presença ou comportamento real. Q01/Q06 são categorias sobrepostas; Q03 vocabulário controlado; Q04 cobertura lexical; Q05 menções, não vendas; Q06 exclui nulos. Gold fica no filesystem local (Bronze e Silver no HDFS). Não há integração Instagram implementada. O exportador atual exige demo01; uma futura fonte real requer validação de procedência, adaptação, lote e banco separados, revisão do exportador e rotulagem do dashboard.
