from fastapi import FastAPI
#from routers import analytics_router
from listener import listener
import threading
import uvicorn
import logging

# Servidor web
app = FastAPI()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
#app.include_router(analytics_router.router)

if __name__ == "__main__":
    # Arranca el listener de RabbitMQ en un hilo
    listener_thread = threading.Thread(target=listener.run_processor, daemon=True)
    listener_thread.start()
    
    # Arranca el servidor FastAPI en el puerto 6010
    uvicorn.run("main:app", host="0.0.0.0", port=6010, reload=False)
