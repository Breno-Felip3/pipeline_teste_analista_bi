# Pipeline ETL — Nexora Digital

Pipeline ETL completo com arquitetura Medallion para análise de vendas e comissões da Nexora Digital,
desenvolvido como teste técnico para a vaga de Analista de BI I.

## Estrutura do repositório

```
pipeline_teste_analista_bi/
├── .env                                        # Credenciais (MySQL)
├── dataset/
│   └── base_vendas_comissao.xlsx               # Base original
├── parquet/
│   └── vendas_comissao.parquet                 # Camada Bronze/Silver
├── pipeline/
│   ├── main.py                                 # Orquestrador do pipeline
│   ├── BronzeLayer.py                          # Camada Bronze
│   ├── SilverLayer.py                          # Camada Silver
│   └── GoldLayer.py                            # Camada Gold
├── docs/
│   └── respostas_analiticas.md                 # Respostas às perguntas analíticas
├── power_bi/
│   └── Graficos teste analista de Bi.pbix      # Dashboard Power BI
└── README.md
```

---

## Arquitetura Medallion

A arquitetura Medallion organiza os dados em três camadas para melhorar qualidade, rastreabilidade e performance.

### Bronze Layer
Camada responsável pela ingestão dos dados brutos.

- Dados originais sem qualquer tratamento
- Importação do arquivo Excel com pandas
- Adição das colunas de auditoria data_carga e data_atualizacao
- Persistência em Parquet para eficiência de leitura nas camadas subsequentes

### Silver Layer
Camada de transformação e limpeza dos dados.

- Conversão de tipos (period para string YYYY-MM, colunas numéricas para Int64 nullable)
- Padronização e remoção de espaços em colunas categóricas
- Validação da granularidade da fato: 1 linha por user_id + period

### Gold Layer
Camada analítica pronta para consumo no Power BI.

Modelagem em Star Schema com 13 tabelas carregadas no MySQL:

#### Dimensões (9)

| Tabela | Descrição |
|---|---|
| dim_tempo | Calendário com ano, mês, trimestre e semestre |
| dim_cliente | Clientes com SCD Tipo 2 (flag_ativo, vigência) |
| dim_country | Países |
| dim_cluster | Clusters de clientes |
| dim_origin | Canais de origem |
| dim_office | Escritórios (Brasil, Europa, América do Sul, México, América do Norte) |
| dim_segmento | Segmentos de comissão |
| dim_analista_cs | Analistas de Customer Success |
| dim_analista_nb | Analistas de New Business |

#### Tabelas Ponte (3)

| Tabela | Relacionamento |
|---|---|
| ponte_cliente_cs | M:M entre dim_cliente e dim_analista_cs |
| ponte_cliente_nb | M:M entre dim_cliente e dim_analista_nb |
| ponte_segmento_office | M:M entre dim_segmento e dim_office |

#### Fato (1)

| Tabela | Métricas | Chaves |
|---|---|---|
| fato_vendas | period_comission_brl | sk_tempo, sk_cliente, sk_segmento |

---

## SCD Tipo 2 — dim_cliente

A dimensão de clientes implementa Slowly Changing Dimension Tipo 2:

| Coluna | Descrição |
|---|---|
| data_inicio_vigencia | Primeiro período da base (2017-01) |
| data_fim_vigencia | Último período da base (2018-12) se churned, null se ativo |
| flag_ativo | 1 = ativo, 0 = churned |

---

## Como executar

1. Clone o repositório
2. Crie o arquivo .env na raiz com as variáveis:
    USER_DB=seu_usuario
    PASSWORD_DB=sua_senha
    HOST_DB=host
    NAME_DB=nome_do_banco

3. Crie e ative o ambiente virtual:
bash
# Criar
python -m venv nome_do_ambiente

# Ativar — Windows
(Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned)
.\nome_do_ambiente\Scripts\Activate.ps1

# Ativar — Linux/Mac
source nome_do_ambiente/bin/activate

4. Instale as dependências:
pip install pandas python-calamine pyarrow pandasql numpy sqlalchemy pymysql python-dotenv

5. Execute o pipeline:
bash
python pipeline/main.py

> ! Sempre ative o ambiente virtual antes de executar o pipeline.! <

---

## Bibliotecas utilizadas

| Biblioteca | Uso |
|---|---|
| pandas | Manipulação e transformação dos dados |
| python-calamine | Leitura rápida de arquivos .xlsx (substitui openpyxl na leitura)
| pyarrow | Leitura e escrita de arquivos Parquet |
| pandasql | Consultas SQL sobre DataFrames |
| numpy | Operações vetorizadas (ex: np.where no SCD2) |
| sqlalchemy | Conexão e carga no MySQL |
| pymysql | Driver MySQL para o SQLAlchemy |
| python-dotenv | Gerenciamento de variáveis de ambiente |