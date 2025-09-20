from fastapi import APIRouter
from schemas import UserCreate, UserResponse, UserUpdate
from service import (
    create_user as svc_create_user,
    get_user as svc_get_user,
    list_users as svc_list_users,
    update_user as svc_update_user,
    delete_user as svc_delete_user,
    clear_users as svc_clear_users,
)
from database import SessionLocal

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/", response_model=list[UserResponse])
def get_all_users():
    db = SessionLocal()
    try:
        return svc_list_users(db)
    finally:
        db.close()


@router.post("/", response_model=UserResponse, status_code=201)
def create_new_user(payload: UserCreate):
    db = SessionLocal()
    try:
        return svc_create_user(db, payload)
    finally:
        db.close()


@router.get("/{user_id}", response_model=UserResponse)
def get_user_by_id(user_id: int):
    db = SessionLocal()
    try:
        return svc_get_user(db, user_id)
    finally:
        db.close()


@router.put("/{user_id}", response_model=UserResponse)
def update_user_by_id(user_id: int, payload: UserUpdate):
    db = SessionLocal()
    try:
        return svc_update_user(db, user_id, payload)
    finally:
        db.close()


@router.delete("/{user_id}", status_code=204)
def delete_user_by_id(user_id: int):
    db = SessionLocal()
    try:
        svc_delete_user(db, user_id)
    finally:
        db.close()
    return


@router.delete("/", status_code=204)
def delete_all_users():
    db = SessionLocal()
    try:
        svc_clear_users(db)
    finally:
        db.close()
    return
