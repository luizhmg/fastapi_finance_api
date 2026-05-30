from fastapi import FastAPI
from app.routes import finance
from app.routes import auth
from app.db import engine, base




base.metadata.create_all(bind=engine)




app = FastAPI()




app.include_router(finance.router)
app.include_router(auth.router)