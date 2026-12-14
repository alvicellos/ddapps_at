import streamlit as st
from statsbombpy import sb
import pandas as pd

@st.cache_data
def carregar_competicoes():
    competicoes = sb.competitions()    
    competicoes.loc[competicoes['competition_name'] == '1. Bundesliga', 'competition_name'] = 'Bundesliga'    
    return competicoes

@st.cache_data
def carregar_partidas(id_competicao, id_temporada):
    partidas = sb.matches(
        competition_id=id_competicao,
        season_id=id_temporada        )
    return partidas

@st.cache_data
def carregar_eventos(id_partida):
    eventos_partida = sb.events(match_id=id_partida)
    return eventos_partida

def carregar_nome_id(competicoes_df: pd.DataFrame) -> dict[str: int]:
    ''' 
    Recebe o DataFrame carregado de carregar_competicoes 
    e devolve um dicionário contendo os nomes e IDs das competições
    {nome_competicao: id_competicao}
    '''    
    nomes_competicoes_df = list(competicoes_df['competition_name'].unique())

    ids_competicoes_df = []
    for nome_competicao in nomes_competicoes_df:
        ids_competicoes_df.append(int(competicoes_df[competicoes_df['competition_name'] == nome_competicao].iloc[0, 0]))
    nome_id_competicao = {nome: id for id, nome in zip(ids_competicoes_df, nomes_competicoes_df)}

    #dados["primeiro_nome"] = dados.pop("1. Bundesliga")
    return nome_id_competicao

def carregar_nome_codigo(dici_n_id: dict, compet: pd.DataFrame) -> dict[str : [int]]:
    '''
    Recebe o dicionário retornado de carregar_nome_id e o DataFrame 
    carregado por carregar_competicoes e retorna um dicionário
    em que a chave é o nome da competição e os valores são uma lista com todos os Ids 
    de temporadas disponíveis para aquela competição
    {nome_competicao : codigo_temporada_1, codigo_temporada_2}
    '''
    nomes_cod_temporadas = {nome_competicao: [] for nome_competicao in dici_n_id}

    for competition_name in nomes_cod_temporadas:
        lst_nome_id_temporadas = [int(id_season) for id_season in compet[compet['competition_name'] == competition_name]['season_id'].unique()]
        nomes_cod_temporadas[competition_name] = lst_nome_id_temporadas

    return nomes_cod_temporadas

def carregar_jogos(id_competicao, temporada) -> pd.DataFrame:
    '''
    Recebe o ID da competição e o ID da temporada carrega um DataFrame com informações gerais sobre os jogos (inclusive a coluna 'match_id')
    '''
    partidas = sb.matches(
        competition_id=id_competicao,
        season_id=temporada,
    )
    return partidas

# De alguma forma precisa retornar os nomes dos times
# home team e away team estão nas partidas

def selecionar_matches(time1: str, time2:str, partidas_temporada: pd.DataFrame) -> pd.DataFrame:
    '''
    Recebe os nomes dos dois times e um DataFrame de uma competição em uma temporada.
    Retorna o DataFrame apenas com os confrontos entre os dois times.
    '''

    partidas_times = partidas_temporada[        
        (partidas_temporada['home_team'] == time1) &
        (partidas_temporada['away_team'] == time2)
        |
        (partidas_temporada['home_team'] == time2) &
        (partidas_temporada['away_team'] == time1)
    ]

    return partidas_times

def carregar_eventos(id_partida):
    eventos_partida = sb.events(match_id=id_partida)
    return eventos_partida

# def gerar_metricas(df_eventos, jogador="partida"):
    
#     # Faltas na partida
#     faltas = df_eventos[
#         (df_eventos["type"] == "Foul Committed") &
#         ~df_eventos["foul_committed_advantage"].eq(True)
#     ]
#     numero_de_faltas = len(faltas)

#     # Cartões aplicados 
#     tipos_cartao = ["Yellow Card", "Red Card", "Second Yellow"]

#     cartoes = df_eventos[
#         (
#             (df_eventos["type"] == "Foul Committed") &
#             (df_eventos["foul_committed_card"].isin(tipos_cartao))
#         ) |
#         (
#             (df_eventos["type"] == "Bad Behaviour") &
#             (df_eventos["bad_behaviour_card"].isin(tipos_cartao))
#         )
#     ]
#     cartoes_aplicados = len(cartoes)

#     # Gols na partida
#     gols = df_eventos[
#         (
#             (df_eventos['type'] == 'Shot') &
#             (df_eventos['shot_outcome'] == 'Goal')
#         )

#         |

#             (df_eventos['type'] == 'Own Goal For')    
#     ]
    
#     gols_na_partida = len(gols)

#     gols_por_equipe = {}
#     gols_por_jogador = {}

#     if gols_na_partida > 0:
#         gols_agrupados = gols.groupby("team").size()
#         gols_por_equipe = {
#             equipe: int(quantidade)
#             for equipe, quantidade in gols_agrupados.items()
#         }

#         gols_jogadores = gols.groupby(["team", "player"]).size()

#         for (time, jogador), quantidade in gols_jogadores.items():
#             gols_por_jogador.setdefault(time, {})[jogador] = int(quantidade)

