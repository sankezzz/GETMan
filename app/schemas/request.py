from pydantic import BaseModel,HttpUrl
from typing import Literal

"""
An API request must include:
- an HTTP method
- an absolute URL

It may include:
- headers
- query parameters
- a request body
- a content type

Invalid values must be rejected before any curl process is started.
"""


HttpMethod = Literal[
    "GET",
    "POST",
    "PUT",
    "PATCH",
    "DELETE",
    "HEAD",
    "OPTIONS",
]

class APIRequest(BaseModel):
    method: HttpMethod
    url:HttpUrl
    headers:dict[str,str]| None=None # key value pairs and none means optional
    query_params:dict[str,str]| None=None
    body:str|None=None
    content_type:str | None=None