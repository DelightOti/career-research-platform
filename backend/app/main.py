from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Career Research API is running!"}