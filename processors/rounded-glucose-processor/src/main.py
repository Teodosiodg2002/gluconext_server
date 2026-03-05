from fastapi import FastAPI
from routers import glucose_router
from listener import listener
from repository.models.processed_glucose import ProcessedGlucoseRounded
import threading
import uvicorn

# Servidor web
app = FastAPI()

# Verificación: este processor debe usar SIEMPRE la tabla processed_glucose_rounded
assert ProcessedGlucoseRounded.__tablename__ == "processed_glucose_rounded", (
    f"ERROR: Tabla incorrecta '{ProcessedGlucoseRounded.__tablename__}'. "
    "Debe ser 'processed_glucose_rounded'. Reconstruye la imagen Docker con --no-cache."
)
app.include_router(glucose_router.router)

if __name__ == "__main__":
    # Arranca el listener de RabbitMQ en un hilo
    listener_thread = threading.Thread(target=listener.run_processor, daemon=True)
    listener_thread.start()
    
    # Arranca el servidor FastAPI en el puerto 6010
    uvicorn.run("main:app", host="0.0.0.0", port=6010, reload=False)
