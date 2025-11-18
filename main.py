from fastapi import FastAPI, Request, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from backup.connect_ssh import SSHConnect

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
connect = SSHConnect()

@app.get("/")
async def root(nav: str | None = None):
    if nav != None:
        folder = connect.nav_folder(nav)
        return {"nav": folder}
    return {"message": "Hello World"}

@app.post("/init/backup")
async def init_backup():
    result = connect.threading_status()
    return result

@app.get("/status/backup")
async def status_backup():
    return {"status": connect.status, "log": connect.log}