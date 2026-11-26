from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import Expense
from schemas import ExpenseCreate, ExpenseOut

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Expense Tracker API")


@app.post("/expenses", response_model=ExpenseOut, status_code=201)
def add_expense(data: ExpenseCreate, db: Session = Depends(get_db)):
    expense = Expense(
        name=data.name, category=data.category.lower(), amount=data.amount
    )
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


@app.get("/expenses", response_model=list[ExpenseOut])
def list_expenses(db: Session = Depends(get_db)):
    query = select(Expense).order_by(Expense.created_at.desc())
    return db.scalars(query).all()


@app.get("/expenses/summary")
def summary(db: Session = Depends(get_db)):
    query = select(Expense.category, func.sum(Expense.amount)).group_by(
        Expense.category
    )
    by_category = {cat: float(total) for cat, total in db.execute(query).all()}
    return {"total": sum(by_category.values()), "by_category": by_category}


@app.delete("/expenses/{expense_id}", status_code=204)
def delete_expense(expense_id: int, db: Session = Depends(get_db)):
    expense = db.get(Expense, expense_id)
    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found")
    db.delete(expense)
    db.commit()
