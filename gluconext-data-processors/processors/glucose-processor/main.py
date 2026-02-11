from fastapi import FastAPI
from pydantic import BaseModel
from routers import glucose
from listener import listener
import threading
import uvicorn

# Servidor web
app = FastAPI()
app.include_router(glucose.router)

if __name__ == "__main__":
    # Arranca el listener de RabbitMQ en un hilo
    listener_thread = threading.Thread(target=listener.run_processor, daemon=True)
    listener_thread.start()
    
    # Arranca el servidor FastAPI en el puerto 6010
    uvicorn.run("main:app", host="0.0.0.0", port=6010, reload=False)
