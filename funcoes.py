from statsbombpy import sb
import pandas as pd

#@st.cache_data
def carregar_competicoes():
    competicoes = sb.competitions()
    return competicoes

#@st.cache_data
def carregar_partidas(id_competicao, id_temporada):
    partidas = sb.matches(
        competition_id=id_competicao,
        season_id=id_temporada        )
    return partidas

#@st.cache_data
def carregar_eventos(id_partida):
    eventos_partida = sb.events(match_id=id_partida)
    return eventos_partida

def carregar_nome_id() -> dict[int: str]:
    ''' 
    Carrega os dados das competições e devolve um dicionário contendo os ids e nomes das competições
    '''
    competicoes = carregar_competicoes()
    nomes_competicoes = list(competicoes['competition_name'].unique())

    ids_competicoes = []
    for nome_competicao in nomes_competicoes:
        ids_competicoes.append(int(competicoes[competicoes['competition_name'] == nome_competicao].iloc[0, 0]))
    nome_id_competicao = {nome: id for id, nome in zip(ids_competicoes, nomes_competicoes)}

    return nome_id_competicao

def carregar_nome_codigo(dici_n_id, compet):
    '''
    Recebe o dicionário retornado de carregar_nome_id e o DataFrame 
    carregado por carregar_competicoes e retorna um dicionário
    em que a chave é o nome da competição e os valores uma lista com todos os Ids 
    de temporadas disponíveis para aquela competição
    '''
    nomes_cod_temporadas = {nome_competicao: [] for nome_competicao in dici_n_id.values()}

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

def carregar_eventos(id_partida):
    eventos_partida = sb.events(match_id=id_partida)
    return eventos_partida