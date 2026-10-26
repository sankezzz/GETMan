from pydantic import BaseModel

class CurlResponse(BaseModel):
    success:bool
    return_code:int | None
    stdout:str
    stderr:str

