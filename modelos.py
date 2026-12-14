from funcoes import carregar_competicoes, carregar_nome_id, carregar_nome_codigo
from pydantic import BaseModel, Field

# Carga do DataFrame competições
competicoes = carregar_competicoes()

# Carga de 
# nome_competição: codigo_competicao
nome_id = carregar_nome_id(competicoes)

# OK print(f"NOME_ID: \n {nome_id}")

lista_competicoes = list(nome_id)

# OK print(lista_competicoes)

# Carga de 
# nome_competição: [temporadas]
nomes_cods_temporadas = carregar_nome_codigo(nome_id, competicoes)

# OK print(f"NOMES_COD_TEMPORDAS: \n {nomes_cods_temporadas}")

class DescricaoJogo(BaseModel):
    competicao : str
    temporada: int
    time1: str
    time2: str
    match_id: int | None

class DescricaoJogador(DescricaoJogo):
    match_id: int | None = None
    jogador: str | None = None

class ResumoJogo(BaseModel):
    resumo : str = Field(min_length=1)

class PerfilJogador(BaseModel):
    perfil : str = Field(min_length=1)

class DadosPartida(BaseModel):
    dados_partida : dict

