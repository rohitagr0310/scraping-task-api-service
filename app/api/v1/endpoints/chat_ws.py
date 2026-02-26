from fastapi import (
    APIRouter,
    Depends,
    WebSocket,
    WebSocketDisconnect,
    Query,
)
from app.database.database import get_db_session
from app.core.config import Configs
from app.core.constants import (
    INITIAL_CHAT_SUGGESTIONS_USER,
    INITIAL_CHAT_SUGGESTIONS_ADMIN,
)
import logging
from app.services.chat_service import ChatService

router = APIRouter()
config = Configs()
logger = logging.getLogger(__name__)


@router.websocket("/ws/admin/chat")
async def admin_chat_ws(
    websocket: WebSocket, token: str = Query(...), db=Depends(get_db_session)
):
    chat_service = ChatService(db=db)
    logger.debug("Authenticating websocket connection for admin chat")
    user = await chat_service.authenticate_websocket(token=token)
    if not user or user.role != config.ADMIN_ROLE:
        await websocket.close(code=1008)
        return

    await websocket.accept()
    # send initial greeting + suggestions
    await websocket.send_text(INITIAL_CHAT_SUGGESTIONS_ADMIN)
    try:
        while True:
            msg = await websocket.receive_text()
            stripped = (msg or "").strip()
            response = await chat_service.handle_search_message(stripped, db)
            await websocket.send_text(response)
    except WebSocketDisconnect:
        return


@router.websocket("/ws/user/chat")
async def user_chat_ws(
    websocket: WebSocket, token: str = Query(...), db=Depends(get_db_session)
):
    chat_service = ChatService(db=db)
    user = await chat_service.authenticate_websocket(token=token)

    if not user:
        await websocket.close(code=1008)
        return

    await websocket.accept()
    # send initial greeting + suggestions
    await websocket.send_text(INITIAL_CHAT_SUGGESTIONS_USER)
    try:
        while True:
            msg = await websocket.receive_text()
            stripped = (msg or "").strip()
            response = await chat_service.handle_search_message(stripped, db)
            await websocket.send_text(response)
    except WebSocketDisconnect:
        return
