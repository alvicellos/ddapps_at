import os
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

llm = ChatOpenAI(
    model="openai/gpt-oss-20b",    
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
)

def preparar_prompt_resumo(informacoes: dict):
    prompt_resumo_partida = f"""
    Você é um jornalista esportivo.
    Escreva uma notícia com base nos dados da partida.    
    
    DADOS DA PARTIDA:
    {informacoes}

    Escreva em português brasileiro, com linguagem jornalística.
    Se o nome do país estiver em inglês, traduza para português.
    Utilize exclusivamente os dados fornecidos.
    Os dados mostram o números de pênaltis marcados pelo árbitro.
    Não invente informações.
    Não faça inferências. 
    Não escreva em markdown.   
    """   
    return prompt_resumo_partida


def consultar_modelo(prompt_resumo, llm=llm):
    #resposta = llm.invoke("Explique em uma frase o que é aprendizado de máquina.")
    resposta = llm.invoke(prompt_resumo)
    print(resposta)
    return resposta.content