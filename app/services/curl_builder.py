"""
Validated APIRequest
        ↓
Safe curl argument list

Takes the pydantic validated schema and then makes up a curl command 

"""
"""
Valid JSON request
        ↓
Pydantic validates it
        ↓
FastAPI route receives APIRequest
        ↓
Route returns the validated request
"""
from app.schemas.request import APIRequest
from urllib.parse import urlencode




def build_curl_command(request:APIRequest)-> list[str]:

    command = [
        "curl",
        "--silent",
        "--show-error",
        "--write-out",
        "\n__GETMAN_HTTP_STATUS__:%{http_code}",
        "-X",
        request.method,
    ]

    url=str(request.url)

    if request.query_params:
        query_string=urlencode(request.query_params)
        url=f"{url}?{query_string}"

    if request.headers:
        for key,val in request.headers.items():
            command.extend(["-H",f"{key}:{val}"])

    if request.body is not None:
        command.extend(["--data-raw", request.body])

    if request.content_type:
        command.extend(["-H",f"Content-Type:{request.content_type}"])

    command.append(url)

    return command



# req = APIRequest(
#     method="POST",
#     url="https://example.com/api",
#     headers={"Accept": "application/json"},
#     query_params={"page": "1"},
#     body='{"name": "test"}',
#     content_type="application/json",
# )

# print(build_curl_command(req))
