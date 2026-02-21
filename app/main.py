import uvicorn
from fastapi import FastAPI


app = FastAPI()


@app.get('/')
async def check_app():
    return {'It is good': 'Всё хорошо'}


if __name__ == '__main__':
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )