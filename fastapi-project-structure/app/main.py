from fastapi import FastAPI, Depends
from .dependencies import  get_token_header, get_query_token

from .internal  import admin

from .route import items, users, chat

# app = FastAPI(
#     dependencies=[Depends(get_query_token)]
# )

app = FastAPI()

app.include_router(users.router)
app.include_router(items.router)
app.include_router(chat.router)
app.include_router(items.public_router)
app.include_router(
    admin.router,
    prefix="/admin",
    tags=["admin"],
    dependencies=[Depends(get_token_header), Depends(get_query_token)],
    responses={418: {"description": "I 'm a teapot"}}
)

@app.get("/" ,dependencies=[Depends(get_query_token)])
async def root() -> dict:
    return { "message": "Hello Bigger Applications!"}


