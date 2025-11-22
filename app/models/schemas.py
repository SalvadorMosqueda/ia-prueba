from pydantic import BaseModel

class PreguntaRequest(BaseModel):
    pregunta: str

class AgentResponse(BaseModel):
    respuesta: str
