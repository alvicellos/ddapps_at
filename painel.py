"""Execute com streamlit run painel.py, com o FastAPI na porta 8000."""
import streamlit as st

from funcoes import (
    acumulado_evento, grafico_acumulado, agregar_dados, carregar_competicoes, carregar_eventos,
    carregar_partidas, conversar_partida, gerar_metricas, obter_perfil,
)

st.set_page_config(page_title="Raio-X da partida", page_icon="⚽", layout="wide")

with st.sidebar:
    st.header("Filtros")
    try:
        catalogo = carregar_competicoes()
    except Exception as erro:
        st.error(f"Não foi possível carregar as competições. {erro}")
        st.stop()
    if catalogo.empty:
        st.info("Nenhuma competição disponível.")
        st.stop()
    nomes = catalogo.set_index("competition_id")["competition_name"].to_dict()
    competicao = st.selectbox("Competição", sorted(nomes, key=nomes.get),
                              format_func=nomes.get)
    opcoes = catalogo[catalogo["competition_id"] == competicao]
    anos = opcoes.set_index("season_id")["season_name"].to_dict()
    temporada = st.selectbox("Temporada", sorted(anos, key=anos.get, reverse=True),
                              format_func=anos.get, key=f"temporada_{competicao}")
    try:
        jogos = carregar_partidas(int(competicao), int(temporada)).sort_values("match_date")
    except Exception as erro:
        st.error(f"Não foi possível carregar os jogos. {erro}")
        st.stop()
    if jogos.empty:
        st.info("Não há jogos nesta temporada.")
        st.stop()
    duplas = ["home_team", "away_team"]
    repetidos = jogos.duplicated(duplas, keep=False)
    ordem = jogos.groupby(duplas).cumcount() + 1
    confrontos = {}
    for jogo, repetido, numero in zip(jogos.itertuples(), repetidos, ordem):
        nome = f"{jogo.home_team} X {jogo.away_team}"
        confrontos[int(jogo.match_id)] = f"{nome} · Jogo {numero}" if repetido else nome

    partida = st.selectbox("Confronto", list(confrontos), format_func=confrontos.get, key=f"jogo_{competicao}_{temporada}")
    jogo = jogos.loc[jogos.match_id == partida].iloc[0]
    data_jogo = "/".join(str(jogo.match_date)[:10].split("-")[::-1])
    st.write(f"Data do jogo: {data_jogo}")

    aplicar = st.button("Aplicar filtros", type="primary", use_container_width=True)
    if aplicar or "filtros_aplicados" not in st.session_state:
        st.session_state["filtros_aplicados"] = (
            nomes[competicao], int(temporada), anos[temporada], partida, jogo
        )
    elif partida != st.session_state["filtros_aplicados"][3]:
        st.caption("Clique em Aplicar filtros para atualizar o painel.")

    st.caption("Aplique os filtros antes de fazer perguntas sobre a partida.")

nome_competicao, temporada_id, nome_temporada, partida, jogo = st.session_state["filtros_aplicados"]
casa, visitante = jogo.home_team, jogo.away_team

st.title("Painel de Estísticas de Jogos")
''' #### Raio-X da Partida:'''
st.subheader(f"{casa}  {int(jogo.home_score)} X {int(jogo.away_score)}  {visitante}")
st.caption(f"{nome_competicao}  •  {nome_temporada}")
st.divider()

try:
    if st.session_state.get("partida_carregada") != partida or "dados_agente" not in st.session_state:
        with st.spinner("Carregando eventos da partida…"):
            eventos = carregar_eventos(partida)
            dados = agregar_dados(eventos)
            atletas = eventos[["team", "player"]].dropna().drop_duplicates()
            st.session_state["estatisticas"] = (
                gerar_metricas(dados), atletas.sort_values(["team", "player"])
            )
            fim = int(eventos["minute"].max()) + 1
            st.session_state["linha_tempo"] = fim, {
                campo: tabela[["minute", "team", "player"]]
                for campo, tabela in dados.items() if campo != "player"
            }
            st.session_state["dados_agente"] = dados
            st.session_state["partida_carregada"] = partida
    metricas, atletas = st.session_state["estatisticas"]
except Exception as erro:
    st.error(f"Não foi possível carregar as estatísticas. {erro}")
    st.stop()

