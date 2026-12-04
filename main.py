from fastapi import FastAPI, Request
import models, user_router, blog_router
from database import engine
import time

app = FastAPI()

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    duration = (time.time() - start_time ) * 1000
    print(f"[Method: {request.method}] - [Url Path: {request.url.path}] - [Status Code: {response.status_code}] - [Duration: ( {duration:.2f} ms ) ]")
    return response

models.Base.metadata.create_all(bind=engine)

app.include_router(user_router.router)
app.include_router(blog_router.router)