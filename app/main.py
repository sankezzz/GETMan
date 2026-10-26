from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import router

app = FastAPI(title="GETMan API")

frontend_dir = Path(__file__).resolve().parents[1] / "frontend"
app.mount("/assets", StaticFiles(directory=frontend_dir), name="assets")

app.include_router(router=router)


@app.get("/", include_in_schema=False)
async def frontend():
    return FileResponse(frontend_dir / "index.html")