with st.container(border=True):
    st.markdown("**Pergunte sobre a partida:**")
    estilos = {"formal": "Formal", "humoristico": "Humorístico", "tecnico": "Técnico"}
    tom = st.segmented_control(
        "Estilo de narração", list(estilos), format_func=estilos.get,
        selection_mode="single", key="tom_chat",
        help="Clique novamente no estilo selecionado para voltar ao tom padrão.",
    )
    historico = st.session_state.setdefault("conversas", {}).setdefault(partida, [])
    mensagens = st.container(height=250) if historico else st.container()
    for mensagem in historico:
        with mensagens.chat_message(mensagem["role"]):
            st.write(mensagem["content"])

    pergunta = st.chat_input("Quem deu mais passes na partida?",
                             key=f"chat_{partida}", max_chars=1500)
    if pergunta and pergunta.strip():
        pergunta = pergunta.strip()
        with mensagens.chat_message("user"):
            st.text(pergunta)
        contexto = {
            "tom": tom,
            "competicao": nome_competicao, "temporada": nome_temporada,
            "data": str(jogo.match_date), "mandante": casa, "visitante": visitante,
            "gols_mandante": int(jogo.home_score), "gols_visitante": int(jogo.away_score),
            "metricas": metricas,
        }
        with mensagens.chat_message("assistant"):
            try:
                with st.spinner("Consultando os dados da partida…"):
                    resposta = conversar_partida(
                        contexto, historico, pergunta, st.session_state["dados_agente"]
                    )
            except Exception:
                st.error("Não foi possível obter a resposta. Verifique a conexão e a configuração da Groq.")
            else:
                historico.extend([
                    {"role": "user", "content": pergunta},
                    {"role": "assistant", "content": resposta},
                ])
                st.write(resposta)

for coluna, (nome, campo) in zip(st.columns(3), [
    ("Faltas", "numero_de_faltas"),
    ("Cartões", "cartoes_aplicados"), ("Pênaltis", "penaltis_marcados"),
]):
    coluna.metric(nome, metricas[campo])

st.subheader("Quem marcou")
for coluna, time in zip(st.columns(2), (casa, visitante)):
    coluna.write(time)
    autores = metricas["gols_por_jogador"].get(time, {})
    coluna.caption(" · ".join(f"{nome} ({qtd})" for nome, qtd in autores.items())
                   or "Nenhum autor de gol registrado")

st.subheader("Resumo da atuação:")
st.write("Escolha um jogador e leia sobre a atuação dele na partida.")
with st.expander("Perfil do jogador", expanded=True):
    escolhas = list(atletas.itertuples(index=False, name=None))
    if not escolhas:
        st.info("Não há jogadores registrados nos eventos desta partida.")
        st.stop()
    equipe, jogador = st.selectbox("Jogador", escolhas,
                                   format_func=lambda item: f"{item[1]} — {item[0]}",
                                   key=f"atleta_{partida}")
    chave = (partida, equipe, jogador)
    perfis = st.session_state.setdefault("perfis", {})
    if st.button("Gerar perfil" if chave not in perfis else "Gerar novamente",
                 key=repr(chave), type="primary"):
        pedido = dict(competicao=nome_competicao, temporada=temporada_id,
                      time1=casa, time2=visitante, match_id=int(partida), jogador=jogador)
        try:
            with st.spinner("Analisando o desempenho do jogador…"):
                texto = obter_perfil(pedido)
            if texto:
                perfis[chave] = texto
        except ValueError as erro:
            st.warning(str(erro))
        except RuntimeError as erro:
            st.error(str(erro))
    if chave in perfis:
        st.caption("Perfil gerado utilizando IA com base nos eventos da partida")
        st.write(perfis[chave])

st.divider()
st.header("Evolução da partida em gráficos")
'''> Escolha o evento para ver como ele foi desenvolvido ao longo do jogo.  
Visualize os dados da partida inteira, de um jogador específico ou compare a performance de dois jogadores.'''
eventos_disponiveis = {
    "Passes": "passes", "Finalizações": "finalizacoes", "Gols": "gols",
    "Faltas": "faltas", "Cartões": "cartoes", "Pênaltis": "penaltis_marcados",
}
fim, linha_tempo = st.session_state["linha_tempo"]
filtros, graficos = st.columns([1, 2.5], gap="large")
with filtros.form(f"filtros_graficos_{partida}"):
    evento = st.selectbox("Evento", list(eventos_disponiveis))
    rotulos = {atleta: f"{atleta[1]} — {atleta[0]}" for atleta in escolhas}
    primeiro = st.selectbox("Jogador 1", escolhas, format_func=rotulos.get)
    segundo = st.selectbox("Jogador 2 (opcional)", escolhas, index=None,
                           placeholder="Sem comparação", format_func=rotulos.get)
    exibir = st.form_submit_button("Exibir", type="primary", width="stretch")

selecao = st.session_state.setdefault("graficos_aplicados", {})
if exibir:
    if primeiro == segundo:
        filtros.warning("Escolha dois jogadores diferentes para comparar.")
    else:
        selecao[partida] = evento, primeiro, segundo

with graficos:
    if partida not in selecao:
        st.info("Escolha o evento e os jogadores e clique em Exibir.")
    else:
        evento, primeiro, segundo = selecao[partida]
        registros = linha_tempo[eventos_disponiveis[evento]]
        comparados = [primeiro, segundo] if segundo else [primeiro]
        for titulo, grupo in [("Jogo", []), ("Jogadores" if segundo else "Jogador", comparados)]:
            with st.container(border=True):
                st.subheader(f"{titulo} · {evento}")
                tabela = acumulado_evento(registros, fim, grupo)
                st.altair_chart(grafico_acumulado(tabela, evento), width="stretch")
                if tabela["Acumulado"].max() == 0:
                    st.caption("Nenhuma ocorrência para esta seleção.")
