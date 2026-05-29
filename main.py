from genericpath import exists
from fastapi import FastAPI
from sqlalchemy import text
# import ollama
from database import SessionLocal
# from ai import generate_sql
# from ai import generate_human_response
# from task import department_automation_sync, sync_tables
from fastapi import FastAPI, Depends, HTTPException,WebSocketException,status
from sqlalchemy.orm import Session
import models, schemas, utils
from schemas import UserCreate,UserUpdate,EmployeeBase
from database import engine, SessionLocal
from models import User1,User2,UserHistory,Employee,Hr,Sales
import threading
import time
# from task import heavy_task
from datetime import datetime, timezone as UTC
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from fastapi import FastAPI
# from openai import OpenAI
import pyodbc
models.Base.metadata.create_all(bind=engine)
app = FastAPI()

scheduler = BackgroundScheduler(
    job_defaults={"max_instances": 2, "coalesce": False}
)




# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/")
def get_data(db: Session = Depends(get_db)):
    try:
            result=db.query(User1).all()
            return {"data":result,"status":status.HTTP_200_OK}
    except HTTPException as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.put("/update/{user_name}/")
def update_data(user_name: str, user: UserUpdate, db: Session = Depends(get_db)):

    try:
        db_user = db.query(User1).filter(User1.name == user_name).first()

        if not db_user:
            raise HTTPException(status_code=404, detail="User not found")

        # Step 1: get only provided fields
        update_data = user.dict(exclude_unset=True)

        # Step 2: update DB object
        for key, value in update_data.items():
            setattr(db_user, key, value)

        db.commit()
        db.refresh(db_user)

        # Step 3: build FULL merged response (old + new)
        full_data = {
            "name": db_user.name,
            "email": db_user.email,
            "phonenumber": db_user.phonenumber,
            "city": db_user.city,
            "state": db_user.state
        }

        return {
            "message": "Data Updated Successfully",
            "data": full_data,
            "status": 200
        }

    except HTTPException as e:
        raise e
    


@app.post("/insert")
def insert_data(user:UserCreate, db: Session = Depends(get_db)):
    try:
        db_user = User1(name=user.name, email=user.email,phonenumber=user.phonenumber,city=user.city,state=user.state)
        if db_user.name is exists and db_user.email is exists:
            return{
                "message":"User Already Exist",
                # "data":db_user,
                "status":status.HTTP_400_BAD_REQUEST
            }
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return {"message": "Data Inserted Successfully","data":db_user,"status":status.HTTP_201_CREATED}
    except HTTPException as e:
        raise HTTPException(status_code=404, detail=str(e))

# here the mainh table source

@app.get("/alldata")
def get_all(db:Session=Depends(get_db)):
    try:
        result=db.query(User2).all()
        return {"data":result,"status":status.HTTP_200_OK}
    except HTTPException as e:
        raise HTTPException(status_code=404, detail=str(e))

def sync_tables():
    db = SessionLocal()

    try:
        print("SYNC RUNNING 🚀")

        table1_rows = db.query(User1).all()

        for row1 in table1_rows:

            # Match by ID
            row2 = db.query(User2).filter(
                User2.id == row1.id
            ).first()

            # =========================
            # INSERT CASE
            # =========================
            if not row2:

                new_user = User2(
                    id=row1.id,
                    name=row1.name if row1.name else "",
                    email=row1.email if row1.email else "",
                    phonenumber=row1.phonenumber if row1.phonenumber else "",
                    city=row1.city if row1.city else "",
                    state=row1.state if row1.state else ""
                )

                db.add(new_user)

                 
                save_history(db, row1, "INSERT")

                continue

            
            updated = False

            for col in ["name", "email", "phonenumber", "city", "state"]:

                val1 = getattr(row1, col)
                val2 = getattr(row2, col)

                val1 = val1 if val1 else ""
                val2 = val2 if val2 else ""

                if val1 != val2:
                    setattr(row2, col, val1)

                     
                    updated = True

          
            if updated:
                save_history(db, row1, "UPDATE")

        db.commit()

    except Exception as e:
        db.rollback()
        print("SYNC ERROR:", e)

    finally:
        db.close()

# def sync_tables():
    db = SessionLocal()

    try:
        table1_rows = db.query(User1).all()

        for row1 in table1_rows:

            # STEP 1: check user exists in table2
            row2 = db.query(User2).filter(
                User2.id == row1.id
            ).first()

            if not row2:
                continue  # skip if not exists in table2

            updated = False

            # STEP 2: compare + update only differences
            if row1.name != row2.name:
                row2.name = row1.name
                updated = True

            if row1.email != row2.email:
                row2.email = row1.email
                updated = True

            if row1.city != row2.city:
                row2.city = row1.city
                updated = True

            if row1.state != row2.state:
                row2.state = row1.state
                updated = True

            # STEP 3: commit only if changes
            if updated:
                db.add(row2)

        db.commit()

    except Exception as e:
        db.rollback()
        print("Scheduler Error:", e)

    finally:
        db.close()


