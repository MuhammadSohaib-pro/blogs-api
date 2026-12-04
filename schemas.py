from pydantic import BaseModel, Field

class RegisterRequest(BaseModel):
    email: str = Field(min_length= 5, max_length= 100)
    password: str = Field(min_length= 6, max_length= 100)


class LoginRequest(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str

class PostRequest(BaseModel):
    title: str = Field(min_length= 1, max_length= 100, description="Post Title")
    content: str = Field(min_length= 1, max_length= 1000, description="Post Content")

class CommentRequest(BaseModel):
    comment: str = Field(min_length= 1, max_length= 1000, description="Post Comment")