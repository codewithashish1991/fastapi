from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Request
from fastapi.responses import  HTMLResponse
from fastapi.templating import Jinja2Templates

router = APIRouter(prefix="/chat", tags=["Chat"])

template = Jinja2Templates("app/templates")

class ConnectionManager:
    def __init__(self):
        self.active_connections:list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await  websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket:WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message:str):
        for connection in self.active_connections:
            await connection.send_text(message)

manager = ConnectionManager()

@router.get("/", response_class=HTMLResponse)
async def get_chat_page(request:Request):
    return  template.TemplateResponse(
        "chat.html",
        {"request": request}
    )

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await  manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await manager.broadcast(f"User: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
