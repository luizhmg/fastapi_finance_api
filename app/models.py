from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Date
from app.db import base



class Users(base):
    __tablename__= "Users"

    id = Column(Integer, primary_key=True, index=True)
    name =  Column(String)
    email = Column(String, unique=True, index=True)
    password = Column(String)




class Earnings(base):
    __tablename__ = "Earnings"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    value = Column(Integer)
    data = Column(Date)

    id_owner = Column(Integer, ForeignKey("Users.id"))




class Outgoing(base):
    __tablename__ = "Outgoing"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    value = Column(Integer)
    category = Column(String)
    data = Column(Date)

    id_owner = Column(Integer, ForeignKey("Users.id"))



