from fastapi import FastAPI
import models
from database import engine
from routes import transactions
from routes import auth

app = FastAPI()

models.Base.metadata.create_all(bind=engine)

app.include_router(transactions.router)
app.include_router(auth.router)

@app.get("/")
def home():
    return {"message": "API working 🚀"}