import pandas as pd
from datetime import datetime
from sqlalchemy import create_engine
from dotenv import load_dotenv
from pathlib import Path
import numpy as np
import os
load_dotenv()

class GoldLayer:

    def executar(self):
        print("Lendo arquivo parquet Silver...")
        BASE_DIR = Path(__file__).parent
        arquivo_parquet = BASE_DIR / '../parquet/vendas_comissao.parquet'
        df_vendas_silver = pd.read_parquet(arquivo_parquet)

        # dim_tempo 
        print("Criando dim_tempo...")
        periodos = sorted(df_vendas_silver['period'].unique())
        dim_tempo = pd.DataFrame({'period': periodos})
        _dt = pd.to_datetime(dim_tempo['period'], format='%Y-%m')
        dim_tempo['ano']            = _dt.dt.year
        dim_tempo['mes']            = _dt.dt.month
        dim_tempo['nome_mes']       = _dt.dt.strftime('%B')
        dim_tempo['trimestre']      = _dt.dt.quarter
        dim_tempo['semestre']       = dim_tempo['mes'].apply(lambda m: 1 if m <= 6 else 2)
        dim_tempo['data_carga']     = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        dim_tempo['data_atualizacao'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        dim_tempo.insert(0, 'sk_tempo', range(1, len(dim_tempo) + 1)) 
        dim_tempo['sk_tempo'] = dim_tempo['sk_tempo'].astype('Int64')

        # dim_country
        print("Criando dim country...")
        dim_country = (
            df_vendas_silver[['country']]
            .drop_duplicates()
            .dropna()
            .sort_values('country')
            .reset_index(drop=True)
        )
        dim_country.insert(0, 'sk_country', range(1, len(dim_country) + 1))
        dim_country['sk_country'] = dim_country['sk_country'].astype('Int64')
        dim_country['data_carga']       = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        dim_country['data_atualizacao'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # dim_cluster
        print("Criando dim cluster...")
        dim_cluster = (
            df_vendas_silver[['cluster']]
            .drop_duplicates()
            .dropna()
            .sort_values('cluster')
            .reset_index(drop=True)
        )
        dim_cluster.insert(0, 'sk_cluster', range(1, len(dim_cluster) + 1))
        dim_cluster['sk_cluster'] = dim_cluster['sk_cluster'].astype('Int64')
        dim_cluster['data_carga']       = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        dim_cluster['data_atualizacao'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # dim_origin 
        print("Criando dim origin...")
        dim_origin = (
            df_vendas_silver[['origin']]
            .drop_duplicates()
            .dropna()
            .sort_values('origin')
            .reset_index(drop=True)
        )
        dim_origin.insert(0, 'sk_origin', range(1, len(dim_origin) + 1))
        dim_origin['sk_origin'] = dim_origin['sk_origin'].astype('Int64')
        dim_origin['data_carga']       = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        dim_origin['data_atualizacao'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # dim_cliente
        print("Criando dim cliente...")
        dim_cliente = (
            df_vendas_silver[['user_id','type_of_user','country','cluster',
                            'origin','churn','first_date_comission']]
                .drop_duplicates(subset=['user_id'])
                .sort_values(by='user_id')
                .reset_index(drop=True)
        )

        # Traz os SKs e remover as colunas textuais
        dim_cliente = dim_cliente.merge(dim_country[['sk_country','country']], on='country', how='left')
        dim_cliente = dim_cliente.merge(dim_cluster[['sk_cluster','cluster']], on='cluster', how='left')
        dim_cliente = dim_cliente.merge(dim_origin[['sk_origin','origin']],   on='origin',  how='left')
        colunas_fk = ['sk_country', 'sk_cluster', 'sk_origin']
        dim_cliente[colunas_fk] = dim_cliente[colunas_fk].astype('Int64')
        dim_cliente = dim_cliente.drop(columns=['country', 'cluster', 'origin'])
        dim_cliente.insert(0, 'sk_cliente', range(1, len(dim_cliente) + 1))
        dim_cliente['sk_cliente'] = dim_cliente['sk_cliente'].astype('Int64')

        # SCD Tipo 2
        print("Implementando SCD Tipo 2 no Cliente...")
        dim_cliente['data_inicio_vigencia'] = df_vendas_silver['period'].min()

        dim_cliente['data_fim_vigencia'] = np.where(
            dim_cliente['churn'].notna(),
            df_vendas_silver['period'].max(),
            None
        )

        dim_cliente['flag_ativo']         = np.where(dim_cliente['churn'].notna(), 0, 1)
        dim_cliente['data_carga']         = datetime.now().strftime('%Y-%m-%d %H:%M:%S')  
        dim_cliente['data_atualizacao']   = datetime.now().strftime('%Y-%m-%d %H:%M:%S') 

        # dim_analista_cs
        print("Criando dim analista_cs...")
        analista_cs_ids = sorted(
            df_vendas_silver[df_vendas_silver['consulting'].notna()]['consulting'].unique(),
            key=lambda x: int(x)
        )
        dim_analista_cs = pd.DataFrame({'consulting': analista_cs_ids})
        dim_analista_cs.insert(0, 'sk_analista_cs', range(1, len(dim_analista_cs) + 1))
        dim_analista_cs['sk_analista_cs'] = dim_analista_cs['sk_analista_cs'].astype('Int64')
        dim_analista_cs['equipe']         = 'CS'
        dim_analista_cs['data_carga']     = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        dim_analista_cs['data_atualizacao'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        dim_analista_cs['consulting'] = dim_analista_cs['consulting'].astype('Int64').astype(str)

        # dim_analista_nb
        print("Criando dim analista_nb...")
        analista_nb_ids = sorted(
            df_vendas_silver[df_vendas_silver['new_business'].notna()]['new_business'].unique(),
            key=lambda x: int(x)
        )
        dim_analista_nb = pd.DataFrame({'new_business': analista_nb_ids})
        dim_analista_nb.insert(0, 'sk_analista_nb', range(1, len(dim_analista_nb) + 1))
        dim_analista_nb['sk_analista_nb'] = dim_analista_nb['sk_analista_nb'].astype('Int64')
        dim_analista_nb['equipe']         = 'NB'
        dim_analista_nb['data_carga']     = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        dim_analista_nb['data_atualizacao'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        dim_analista_nb['new_business'] = dim_analista_nb['new_business'].astype('Int64').astype(str)

        # dim_office
        print("Criando dim office...")
        dim_office = (
            df_vendas_silver[['office']]
            .drop_duplicates()
            .dropna()
            .sort_values('office')
            .reset_index(drop=True)
        )
        dim_office.insert(0, 'sk_office', range(1, len(dim_office) + 1))
        dim_office['sk_office'] = dim_office['sk_office'].astype('Int64')
        dim_office['data_carga']       = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        dim_office['data_atualizacao'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # dim_segmento
        print("Criando dim segmento...")
        dim_segmento = (
            df_vendas_silver[['segment_comission']]
            .drop_duplicates()
            .dropna()
            .sort_values('segment_comission')
            .reset_index(drop=True)
        )
        dim_segmento.insert(0, 'sk_segmento', range(1, len(dim_segmento) + 1))
        dim_segmento['sk_segmento'] = dim_segmento['sk_segmento'].astype('Int64')
        dim_segmento['data_carga']       = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        dim_segmento['data_atualizacao'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # ponte_segmento_office
        print("Criando ponte segmento_office...")
        ponte_seg_office = (
            df_vendas_silver[['segment_comission', 'office']]
            .drop_duplicates()
            .dropna()
        )
        ponte_seg_office = ponte_seg_office.merge(dim_segmento[['sk_segmento', 'segment_comission']], on='segment_comission', how='left')
        ponte_seg_office = ponte_seg_office.merge(dim_office[['sk_office', 'office']], on='office', how='left')
        ponte_seg_office = ponte_seg_office[['sk_segmento', 'sk_office']].drop_duplicates().reset_index(drop=True)

        # ponte_cliente_cs
        print("Criando ponte cliente_cs...")
        ponte_cs = df_vendas_silver[df_vendas_silver['consulting'].notna()][['user_id','consulting']].copy()
        ponte_cs['consulting'] = ponte_cs['consulting'].astype('Int64').astype(str)
        ponte_cs = ponte_cs.drop_duplicates()
        ponte_cs = ponte_cs.merge(dim_cliente[['sk_cliente','user_id']], on='user_id', how='left')
        ponte_cs = ponte_cs.merge(dim_analista_cs[['sk_analista_cs','consulting']], on='consulting', how='left')
        ponte_cs = ponte_cs[['sk_cliente','sk_analista_cs']].drop_duplicates().reset_index(drop=True)

        # ponte_cliente_nb
        print("Criando ponte cliente_nb...")
        ponte_nb = df_vendas_silver[df_vendas_silver['new_business'].notna()][['user_id','new_business']].copy()
        ponte_nb['new_business'] = ponte_nb['new_business'].astype('Int64').astype(str)
        ponte_nb = ponte_nb.drop_duplicates()
        ponte_nb = ponte_nb.merge(dim_cliente[['sk_cliente','user_id']], on='user_id', how='left')
        ponte_nb = ponte_nb.merge(dim_analista_nb[['sk_analista_nb','new_business']], on='new_business', how='left')
        ponte_nb = ponte_nb[['sk_cliente','sk_analista_nb']].drop_duplicates().reset_index(drop=True)

        # fato_vendas
        print("Criando tabela fato_vendas...")
        df_fato = df_vendas_silver.copy()
        df_fato = df_fato.merge(dim_tempo[['sk_tempo','period']], on='period', how='left')
        df_fato = df_fato.merge(dim_cliente[['sk_cliente','user_id']], on='user_id', how='left')
        df_fato = df_fato.merge(dim_segmento[['sk_segmento','segment_comission']], on='segment_comission', how='left')

        fato_vendas = df_fato[['sk_tempo','sk_cliente','sk_segmento','period_comission_brl']].copy()
        fato_vendas.insert(0, 'sk_fato', range(1, len(fato_vendas) + 1))
        fato_vendas['data_carga']       = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        fato_vendas['data_atualizacao'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')


        #Carga no Mysql
        print("Realizando a carga no Mysql...")
        engine = create_engine(
            f"mysql+pymysql://{os.environ['USER_DB']}:{os.environ['PASSWORD_DB']}@{os.environ['HOST_DB']}/{os.environ['NAME_DB']}"
        )

        dim_tempo.to_sql('dim_tempo',                    engine, if_exists='replace', index=False)
        dim_country.to_sql('dim_country',                engine, if_exists='replace', index=False)
        dim_cluster.to_sql('dim_cluster',                engine, if_exists='replace', index=False)
        dim_origin.to_sql('dim_origin',                  engine, if_exists='replace', index=False)
        dim_cliente.to_sql('dim_cliente',                engine, if_exists='replace', index=False)
        dim_analista_cs.to_sql('dim_analista_cs',        engine, if_exists='replace', index=False)
        dim_analista_nb.to_sql('dim_analista_nb',        engine, if_exists='replace', index=False)
        dim_office.to_sql('dim_office',                  engine, if_exists='replace', index=False)
        dim_segmento.to_sql('dim_segmento',              engine, if_exists='replace', index=False)
        ponte_cs.to_sql('ponte_cliente_cs',              engine, if_exists='replace', index=False)
        ponte_nb.to_sql('ponte_cliente_nb',              engine, if_exists='replace', index=False)
        ponte_seg_office.to_sql('ponte_segmento_office', engine, if_exists='replace', index=False)
        fato_vendas.to_sql('fato_vendas',                engine, if_exists='replace', index=False)
        print("Esquema em Estrela salvo no Mysql.")
