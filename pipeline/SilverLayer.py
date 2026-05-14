import pandas as pd
from pandasql import sqldf
from pathlib import Path

class SilverLayer:

    def executar(self):
        BASE_DIR = Path(__file__).parent
        arquivo_parquet = BASE_DIR / '../parquet/vendas_comissao.parquet'
        print("Lendo o arquivo parqut...")
        df_vendas_silver = pd.read_parquet(arquivo_parquet)

        #Tipagem
        print("Padronizando e garantindo os tipos de dados no DataFrame...")
        df_vendas_silver['period'] = pd.to_datetime(df_vendas_silver['period']).dt.strftime('%Y-%m')

        #Padronização da colunas
        colunas_int = [
            'churn', 
            'consulting', 
            'new_business'
        ]
        df_vendas_silver[colunas_int] = df_vendas_silver[colunas_int].astype('Int64')

        colunas_texto = [
            'type_of_user',
            'country',
            'cluster',
            'office',
            'origin',
            'segment_comission'
        ]
        df_vendas_silver[colunas_texto] = df_vendas_silver[colunas_texto].apply(lambda col: col.str.strip().str.lower())

        #Tratamento de nulos
        print("tratando nulos...")
        df_vendas_silver['origin'] = df_vendas_silver['origin'].replace({'undef': None})
        df_vendas_silver['segment_comission'] = df_vendas_silver['segment_comission'].replace({'undefined': None})

        #Granularidade da fato
        print("Verificando a granularidade...")
        duplicados = sqldf("SELECT user_id, period, COUNT(*) as cnt FROM df_vendas_silver GROUP BY user_id, period HAVING cnt > 1")
        print(duplicados)
        
        print("Salvando o arquivo parquet...")
        df_vendas_silver.to_parquet(arquivo_parquet)