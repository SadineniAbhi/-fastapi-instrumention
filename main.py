from fastapi import FastAPI, HTTPException
import logging
import aiohttp

# -------------------
# Logging setup
# -------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)

logger = logging.getLogger("http-client-demo")

# -------------------
# FastAPI app
# -------------------
app = FastAPI(title="Hardcoded HTTP Call API")

# Hard-coded URL (example)
TARGET_URL = "https://httpbin.org/get"


@app.get("/call")
async def call_external_service():
    logger.info("Received request to call external service")

    try:
        timeout = aiohttp.ClientTimeout(total=10)

        async with aiohttp.ClientSession(timeout=timeout) as session:
            logger.info("Calling external URL", extra={"url": TARGET_URL})

            async with session.get(TARGET_URL) as response:
                status = response.status
                headers = dict(response.headers)

        logger.info(
            "External call successful",
            extra={"status_code": status},
        )

        return {
            "url": TARGET_URL,
            "status_code": status,
            "content_type": headers.get("Content-Type"),
        }

    except aiohttp.ClientError:
        logger.error("HTTP error while calling external service", exc_info=True)
        raise HTTPException(status_code=502, detail="Upstream service error")

    except Exception:
        logger.error("Unexpected error", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
