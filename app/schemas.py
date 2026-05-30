from pydantic import BaseModel, Field





class create_user(BaseModel):
    name: str
    email: str
    password: str = Field(min_length=6, max_length=72)




class Login(BaseModel):
    name: str
    email: str
    password: str = Field(min_length=6, max_length=70)




class earning(BaseModel):
    name: str
    value: int




class outgoing(BaseModel):
    name: str
    value:int
    category: str




class earningresponse(BaseModel):
    name: str
    value: int
