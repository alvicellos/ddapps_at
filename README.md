# Análise de partidas de futebol

O projeto usa dados da StatsBomb para explorar partidas de futebol em um painel Streamlit. O objetivo é comparar o desempenho dos jogadores, acompanhar a evolução dos eventos e responder a perguntas sobre o jogo. A API FastAPI gera resumos e perfis com um modelo de linguagem da Groq.

## Configuração e execução

Use Python 3.12 e uma conexão com a internet. No PowerShell, abra a pasta do projeto e execute os comandos abaixo para criar o ambiente e instalar as dependências.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Na mesma pasta de app.py, crie um arquivo .env com sua chave da Groq. Substitua o valor de exemplo e mantenha a chave em segredo.

```text
GROQ_API_KEY=sua_chave_aqui
```

Inicie a API e mantenha o terminal aberto.

```powershell
.\.venv\Scripts\python.exe -m uvicorn app:app --reload
```

Em outro terminal, na mesma pasta, inicie o painel.

```powershell
.\.venv\Scripts\python.exe -m streamlit run painel.py
```

Abra o [painel](http://localhost:8501) ou acesse a [documentação interativa da API](http://127.0.0.1:8000/docs) para testar as rotas.

## Exemplos de uso

No painel, selecione African Cup of Nations, temporada 2023 e Gambia X Cameroon. Clique em **Aplicar filtros** para ver o placar, as faltas, os cartões, os pênaltis e os autores dos gols.

No chat, escolha um tom formal, humorístico ou técnico, ou deixe o estilo em branco. Pergunte “Qual jogador teve mais finalizações no primeiro tempo?”. O agente informa o nome e a quantidade de finalizações, incluindo os empates.

Em Perfil do jogador, selecione Ali Sowe e clique em **Gerar perfil** para receber uma análise individual. Nos gráficos, selecione Passes, escolha um ou dois jogadores e clique em **Exibir**. O primeiro gráfico mostra o acumulado da partida. O segundo mostra o acumulado individual ou compara dois jogadores em barras agrupadas.

Para gerar um resumo pela API, envie o JSON abaixo para `POST /match_summary?tom=formal`. O parâmetro opcional `tom` define o estilo do resumo e aceita `formal`, `humoristico` ou `tecnico`. Informe-o na URL, fora do JSON. O campo temporada recebe o código da temporada, que neste exemplo é 107.

```json
{
  "competicao": "African Cup of Nations",
  "temporada": 107,
  "time1": "Gambia",
  "time2": "Cameroon",
  "match_id": 3920413
}
```

Exemplo de saída do resumo

```json
{"resumo": "Camarões venceu a Gâmbia por 3 a 2."}
```

Para testar POST /player_profile, use o mesmo JSON de entrada e acrescente o campo "jogador" com o valor "Ali Sowe".

Exemplo de saída do perfil

```json
{"perfil": "Ali Sowe realizou 12 passes e duas finalizações, sem marcar gols."}
```

Os textos gerados pela IA podem variar a cada consulta.

## Consulta aos parâmetros disponíveis

A API valida um campo por vez. Quando uma das situações abaixo ocorre, a resposta HTTP 400 traz orientações no campo `detail`.

- Competição inválida — lista as competições disponíveis.
- Código de temporada inválido — lista os códigos das temporadas da competição escolhida.
- Time inválido — lista as equipes da competição naquela temporada.
- Código da partida desconhecido — omita `match_id` ou envie `"match_id": null`. A API lista os códigos dos confrontos entre os dois times ou informa que eles não se enfrentaram naquela temporada.

Isso vale para `/match_summary` e `/player_profile`. Na segunda rota, informe também o nome do jogador. Para gerar o resumo ou o perfil, envie novamente a solicitação com o código da partida escolhida.
