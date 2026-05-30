from fastapi import APIRouter, HTTPException, Depends
from jose import jwt, JWTError
from passlib.context import CryptContext
from datetime import datetime, timedelta
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from app.models import Users
from app.schemas import Login
from sqlalchemy.orm import Session
from app.db import Sessionlocal




SECRET_KEY = "secretkey"
ALGORITHM = "HS256"
TOKEN_TIME = 30




router = APIRouter()




oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/Login")# Isso extrai o token do header




pwd_context = CryptContext(schemes=["bcrypt"], deprecated= "auto")# Serve para validar ou criptografar a dados




def db_connect():

    db = Sessionlocal()

    try:
        yield db

    finally:
        db.close()



"""Essa função recebe os dados do usuario e os decodifica"""
def create_token(user_data: dict):
    
    to_encode = user_data.copy()# copia dos dados do usuario
    expire_time = datetime.utcnow() + timedelta(minutes= TOKEN_TIME)

    to_encode.update({"exp": expire_time})#adicionando tempo de expiração do token nos dados do usuario

    encoded_data_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)#decodificando dados do usuario


    return encoded_data_jwt




def hash_password(password: str):

    password_hashed = pwd_context.hash(password[:72])#Transforma a senha em um hash("uma cadeia de caracteres indecifravel")

    return password_hashed




def verify_password(plain, hashed):

    return pwd_context.verify(plain, hashed)




def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(db_connect)):

    try:
        user_data = jwt.decode(token, SECRET_KEY, algorithms=ALGORITHM)
        
        id_user = user_data.get("sub")
        
        if id_user is None:
            raise HTTPException(status_code=401, detail="Invalid Token")
        
        user_verified = db.query(Users).filter(Users.id == id_user).first()

        return user_verified
    
    except JWTError:

        raise HTTPException(status_code=401, detail="Invalid Token")




@router.post("/create_user")
def create_user(user_data: Login, db: Session = Depends(db_connect)):

    user_exists = db.query(Users).filter(Users.email == user_data.email).first()

    if user_exists:
        raise HTTPException(status_code=400, detail="User already exists!")
    
    add_new_user = Users(name = user_data.name,
                         email = user_data.email,
                         password = hash_password(user_data.password))
    
    db.add(add_new_user)
    db.commit()
    db.refresh(add_new_user)

    return {"message":"user created"}




@router.post("/Login")
def Login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(db_connect)):

    email = form_data.username
    password = form_data.password

    user_exist = db.query(Users).filter(Users.email == email).first()
    
    if not user_exist:

        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if not verify_password(password, user_exist.password):
    
        raise HTTPException(status_code=400, detail="Invalid credentials!")
    
    access_token = create_token(user_data={"sub": str(user_exist.id)})
    
    return {"access_token": access_token,
            "token_type": "bearer"}