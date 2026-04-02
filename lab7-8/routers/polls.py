from fastapi import APIRouter, status
from typing import List
from datetime import datetime
from database import db
from schemas import QuestionCreate, QuestionResponse

router = APIRouter(prefix="/polls", tags=["Operations on polls"])


@router.get("/questions", response_model=List[QuestionResponse])
def get_questions():
    # Получаем все документы и конвертируем ObjectId в строку, чтобы Pydantic мог их обработать
    questions = list(db.questions.find())
    for q in questions:
        q["_id"] = str(q["_id"])
    return questions


@router.post("/questions", response_model=QuestionResponse, status_code=status.HTTP_201_CREATED)
def create_question(question_data: QuestionCreate):
    # Преобразуем Pydantic модель в словарь
    question_dict = question_data.model_dump()
    question_dict["pub_date"] = datetime.utcnow()

    # Вставляем в БД
    result = db.questions.insert_one(question_dict)

    # Добавляем сгенерированный _id в словарь перед возвратом
    question_dict["_id"] = str(result.inserted_id)
    return question_dict