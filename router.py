from fastapi import APIRouter, HTTPException
from modelos import DescricaoJogo, DescricaoJogador, ResumoJogo, DadosPartida, PerfilJogador, lista_competicoes, nome_id, nomes_cods_temporadas
from funcoes import carregar_partidas, selecionar_matches, agregar_dados, gerar_metricas
from motor_llm import consultar_modelo, preparar_prompt_resumo, preparar_prompt_perfil
from statsbombpy import sb
from typing import Literal

router = APIRouter()
#python -m uvicorn app:app --reload

@router.post("/match_summary")
def resumir_jogo(
    pedido_resumo: DescricaoJogo,
    resumo_jogador=False,
    tom: Literal["formal", "humoristico", "tecnico"] | None = None
):
    if pedido_resumo.time1 == pedido_resumo.time2:
           raise HTTPException(
            status_code=400,
            detail=f"O time da casa e o time visitante são iguais."
        )
    
    if pedido_resumo.competicao not in lista_competicoes:
        raise HTTPException(
            status_code=400,
            detail=f"Competições disponíveis: {", ".join(lista_competicoes)}"
        )    
    
    if pedido_resumo.temporada not in nomes_cods_temporadas[pedido_resumo.competicao]:
        raise HTTPException(
            status_code=400,
            detail=f"Temporadas disponíveis para {pedido_resumo.competicao}: {nomes_cods_temporadas[pedido_resumo.competicao]}"
        )

    cod_competicao = nome_id[pedido_resumo.competicao]
    partidas = carregar_partidas(cod_competicao, pedido_resumo.temporada)
    times = set(partidas['home_team']) | set(partidas['away_team'])    
    
    if pedido_resumo.time1 not in times or pedido_resumo.time2 not in times:
            raise HTTPException(
            status_code=400,
            detail=f"Um ou os dois times informados não fazem parte deste campeonato ou temporada. Os times na competição {pedido_resumo.competicao} são: {", ".join(times)}"
        )

    confrontos = selecionar_matches(pedido_resumo.time1, pedido_resumo.time2, partidas)
    ids_matches = list(confrontos['match_id'])

    if not ids_matches:
        raise HTTPException(
            status_code=400,
            detail="Os times não se enfrentaram nesta temporada."
        )

    if pedido_resumo.match_id is None:
        raise HTTPException(
        status_code=400,        
        detail=f"Código da partida ausente. Os códigos das partidas entre {pedido_resumo.time1} e {pedido_resumo.time2} são: {ids_matches}."
        )
        
    print("Chamada válida !")
    eventos_partida = sb.events(match_id=pedido_resumo.match_id)
    dados_agregados = agregar_dados(eventos_partida)

    if not resumo_jogador:
        metricas_partida = gerar_metricas(dados_agregados)

        prompt_resumo = preparar_prompt_resumo(
            metricas_partida,
            tom=tom
        )

        resumo_partida = consultar_modelo(prompt_resumo)
        print(resumo_partida)

        # Bloco prints verificação
        print(metricas_partida)
        print(prompt_resumo)

        return ResumoJogo(resumo=resumo_partida) 

    else:
        #return {"dados_partida" : dados_agregados}
        return DadosPartida(dados_partida=dados_agregados)

@router.post("/player_profile")
def perfil_jogador(pedido_resumo_jogador: DescricaoJogador):

    jogador = pedido_resumo_jogador.jogador

    if not jogador or not jogador.strip():
        raise HTTPException(
            status_code=400,
            detail="Informe o nome do jogador para consultar seu perfil."
        )
    #print(stats_jogo['dados_partida'])
    stats_jogo = resumir_jogo(pedido_resumo_jogador, resumo_jogador=True)
    metricas_jogador, jogadores_na_partida = gerar_metricas(stats_jogo.dados_partida, jogador=jogador)
    if metricas_jogador is None:
        raise HTTPException(
        status_code=400,        
        detail=f"O jogador {jogador} não participou da partida. Jogadores que atuaram na partida: {', '.join(jogadores_na_partida)}"
        )
    else:
        #{"jogador":"Ali Sowe","faltas_cometidas":0,"cartoes_recebidos":0,"gols_marcados":0,"penaltis_cometidos":0,"finalizacoes":2,"passes":12}
        prompt_perfil = preparar_prompt_perfil(metricas_jogador)
        perfil_jogador = consultar_modelo(prompt_perfil)     
        print(metricas_jogador)
        #return {"perfil": perfil_jogador}
        #return {"mensagem": "oi"}
        return PerfilJogador(perfil=perfil_jogador)


# "competicao": "African Cup of Nations",
# "temporada": 107,
# "time1": "Gambia",
# "time2": "Cameroon",
# "match_id": 3920413
# "player":

# Sem ajuste de tom
#prompt = preparar_prompt_resumo(metricas_partida)

# Formal
#prompt = preparar_prompt_resumo(metricas_partida, tom="formal")

# Humorístico
#prompt = preparar_prompt_resumo(metricas_partida, tom="humoristico")

# Técnico
#prompt = preparar_prompt_resumo(metricas_partida, tom="tecnico")