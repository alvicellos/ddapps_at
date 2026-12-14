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

TONS = {
    "formal": "Utilize linguagem formal, culta e impessoal.",

    "humoristico": (
        "Utilize humor leve, expressões populares do futebol "
        "e criatividade, preservando os fatos."
    ),

    "tecnico": (
        "Utilize linguagem técnica especializada em futebol, "
        "priorizando estatísticas e indicadores de desempenho."
    )
}

def preparar_prompt_resumo(informacoes: dict, tom: str | None = None):
    
    instrucao_tom = TONS.get(tom, "")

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

    {instrucao_tom}
    """   
    return prompt_resumo_partida

def preparar_prompt_perfil(informacoes: dict):
    prompt_perfil = f"""
    Você é um jornalista esportivo especializado em análise de desempenho
    individual de jogadores de futebol.

    Sua tarefa é elaborar um perfil do desempenho do jogador durante
    uma partida, com base nas estatísticas fornecidas.

    Dados do jogador:
    {informacoes}

    Instruções:
    - Identifique o jogador pelo nome.
    - Descreva sua participação ofensiva considerando gols e finalizações.
    - Analise sua participação na circulação de bola considerando os passes.
    - Descreva seu comportamento disciplinar considerando faltas, cartões
      e pênaltis cometidos.
    - Apresente uma síntese do desempenho individual na partida.
    - Utilize exclusivamente as informações fornecidas.
    - Não invente posição, equipe, adversário, placar ou tempo em campo.
    - Não confunda passes realizados com passes certos.
    - Não confunda finalizações com chutes no alvo.
    - Evite julgamentos que não possam ser sustentados pelas estatísticas.

    Formato da resposta:
    - Escreva em português brasileiro.
    - Utilize linguagem jornalística, objetiva e natural.
    - Produza um texto corrido de até 100 palavras.
    - Não utilize listas, tabelas ou marcações Markdown.
    - Retorne apenas o perfil do jogador. 
    """   
    return prompt_perfil


def consultar_modelo(texto_prompt, llm=llm):
    #resposta = llm.invoke("Explique em uma frase o que é aprendizado de máquina.")
    resposta = llm.invoke(texto_prompt)
    print(resposta)
    return resposta.content