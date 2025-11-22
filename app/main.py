from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.config import settings
from app.routers import llm
from app.services.agent_service import agent_singleton

@asynccontextmanager
async def lifespan(app: FastAPI):
    # ===== STARTUP =====
    print("Inicializando recursos...")

    # Aquí inicializas:
    # - agentes de IA
    # - vector stores
    # - conexiones a BD
    # - clientes globales
    # - caches
    # - etc.
    await agent_singleton.initialize()
    yield   # <- esto es IMPORTANTÍSIMO

    # ===== SHUTDOWN =====
    print("Cerrando recursos...")
    # aquí cierras conexiones, limpas buffers, etc.


app = FastAPI(
    title="IA Service",
    lifespan=lifespan
)

app.include_router(llm.router, prefix="/ia")
