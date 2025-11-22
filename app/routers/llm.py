from fastapi import APIRouter, HTTPException
from app.models.schemas import PreguntaRequest, AgentResponse
from app.services.agent_service import agent_singleton

router = APIRouter()

@router.post("/preguntar")
async def preguntar(req: PreguntaRequest):
    try:
    
        result = await agent_singleton.ask(req.pregunta)
        # Normalizamos la respuesta a un string para devolver en "respuesta"
        return result
        if "content" in result:
            return {"respuesta": result["content"]}
        if "tool_calls" in result:
            # puedes formatearlo mejor; por ahora devolvemos un resumen
            return {"respuesta": f"Tool calls: {result['tool_calls']}"}
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
