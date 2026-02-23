import uvicorn
from fastapi import FastAPI
from app.train.router import router as train_router
from app.auth.router import router as auth_router

app = FastAPI()


@app.get('/')
async def check_app():
    return {'It is good': 'Всё хорошо'}

app.include_router(train_router)
app.include_router(auth_router)

if __name__ == '__main__':
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )