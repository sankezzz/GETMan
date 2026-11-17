import asyncio
import re
from pathlib import Path


"""
Here the python's asyncio creates a subprocess that will be responsible to run the WORKER process - and the worker process in itself creates a fork() which calls the curl 

"""

WORKER_PATH = (
    Path(__file__).resolve().parents[1]
    / "native"
    / "worker"
)

print("WORKER_PATH")

async def execute_curl(
    command: list[str],
    timeout: float = 20.0,
) -> dict:
    worker_command = [str(WORKER_PATH), *command]

    process = await asyncio.create_subprocess_exec(
        *worker_command,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )

    try:
        stdout, stderr = await asyncio.wait_for(
            process.communicate(),
            timeout=timeout,
        )

    except asyncio.TimeoutError:
        process.kill()
        await process.communicate()

        return {
            "success": False,
            "return_code": None,
            "stdout": "",
            "stderr": "curl request timed out",
        }

    decoded_stdout = stdout.decode("utf-8", errors="replace")
    status_match = re.search(r"\n__GETMAN_HTTP_STATUS__:(\d{3})\s*$", decoded_stdout)
    http_status = int(status_match.group(1)) if status_match and status_match.group(1) != "000" else None

    if status_match:
        decoded_stdout = decoded_stdout[:status_match.start()]

    return {
        "success": process.returncode == 0,
        "return_code": process.returncode,
        "stdout": decoded_stdout,
        "stderr": stderr.decode("utf-8", errors="replace"),
        "http_status": http_status,
    }
