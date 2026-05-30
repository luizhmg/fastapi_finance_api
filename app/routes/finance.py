from fastapi import APIRouter, Depends, HTTPException
from app.schemas import earning as earning_schema, outgoing as outgoing_schema
from app.schemas import earningresponse
from app.models import Earnings as earnings_model
from app.models import Outgoing as outgoings_model
from app.models import Users as user_model
from app.routes.auth import get_current_user
from sqlalchemy.orm import Session
from app.db import Sessionlocal
from datetime import date



router = APIRouter()




def db_connect():

    db = Sessionlocal()

    try:
        yield db

    finally:
        db.close()




def balance_calc(earning_list: list, debt_list: list):

    total_earning = 0
    total_debt = 0

    for earnig in earning_list:
        total_earning += earnig[1]

    for debt in debt_list:

        total_debt += debt[1]

    result_finance_calc = total_earning - total_debt


    return {"Total earnings": total_earning,
            "Total debts": total_debt,
            "balance": result_finance_calc}




@router.get("/get_earnings")
def get_finances(db: Session = Depends(db_connect), user: user_model  = Depends(get_current_user)):
    
    db_consult = db.query(earnings_model).filter(earnings_model.id_owner == user.id).all()

    if not db_consult:
        raise HTTPException(status_code=404, detail="Information not found!")

    return db_consult




@router.get("/get_only_earning/{id_earning}")
def get_only_earning(id_earning: int, db: Session = Depends(db_connect), user: user_model = Depends(get_current_user)):

    db_consult = db.query(earnings_model).filter(earnings_model.id == id_earning, earnings_model.id_owner == user.id)


    return db_consult




@router.post("/post_earning")
def create_earning(earning: earning_schema, db: Session = Depends(db_connect),  user: user_model = Depends(get_current_user)):

    db_add_earning = earnings_model(name = earning.name,
                                    value = earning.value,
                                    data = date.today(),
                                    id_owner = user.id)


    db.add(db_add_earning)
    db.commit()
    db.refresh(db_add_earning)


    return db_add_earning




@router.put("/update_earnings/{id_earning}")
def update_earnings(new_earning: earning_schema, id_earning: int, db: Session = Depends(db_connect), user: user_model = Depends(get_current_user)):

    db_consult = db.query(earnings_model).filter(earnings_model.id == id_earning).first()


    if not db_consult:

        raise HTTPException(status_code=404,  detail="earning not found")
    

    db_consult.name = new_earning.name
    db_consult.value = new_earning.value


    db.commit()
    db.refresh(db_consult)


    return db_consult




@router.delete("/delete_earning/{id_earning}")
def delete_earning(id_earning:int, db: Session = Depends(db_connect), user: user_model = Depends(get_current_user)):

    db_consult = db.query(earnings_model).filter(earnings_model.id == id_earning).first()


    if not db_consult:
        raise HTTPException(status_code=404, detail="earning not found")


    db.delete(db_consult)
    db.commit()


    return {"message": "earning deleted"}


#Outgoing endpoints:


@router.get("/get_outgoing")
def get_outigoing(db: Session = Depends(db_connect), user: user_model = Depends(get_current_user)):

    db_consult = db.query(outgoings_model).filter(outgoings_model.id_owner == user.id).all()


    return db_consult




@router.get("/get_only_outgoing/{id_outgoing}")
def get_only_outgoing(id_outgoing: int, db: Session = Depends(db_connect), user: user_model = Depends(get_current_user)):

    db_consult = db.query(outgoings_model).filter(outgoings_model.id == id_outgoing,
                                                   outgoings_model.id_owner == user.id).first()


    return db_consult




@router.post("/post_outgoing")
def create_outgoing(outgoing: outgoing_schema, db: Session = Depends(db_connect), user: user_model = Depends(get_current_user)):

    db_add_outgoing = outgoings_model(name = outgoing.name,
                                     value = outgoing.value,
                                     category = outgoing.category,
                                     data = date.today(),
                                     id_owner = user.id)
   

    db.add(db_add_outgoing)
    db.commit()
    db.refresh(db_add_outgoing)


    return db_add_outgoing




@router.put("/update_outgoing/{id_outgoing}")
def update_outgoing(id_outgoing: int, new_outgoing: outgoing_schema, db: Session = Depends(db_connect),  user: user_model = Depends(get_current_user)):

    db_consult = db.query(outgoings_model).filter(outgoings_model.id == id_outgoing,
                                                  outgoings_model.id_owner == user.id).first()

    if not db_consult:

        raise HTTPException(status_code=404, detail="outgoing not found")

    db_consult.name = new_outgoing.name
    db_consult.value = new_outgoing.value

    db.commit()
    db.refresh(db_consult) 


    return db_consult




@router.delete("/delete_outgoing/{id_outgoing}")
def delete_outgoing(id_outgoing: int, db: Session = Depends(db_connect), user: user_model = Depends(get_current_user)):

    db_consult = db.query(outgoings_model).filter(outgoings_model.id == id_outgoing,
                                                  outgoings_model.id_owner == user.id).first()

    if not db_consult:

        raise HTTPException(status_code=404, detail="outgoing not found")
    
    db.delete(db_consult)
    db.commit()


    return {"message": "outgoing deleted"}




@router.get("/finance_calc")
def finance_calc(user: user_model = Depends(get_current_user),  db: Session = Depends(db_connect)):

    user_earnings = db.query(earnings_model.name, earnings_model.value).filter(earnings_model.id_owner == user.id).all()
    user_debts = db.query(outgoings_model.name, outgoings_model.value).filter(outgoings_model.id_owner == user.id).all()

    balance = balance_calc(earning_list=user_earnings, debt_list=user_debts)

    return balance