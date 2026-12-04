from fastapi import HTTPException, status
from sqlalchemy.orm import Session
import repository
import schemas
import auth

def get_user_by_email(db: Session, email: str):
    return repository.get_user_by_email(db=db, email=email)

def create_user(db: Session, request: schemas.RegisterRequest):
    hashed= auth.hash_password(request.password)
    return repository.create_user(db=db, email=request.email, hashed_password=hashed)

def create_post(db: Session, new_post: schemas.PostRequest, email: str):
    user = repository.get_user_by_email(db=db, email=email)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return repository.create_post(db=db, new_post=new_post, user_id=user.id)

def get_posts_by_user(db: Session, email: str):
    user = repository.get_user_by_email(db=db, email=email)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return repository.get_posts_by_user(db=db, user_id=user.id)

def get_post_by_post_id_with_comments(db: Session, post_id: int):
    post = repository.get_post_by_id_with_comments(db=db, post_id=post_id)
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    return post

def delete_post(db: Session, post_id: int):
    return repository.delete_post(db=db, post_id=post_id)

def create_comment(db: Session, new_comment: schemas.CommentRequest, post_id: int, email: str):
    user = repository.get_user_by_email(db=db, email=email)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    post = repository.get_post_by_id(db=db,post_id=post_id)
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    return repository.create_comment(db=db, new_comment=new_comment, post_id=post.id, user_id=user.id)

def delete_comment(db: Session, post_id: int, comment_id: int, user_id: int):
    return repository.delete_comment(db=db, comment_id=comment_id, post_id=post_id, user_id=user_id)