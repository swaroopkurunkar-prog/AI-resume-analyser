from sqlalchemy import Column, Integer, String, Text,ForeignKey
from db import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True) # creates a unique id for each user
    email = Column(String(100), unique=True)
    password = Column(String(100))

class Reports(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True) # creates a unique id for each report
    user_id = Column(Integer, ForeignKey("users.id")) # foreign key to link report to a user
    resume_text = Column(Text) # stores the text of the resume
    result = Column(Text) # stores the result of the resume analysis