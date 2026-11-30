from contextlib import asynccontextmanager
from fastapi import FastAPI
# importing the newly created router in routing.py (see __init__.py to know why .routing deleted)
#from api.events.routing import router as event_router
from api.events import router as event_router
from api.db.session import init_db
from fastapi.middleware.cors import CORSMiddleware





@asynccontextmanager
async def lifespan(app: FastAPI):
    # before app start up (executed once)
    init_db()
    yield # splits the startup code from the shut down code
    # shut down code
    # mostly clean up

app = FastAPI(lifespan=lifespan)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # allow all origins
    allow_credentials=True,
    allow_methods=["*"], # allow all methods
    allow_headers=["*"],
)
# include router into app
app.include_router(event_router, prefix="/api/events")

@app.get("/")
def read_root():
    return {"mohamed": "krouf"}


@app.get("/items/{item_id}")
def read_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "q": q}

# defining our health check function (go see notes.md)
@app.get("/healthz")
def read_api_health():
    return {"status": "ok"}