def save_history(db, row_data, action):

    history = UserHistory(
        user_id=row_data.id,
        name=row_data.name,
        email=row_data.email,
        phonenumber=row_data.phonenumber,
        city=row_data.city,
        state=row_data.state,
        action=action
    )

    db.add(history)

@app.get("/history")
def get_history(db: Session = Depends(get_db)):

    try:
        history_data = db.query(UserHistory).all()

        return {
            "message": "History fetched successfully",
            "count": len(history_data),
            "data": history_data
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
    


# --------------------------------------------------------------------------------------------------------------------------------------------------------


@app.get("/employsall")
def get_data(db: Session = Depends(get_db)):
    try:
            result=db.query(Employee).all()
            return {"data":result,"status":status.HTTP_200_OK}
    except HTTPException as e:
        raise HTTPException(status_code=404, detail=str(e))



@app.post("/insertemployees")
def insert_data(user:EmployeeBase, db: Session = Depends(get_db)):
    try:
        db_user = Employee(name=user.name, email=user.email,phone_number=user.phone_number,department=user.department,city=user.city,state=user.state)
        if db_user.name is exists and db_user.email is exists:
            return{
                "message":"User Already Exist",
                # "data":db_user,
                "status":status.HTTP_400_BAD_REQUEST
            }
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return {"message": "Data Inserted Successfully","data":db_user,"status":status.HTTP_201_CREATED}
    except HTTPException as e:
        raise HTTPException(status_code=404, detail=str(e))
    
def department_automation_sync():

    db = SessionLocal()   # 👈 IMPORTANT FIX

    try:
        print("AUTOMATION RUNNING 🚀")

        source_users = db.query(Employee).all()

        for user in source_users:

            dept = (user.department or "").lower()

            # ================= HR =================
            if dept == "hr":

                hr_exists = db.query(Hr).filter(
                    Hr.employee_id == user.id
                ).first()

                if not hr_exists:
                    db.add(Hr(
                        employee_id=user.id,
                        check_in_time=datetime.utcnow(),
                        status="Present",
                        date=datetime.utcnow()
                    ))

            # ================= DEFAULT =================
            else:

                emp_exists = db.query(Sales).filter(
                    Sales.id == user.id
                ).first()

                if not emp_exists:
                     db.add(Sales(
                        employee_id=user.id,          # 👈 REQUIRED LINK
                        check_in_time=datetime.utcnow(),
                        status="Present",            # or your logic
                        date=datetime.utcnow()
                    ))

        db.commit()

    except Exception as e:
        db.rollback()
        print("AUTOMATION ERROR:", e)

    finally:
        db.close()

        
@app.on_event("startup")
def start_scheduler():
    try:

        scheduler.add_job(
            sync_tables,
            "interval",
            seconds=10,
            id="sync_job",
            replace_existing=True
        )

        scheduler.add_job(
            department_automation_sync,
            "interval",
            seconds=10,
            id="dept_job",
            replace_existing=True
        )

        if not scheduler.running:
            scheduler.start()

        print("Scheduler Started 🚀")

    except Exception as e:
        print("Scheduler Start Error:", e)

@app.on_event("shutdown")
def stop_scheduler():
    scheduler.shutdown()


# MANUAL TRIGGER (optional testing)
# @app.get("/run-hr-automation")
# def run_hr():
#     task = department_automation_sync.delay()
#     return {"task_id": task.id}


# @app.get("/run-sync")
# def run_sync():
#     task = sync_tables.delay()
#     return {"task_id": task.id}


@app.get("/hr")
def get_data(db: Session = Depends(get_db)):
    try:
            result=db.query(Hr).all()
            return {"data":result,"status":status.HTTP_200_OK}
    except HTTPException as e:
        raise HTTPException(status_code=404, detail=str(e))



# @app.get("/chat")
# def chat(question: str):

    db = SessionLocal()

    try:

        # AI generates SQL
        sql_query = generate_sql(question)

        # Safety Check
        if not sql_query.lower().startswith("select"):
            return {
                "error": "Only SELECT queries allowed"
            }

        # Execute Query
        result = db.execute(text(sql_query))

        rows = result.fetchall()

        # Convert rows into list
        data = []

        for row in rows:
            data.append(dict(row._mapping))

        # Human readable response
        answer = generate_human_response(
            question,
            data
        )

        return {
            "question": question,
            "sql_query": sql_query,
            "data": data,
            "answer": answer
        }

    except Exception as e:

        return {
            "error": str(e)
        }

    finally:
        db.close()