from sqlalchemy.orm import Session
import models
import schemas

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()


def create_user(db: Session, email: str, hashed_password: str):
    user =  models.User(email= email, hashed_password= hashed_password)
    db.add(user)
    db.commit()

def create_post(db: Session, new_post: schemas.PostRequest, user_id: int):
    post = models.Post(title= new_post.title, content= new_post.content, user_id= user_id)
    db.add(post)
    db.commit()
    db.refresh(post)
    return post

def get_posts_by_user(db: Session, user_id: int):
    posts= db.query(models.Post).filter(models.Post.user_id == user_id).all()
    return posts

def get_all_posts(db: Session):
    return db.query(models.Post).all()

def get_post_by_id(db: Session, post_id: int):
    post= db.query(models.Post).filter(models.Post.id == post_id).first()
    return post

def get_post_by_id_with_comments(db: Session, post_id: int):
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if not post:
        return None
    comments = db.query(models.Comment).filter(models.Comment.post_id == post_id).all()
    return {
        "id": post.id,
        "title": post.title,
        "content": post.content,
        "user_id": post.user_id,
        "comments": [{"id": c.id, "comment": c.comment, "user_id": c.user_id} for c in comments]
    }

def delete_post(db: Session, post_id: int):
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    db.delete(post)
    db.commit()

def create_comment(db: Session, new_comment: schemas.CommentRequest, post_id: int, user_id: int):
    comment = models.Comment(comment= new_comment.comment, post_id= post_id, user_id= user_id) 
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment

def get_comment_by_id(db: Session, comment_id: int):
    return db.query(models.Comment).filter(models.Comment.id == comment_id).first()

def delete_comment(db: Session, comment_id: int, post_id: int, user_id: int):
    comment = db.query(models.Comment).filter(models.Comment.id == comment_id, models.Comment.user_id == user_id, models.Comment.post_id == post_id).first()
    if comment:
        db.delete(comment)
        db.commit()