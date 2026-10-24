from fastapi import FastAPI

app = FastAPI(title="GETMan API")


@app.get("/")
def health_check():
    return {"status": "ok"}
