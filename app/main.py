from fastapi import FastAPI

from app.api.routes import router

app = FastAPI(title="GETMan API")


app.include_router(router=router)


