from fastapi import APIRouter, HTTPException
from modelos import DescricaoJogo, lista_competicoes, nome_id, nomes_cods_temporadas
from funcoes import carregar_partidas, selecionar_matches, gerar_metricas
from motor_llm import consultar_modelo, preparar_prompt_resumo
from statsbombpy import sb

router = APIRouter()

@router.post("/match_summary")
def resumir_jogo(pedido_resumo: DescricaoJogo): 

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
    # #sb.events(match_id=3890540)
    metricas_partida = gerar_metricas(eventos_partida)
    prompt_resumo = preparar_prompt_resumo(metricas_partida)
    resumo_partida = consultar_modelo(prompt_resumo)
    print(resumo_partida)

    print(metricas_partida)
    print(prompt_resumo)

    return {"resumo": resumo_partida}                     
    #return {"message": "Chamada válida!"}

#python -m uvicorn app:app --reload

# @todo_router.get("/status")
# async def status_outro_nome():
#     return {'status': 'ok'}

# @todo_router.post("/todo")
# async def add(item: str):
#     todo_list.append(item)
#     return {"message": f"item '{item} foi adicionado para todo_list"}

# @todo_router.get("/todo")
# async def retrieve():
#     return {"todo_list": todo_list}

# todo_dict = {0: "abacate", 1: "maçã"}

# @todo_router.post("/todo_pydantic")
# async def add_pydantic(todo_item: Todo):
#     todo_dict[todo_item.id] = todo_item.item
#     return {"message": f'O item {todo_item.item} com id {todo_item.id} foi adicionado.'}

# @todo_router.get("/todo_pydantic")
# async def retrieve_pydantic():
#     return {"todo_dict": todo_dict}

# @todo_router.get("/todo_pydantic/{todo_id}")
# async def retrieve_item_pydantic(todo_id: int):
#     for id in todo_dict:
#         if id == todo_id:
#             return {"todo_item": {id: todo_dict[id]}}

#     return {"message": f"item com id {todo_id} não foi encontrado."}

# @todo_router.get("/todo_min_size_pydantic")
# async def retrieve_min_size_pydantic(min_size: int):
#     final_dict = {}
#     for id in todo_dict:
#         if len(todo_dict[id]) > min_size:
#             final_dict[id] = todo_dict[id]

#     return final_dict

# todos = [Todo(id=0, item="abacate"), Todo(id=1, item="maçã")]

# @todo_router.get("/todo_semresponsemodel/{todo_id}")
# async def retreive_todo_semresponsemodel(todo_id: int):
#     for todo in todos:
#         if todo_id == todo.id:
#             return todo
#     return Todo(id=-1, item="")

# @todo_router.get("/todo_responsemodel/{todo_id}", response_model=TodoOut)
# async def retreive_todo_responsemodel(todo_id: int):
#     for todo in todos:
#         if todo_id == todo.id:
#             return todo

#     return Todo(id=-1, item="")

# @todo_router.get("/todos_responsemodel", response_model=list[TodoOut])
# async def todos_responsemodel():
#     return todos

# @todo_router.get("/todo_httpexception", response_model=TodoOut)
# async def retreive_todo_httpexception(todo_id: int):
#     for todo in todos:
#         if todo.id == todo_id:
#             return todo

#     raise HTTPException(
#         status_code=404,
#         detail=f"todo_id '{todo_id}' não encontrado."
#     )

# @todo_router.post("/todo_httpexception", response_model=TodoOut, status_code=201)
# async def add_todo_httpexception(todo: TodoIn):
#     todos.append(Todo(id=len(todos), item=todo.item))
#     return todo