"""
APIRequest
   ↓
build_curl_command()
   ↓
execute_curl()
   ↓
HTTP response
"""

from fastapi import APIRouter

from app.schemas.request import APIRequest
from app.services.curl_builder import build_curl_command
from app.services.curl_executor import execute_curl

router=APIRouter()

@router.get("/")
def health_check():
    return {"status": "ok"}

@router.post("/requests")
async def create_request(request:APIRequest):
    command=build_curl_command(request)
    result=await execute_curl(command)

    return result