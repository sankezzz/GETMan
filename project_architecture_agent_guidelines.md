# Project: Custom API Client (Postman Clone)

## Overview
This project is a custom backend service that acts as an API client, similar to Postman. Instead of using high-level HTTP libraries (like `requests` or `httpx`), this service operates by accepting structured API requests via JSON, building raw `curl` commands, and executing them directly at the OS level using asynchronous subprocess spawning. 

The primary goal of this project is deep learning. It is designed to teach low-level backend concepts: process spawning, stream capturing (`stdout`/`stderr`), standard networking, command injection security, and containerization.

## Tech Stack
*   **Framework:** FastAPI (Python)
*   **Validation:** Pydantic
*   **Execution Engine:** Operating System `curl` via Python `asyncio`
*   **Deployment/Infrastructure:** Docker (Containerization)

## Core Architecture & Rules (LLD)

### 1. Data Contracts (Pydantic)
*   **Rule:** Strict schema validation. The frontend will send requests broken down into components: Method, Base URL, Headers (dict), Query Parameters (dict), and Body.
*   **Anti-Pattern to Avoid:** Do NOT use regex to parse URLs. If a full URL is provided, use Python's built-in `urllib.parse`. Query parameters must be handled as structured data to avoid brittle edge cases.

### 2. The Command Builder (Security Boundary)
*   **Rule:** The builder must transform the validated Pydantic model into a **Python List of strings**. 
*   **Anti-Pattern to Avoid:** NEVER use f-strings or string concatenation to build the `curl` command (e.g., `f"curl -X {method} {url}"`). This is a severe Command Injection vulnerability. Always pass arguments as a list: `["curl", "-X", method, url, ...]`.

### 3. The Execution Layer (Concurrency)
*   **Rule:** The system must remain non-blocking. Use `asyncio.create_subprocess_exec` to spawn the `curl` process. 
*   **Rule:** Capture `stdout` (the response body) and `stderr` (the `-v` verbose logs, headers, and connection details) independently.
*   **Anti-Pattern to Avoid:** Do NOT use `subprocess.run()`, `ThreadPoolExecutor`, or `multiprocessing.Pool()`. FastAPI runs on an async event loop; use native async subprocesses to prevent blocking the server. NEVER use `shell=True`.

### 4. Containerization & Deployment
*   **Rule:** The backend must be containerized using Docker. The Dockerfile should start from a base Linux image (like Debian/Ubuntu or a standard python slim image) and explicitly install `curl`.
*   **Anti-Pattern to Avoid:** Do not bundle the frontend and backend into a single container. Keep this API completely decoupled (Microservice architecture) to allow for independent horizontal scaling behind a load balancer in the future.

## Instructions for the AI Coding Agent
When assisting the developer with this project, you must adhere strictly to the following interaction guidelines:

1.  **Explain the "Why":** The developer is prioritizing learning. Do not just dump optimized code. Explain *why* a specific async method is used, *how* the OS handles the child process, or *why* a specific Docker command is necessary.
2.  **No High-Level Shortcuts:** Do not suggest using `requests`, `aiohttp`, or `httpx` for the core execution engine. The entire point of the project is to wrap the OS-level `curl` executable.
3.  **Security First:** Actively look for and warn the developer about command injection vulnerabilities or blocking calls that would freeze the async event loop.
4.  **Step-by-Step:** Build iteratively. Start with the Pydantic schemas, move to the builder, then the async spawner, and finally the Dockerization. Do not write the whole application in a single file/prompt unless explicitly asked.