#     # Pênaltis marcados
#     penaltis = df_eventos[
#         (df_eventos["type"] == "Shot") &
#         (df_eventos["shot_type"] == "Penalty") &
#         (df_eventos["period"] != 5)
#     ]
#     penaltis_marcados = len(penaltis)

#     #return numero_de_faltas, cartoes_aplicados, gols_na_partida, gols_por_equipe, gols_por_jogador, penaltis_marcados
#     return {
#     "numero_de_faltas": numero_de_faltas,
#     "cartoes_aplicados": cartoes_aplicados,
#     "gols_na_partida": gols_na_partida,
#     "gols_por_equipe": gols_por_equipe,
#     "gols_por_jogador": gols_por_jogador,
#     "penaltis_marcados": penaltis_marcados
#     }

#chamada
#numero_de_faltas, cartoes_aplicados, gols_na_partida, gols_por_equipe,gols_por_jogador, penaltis_marcados = gerar_metricas(eventos_partida)

# primeiro filtrar por jogador ? e quando forem 2 rodar um loop
# aproveitar a mesma função ? uma função nova tem que receber o DF de novo
# posso ter controles e aproteitar o funcionamento da função de já existe
# faltas cometidas e penaltis - deriva de faltas cometidas
# cartões recebidos - deriva de cartoes aplicados
# gols marcados - (podemos acessar)
# finalizações (nova)
# passes(nova)

@st.cache_data
def agregar_dados(df_eventos):
    ''' Devolver o dicinário com os dataframes'''
    
    # Faltas na partida
    faltas = df_eventos[
        (df_eventos["type"] == "Foul Committed") &
        ~df_eventos["foul_committed_advantage"].eq(True)
    ]

    # Cartões aplicados 
    tipos_cartao = ["Yellow Card", "Red Card", "Second Yellow"]

    cartoes = df_eventos[
        (
            (df_eventos["type"] == "Foul Committed") &
            (df_eventos["foul_committed_card"].isin(tipos_cartao))
        ) |
        (
            (df_eventos["type"] == "Bad Behaviour") &
            (df_eventos["bad_behaviour_card"].isin(tipos_cartao))
        )
    ]

    # Gols na partida
    gols = df_eventos[
        (
            (df_eventos['type'] == 'Shot') &
            (df_eventos['shot_outcome'] == 'Goal')
        )

        |

            (df_eventos['type'] == 'Own Goal For')    
    ]
    
    # Pênaltis marcados
    penaltis = df_eventos[
        (df_eventos["type"] == "Shot") &
        (df_eventos["shot_type"] == "Penalty") &
        (df_eventos["period"] != 5)
    ]

    finalizacoes = df_eventos[
        (df_eventos["type"] == "Shot") &
        (df_eventos["period"] != 5)
    ]

    passes = df_eventos[
        df_eventos["type"] == "Pass"
    ]
    
    return {
    "faltas": faltas,
    "cartoes": cartoes,
    "gols": gols,
    "penaltis_marcados": penaltis,
    "finalizacoes": finalizacoes,
    "passes": passes,
    "player": df_eventos["player"].dropna().unique().tolist()
    }

def gerar_metricas(dados_agregados, jogador=None):
    # faltas, cartoes, gols, penaltis
    if not jogador:
        faltas_jogo = len(dados_agregados['faltas'])
        cartoes_jogo = len(dados_agregados['cartoes'])
        gols_partida = len(dados_agregados['gols'])

        gols_por_equipe = {}
        gols_por_jogador = {}

        if gols_partida > 0:
            gols_agrupados = dados_agregados['gols'].groupby("team").size()
            gols_por_equipe = {
                equipe: int(quantidade)
                for equipe, quantidade in gols_agrupados.items()
            }

            gols_jogadores = dados_agregados['gols'].groupby(["team", "player"]).size()

            for (time, jogador), quantidade in gols_jogadores.items():
                gols_por_jogador.setdefault(time, {})[jogador] = int(quantidade)

        penaltis_jogo = len(dados_agregados['penaltis_marcados'])

        return {
                "numero_de_faltas": faltas_jogo,
                "cartoes_aplicados": cartoes_jogo,
                "gols_na_partida": gols_partida,
                "gols_por_equipe": gols_por_equipe,
                "gols_por_jogador": gols_por_jogador,
                "penaltis_marcados": penaltis_jogo,
        }

    else:
        jogadores_partida = dados_agregados["player"]
        if jogador not in jogadores_partida:
            return None, jogadores_partida  
        return {
            "jogador": jogador,
            "faltas_cometidas": int((dados_agregados["faltas"]["player"] == jogador).sum()),
            "cartoes_recebidos": int((dados_agregados["cartoes"]["player"] == jogador).sum()),
            "gols_marcados": int((dados_agregados["gols"]["player"] == jogador).sum()),
            "penaltis_cometidos": int((
                (dados_agregados["faltas"]["player"] == jogador) &
                (dados_agregados["faltas"].get("foul_committed_penalty", False) == True)
            ).sum()),
            "finalizacoes": int((dados_agregados["finalizacoes"]["player"] == jogador).sum()),
            "passes": int((dados_agregados["passes"]["player"] == jogador).sum())
        }, jogadores_partida