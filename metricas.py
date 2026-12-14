def gerar_metricas(df_eventos):

    # Faltas na partida

    faltas = df_eventos[
        (df_eventos["type"] == "Foul Committed") &
        ~df_eventos["foul_committed_advantage"].eq(True)
    ]
    numero_de_faltas = len(faltas)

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
    cartoes_aplicados = len(cartoes)

    # Gols na partida
    gols = df_eventos[
        (
            (df_eventos['type'] == 'Shot') &
            (df_eventos['shot_outcome'] == 'Goal')
        )

        |

            (df_eventos['type'] == 'Own Goal For')    
    ]
    gols_na_partida = len(gols)

    gols_agrupados = gols.groupby("team").size()
    gols_por_jogador = {}
    for (time, jogador), quantidade in gols_agrupados.items():
        gols_por_jogador.setdefault(time, {})[jogador] = int(quantidade)
    gols_por_equipe = {equipe : int(gols_agrupados[equipe]) for equipe in gols_agrupados.index}

    # Pênaltis marcados
    penaltis = df_eventos[
        (df_eventos["type"] == "Shot") &
        (df_eventos["shot_type"] == "Penalty") &
        (df_eventos["period"] != 5)
    ]
    penaltis_marcados = len(penaltis)

    return numero_de_faltas, cartoes_aplicados, gols_na_partida, gols_por_equipe, gols_por_jogador, penaltis_marcados

#chamada
#numero_de_faltas, cartoes_aplicados, gols_na_partida, gols_por_equipe,gols_por_jogador, penaltis_marcados = gerar_metricas(eventos_partida)