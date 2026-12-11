from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from passlib.context import CryptContext
from models import UserCreate, UserResponse
from database import init_db, create_user

app = FastAPI(title="Старт в науку")

# Разрешаем запросы с фронта (иначе браузер заблокирует)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Хеширование паролей
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Инициализация БД при старте
init_db()

@app.post("/register", response_model=UserResponse)
def register(user: UserCreate):
    # Хешируем пароль
    hashed_password = pwd_context.hash(user.password)
    
    # Создаём пользователя
    db_user = create_user(
        first_name=user.first_name,
        last_name=user.last_name,
        middle_name=user.middle_name,
        hashed_password=hashed_password
    )
    
    if not db_user:
        raise HTTPException(status_code=500, detail="Ошибка при создании пользователя")
    
    return UserResponse(
        id=db_user[0],
        first_name=db_user[1],
        last_name=db_user[2],
        middle_name=db_user[3],
        created_at=db_user[4]
    )

@app.get("/health")
def health_check():
    return {"status": "ok"}