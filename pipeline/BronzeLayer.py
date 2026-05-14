import pandas as pd
from datetime import datetime
from pathlib import Path

class BronzeLayer:

    def executar(self):
        BASE_DIR = Path(__file__).parent
        print("Lendo arquivo .xlsx...")
        arquivo_excel   = BASE_DIR / '../dataset/base_vendas_comissao.xlsx'
        arquivo_parquet = BASE_DIR / '../parquet/vendas_comissao.parquet'

        print("Criando a pasta parquet...")
        arquivo_parquet.parent.mkdir(parents=True, exist_ok=True)

        df_vendas_comissao_bruto = pd.read_excel(arquivo_excel, engine='calamine')
        df_vendas_comissao_bruto['data_carga'] = datetime.now()
        df_vendas_comissao_bruto['data_atualizacao'] = datetime.now()

        print("Salvando o arquivo parquet...")
        df_vendas_comissao_bruto.to_parquet(arquivo_parquet)