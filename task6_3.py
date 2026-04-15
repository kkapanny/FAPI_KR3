import os
import secrets
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.openapi.docs import get_redoc_html, get_swagger_ui_html
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials


load_dotenv()
MODE = os.getenv("MODE", "DEV")
DOCS_USER = os.getenv("DOCS_USER", "")
DOCS_PASSWORD = os.getenv("DOCS_PASSWORD", "")

if MODE not in {"DEV", "PROD"}:
    raise RuntimeError("MODE must be DEV or PROD")

app = FastAPI(
    title="KR3 Task 6.3",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)
security = HTTPBasic()

def docs_auth(credentials: HTTPBasicCredentials = Depends(security)) -> None:
    username_ok = secrets.compare_digest(credentials.username, DOCS_USER)
    password_ok = secrets.compare_digest(credentials.password, DOCS_PASSWORD)
    if not (username_ok and password_ok):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized",
            headers={"WWW-Authenticate": "Basic"},
        )

@app.get("/")
def root():
    return {"mode": MODE, "message": "Task 6.3 app is running"}

if MODE == "DEV":
    @app.get("/docs", include_in_schema=False, dependencies=[Depends(docs_auth)])
    def custom_docs():
        return get_swagger_ui_html(openapi_url="/openapi.json", title="Docs")

    @app.get(
        "/openapi.json",
        include_in_schema=False,
        dependencies=[Depends(docs_auth)],
    )
    def custom_openapi():
        return JSONResponse(app.openapi())

    @app.get("/redoc", include_in_schema=False)
    def hidden_redoc():
        return JSONResponse(status_code=404, content={"detail": "Not Found"})

else:
    @app.get("/docs", include_in_schema=False)
    def prod_docs():
        return JSONResponse(status_code=404, content={"detail": "Not Found"})

    @app.get("/openapi.json", include_in_schema=False)
    def prod_openapi():
        return JSONResponse(status_code=404, content={"detail": "Not Found"})

    @app.get("/redoc", include_in_schema=False)
    def prod_redoc():
        return JSONResponse(status_code=404, content={"detail": "Not Found"})