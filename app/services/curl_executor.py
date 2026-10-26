"""
We here are using asycio - not threads becz threads blcok the current process and do not do it parallely

However, asyncio does not mean unlimited requests. Every request still creates:
- A curl process
- Network connections
- Memory usage
- File descriptors

we need to scale here on - and we need to keep an concurrency limit to how much can we send at once and how can we get output 
"""

import asyncio


"""here we are introducing semaphores - that way we can restirict how many processes can use - the resource at the same time  """

MAX_CONCURRENT_CURL = 10
curl_semaphore = asyncio.Semaphore(MAX_CONCURRENT_CURL)


async def execute_curl(
        command:list[str],
        timeout:float=20.0,
) -> dict:

    async with curl_semaphore:
        process=await asyncio.create_subprocess_exec(
            *command,  # * here helps expand the list into spearate operating system argyments - it does not combine into one commands which is helpful for security
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )

    try:
        stdout,stderr=await asyncio.wait_for(
            process.communicate(),
            timeout=timeout
        )

    except asyncio.TimeoutError:
        process.kill()
        await process.communicate()

        return{
            "success":False,
            "return_code":None,
            "stdout":"",
            "stderr":"curl request timed out"
        }

    return {
        "success": process.returncode == 0,
        "return_code": process.returncode,
        "stdout": stdout.decode("utf-8", errors="replace"),
        "stderr": stderr.decode("utf-8", errors="replace"),
    }

