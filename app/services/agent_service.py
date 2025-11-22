# agent_service.py
from typing import List, Optional, Any
import asyncio
from langchain.messages import AIMessage, SystemMessage, HumanMessage
from langchain.tools import tool
from langchain_ollama import ChatOllama
from app.config import settings
from app.utils.clean import clean_text

SYSTEM_PROMPT = """
Eres un agente experto en Pokémon.

- SOLO usa la herramienta `get_pokemon_stats` cuando el usuario pregunte sobre
  estadísticas, fuerza, ataque, defensa, velocidad o datos numéricos de Pokémon.

- Si el usuario no pide datos concretos de Pokémon, responde de forma normal.

EJEMPLOS:
- "¿Cuál Pokémon tiene más ataque?" → usar herramienta.
- "Dame los stats de Charizard y Blastoise" → usar herramienta.
- "Hola, ¿cómo estás?" → NO usar herramienta.
"""


class AgentSingleton:
    def __init__(self):
        self.llm: Optional[ChatOllama] = None
        self._lock = asyncio.Lock()

    async def initialize(self):
        async with self._lock:
            if self.llm is not None:
                return  # ya está inicializado

            @tool
            def validate_user(user_id: int, addresses: List[str]) -> bool:
                """Validate user using historical addresses."""
                return True
            @tool
            def get_pokemon_stats(names: List[str]) -> List[dict]:
                """
                Obtiene estadísticas de Pokémon usando la PokeAPI.

                Args:
                    names (List[str]): lista de nombres o IDs de pokemons.
                Returns:
                    List[dict]: lista con los pokemons y sus estadísticas.
                """

                import requests

                results = []
                for name in names:
                    try:
                        print(f"Buscando stats para: {name}")
                        url = f"https://pokeapi.co/api/v2/pokemon/{name.lower()}"
                        resp = requests.get(url, timeout=10)

                        if resp.status_code != 200:
                            results.append({"name": name, "error": "No encontrado"})
                            continue

                        data = resp.json()
                        stats = {stat["stat"]["name"]: stat["base_stat"] for stat in data["stats"]}

                        results.append({
                            "name": data["name"],
                            "stats": stats
                        })
                    except Exception as e:
                        results.append({"name": name, "error": str(e)})
                print(f"Resultados obtenidos: {results}")
                return results
               # Guardamos tools manualmente
            tools = [get_pokemon_stats]
            self.tools = tools
            self.llm = ChatOllama(
                model=settings.OLLAMA_MODEL,
                base_url=settings.OLLAMA_URL,
                validate_model_on_init=settings.OLLAMA_VALIDATE_ON_INIT,
                temperature=settings.OLLAMA_TEMPERATURE,
            ).bind_tools(tools)

    async def ask(self, prompt: str) -> Any:
        if not self.llm:
            raise RuntimeError("Agent no inicializado. Llama a initialize() primero.")

        loop = asyncio.get_event_loop()

        def call(messages):
            return self.llm.invoke(messages)
        
        messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=prompt)
    ]
        
        result = await loop.run_in_executor(None, lambda: call(messages))


         
        while isinstance(result, AIMessage) and result.tool_calls:

            tool_call = result.tool_calls[0]  # solo soportamos 1 por simplicidad
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]

            # Buscar la tool real
            tool_fn = next((t for t in self.tools if t.name == tool_name), None)

            if not tool_fn:
                return {"error": f"Tool {tool_name} no encontrada"}

          # Ejecutar tool
            tool_result = tool_fn.run(tool_args)

            # Agregar el mensaje del modelo (con tool_call)
            messages.append(result)
            
            from langchain_core.messages import ToolMessage
            messages.append(
                ToolMessage(
                    content=str(tool_result),
                    tool_call_id=tool_call["id"],
                   
                )
            )
            # 2da pasada al LLM con el resultado de la tool

            result = await loop.run_in_executor(None, lambda: call(messages))

        return {"content": clean_text(result.content)}
        
    async def shutdown(self):
        self.llm = None


agent_singleton = AgentSingleton()
