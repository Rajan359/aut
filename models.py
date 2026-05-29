from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey,BigInteger,DateTime
from sqlalchemy.sql import func
from database import Base
# from sqlalchemy import Column, Integer, String, BigInteger, DateTime
from datetime import datetime
from sqlalchemy.orm import relationship

    
class User1(Base):
    __tablename__ = "temps_table1"

    id = Column(Integer, primary_key=True, index=True,autoincrement=True)
    name = Column(String(255), nullable=False)   
    email = Column(String(255), unique=True, nullable=False)
    phonenumber=Column(BigInteger,nullable=False)
    city=Column(String(255),nullable=False)
    state=Column(String(255),nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

class User2(Base):
    __tablename__ = "temps_table2"

    id = Column(Integer, primary_key=True, index=True,autoincrement=True)
    name = Column(String(255), nullable=False)   
    email = Column(String(255), unique=True, nullable=False)
    phonenumber=Column(BigInteger,nullable=False)
    city=Column(String(255),nullable=False)
    state=Column(String(255),nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Updated Time
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime

class UserHistory(Base):
    __tablename__ = "user_history"

    history_id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer)
    name = Column(String(255))
    email = Column(String(255))
    phonenumber = Column(String(50))
    city = Column(String(255))
    state = Column(String(255))

    # action column
    action = Column(String(50))

    created_at = Column(DateTime, default=datetime.utcnow)



class Employee(Base):
    __tablename__ = "allemployees"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    name = Column(String(255), nullable=False)

    email = Column(String(255), unique=True, nullable=False)

    phone_number = Column(String(20), nullable=False)

    department = Column(String(100), nullable=False)

    city = Column(String(100), nullable=True)

    state = Column(String(100), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
 

class Hr(Base):
    __tablename__ = "hr"

    id = Column(Integer, primary_key=True)

    employee_id = Column(Integer, ForeignKey("allemployees.id"))

    check_in_time = Column(DateTime)
    status = Column(String(20))  
    # Present / Absent / Late

    date = Column(DateTime, default=datetime.utcnow)

    employee = relationship("Employee")


class Sales(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True)

    employee_id = Column(Integer, ForeignKey("allemployees.id"))

    check_in_time = Column(DateTime)
    status = Column(String(20))  
    # Present / Absent / Late

    date = Column(DateTime, default=datetime.utcnow)

    employee = relationship("Employee")