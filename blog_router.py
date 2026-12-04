from fastapi import APIRouter, HTTPException, status, Depends, Request
from sqlalchemy.orm import Session
import service, schemas, auth, repository
from database import get_db

router = APIRouter()

@router.get("/posts", status_code= status.HTTP_200_OK)
def read_posts(db: Session = Depends(get_db)):
    return repository.get_all_posts(db=db)

@router.post("/posts", status_code= status.HTTP_201_CREATED)
def create_posts(new_post: schemas.PostRequest, db: Session = Depends(get_db),  email: str = Depends(auth.get_current_user)):
    return service.create_post(db=db, new_post=new_post, email=email)

@router.get("/posts/{post_id}", status_code=status.HTTP_200_OK)
def get_post_by_post_id(post_id: int, db: Session = Depends(get_db)):
    return service.get_post_by_post_id_with_comments(db=db, post_id=post_id)

@router.delete("/posts/{post_id}", status_code= status.HTTP_204_NO_CONTENT)
def delete_post(post_id: int, db: Session = Depends(get_db), email: str = Depends(auth.get_current_user)):
    user =  service.get_user_by_email(db=db, email=email)
    post = repository.get_post_by_id(db=db, post_id=post_id)
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    if post.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your post")
    service.delete_post(db=db, post_id=post_id)

@router.post("/posts/{post_id}/comments", status_code= status.HTTP_201_CREATED)
def create_comments(new_comment: schemas.CommentRequest, post_id: int, db: Session = Depends(get_db),  email: str = Depends(auth.get_current_user)):
    return service.create_comment(db=db, new_comment=new_comment, post_id=post_id, email=email)

@router.delete("/posts/{post_id}/comments/{comment_id}", status_code= status.HTTP_204_NO_CONTENT)
def delete_comment(post_id: int, comment_id: int, db: Session = Depends(get_db), email: str = Depends(auth.get_current_user)):
    user =  service.get_user_by_email(db=db, email=email)
    post = repository.get_post_by_id(db=db, post_id=post_id)
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    comment = repository.get_comment_by_id(db=db, comment_id=comment_id)
    if not comment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found")
    if comment.post_id != post.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found on this post")
    if comment.user_id != user.id:  # ← check COMMENT ownership
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your comment")
    service.delete_comment(db=db, post_id=post.id, comment_id=comment_id, user_id=user.id)