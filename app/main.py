import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from passlib.context import CryptContext

from models import UserCreate, UserResponse, Event, EventResponse
from database import init_db, create_user, get_all_events
from admin import router as admin_router

app = FastAPI(title="Старт в науку API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

init_db()

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/register", response_model=UserResponse)
def register(user: UserCreate):
    hashed_password = pwd_context.hash(user.password)
    db_user = create_user(user.first_name, user.last_name, user.middle_name, hashed_password)
    if not db_user:
        raise HTTPException(status_code=500, detail="Ошибка при создании пользователя")
    return UserResponse(
        id=db_user[0],
        first_name=db_user[1],
        last_name=db_user[2],
        middle_name=db_user[3],
        created_at=db_user[4]
    )

@app.get("/api/events", response_model=EventResponse)
def get_events():
    events_data = get_all_events()
    events = [
        Event(
            id=e[0],
            title=e[1],
            description=e[2],
            date_start=e[3],
            date_end=e[4],
            location=e[5],
            category=e[6]
        )
        for e in events_data
    ]
    return EventResponse(events=events)

app.include_router(admin_router)