from extensions import db
from uuid import uuid4
from datetime import datetime



class User(db.Model):
    __tablename__='users'
    id= db.Column(db.String(), primary_key= True, default=lambda:str(uuid4()))
    username= db.Column(db.String(),unique= True, nullable=False)
    password= db.Column(db.Integer(), nullable= False)
    role= db.Column(db.String(), default= 'student')

    def __repr__(self):
        return f"<User{self.username}>"
    
class Notification(db.Model):
    __tablename__='notifications'
    id= db.Column(db.String(), primary_key= True, default=lambda:str(uuid4()))
    user_id= db.Column(db.String(), nullable=False)
    message= db.Column(db.Text(), nullable= False)
    is_read= db.Column(db.Boolean(), default= False)
    created_at= db.Column(db.DateTime(), server_default=db.func.now())

    def __init__(self,user_id, message):
        self.user_id= user_id
        self.message= message

    
class Course(db.Model):
    __tablename__="courses"

    id= db.Column(db.String(), primary_key= True, default=lambda:str(uuid4()))
    title=db.Column(db.String(255), nullable= False)
    description= db.Column(db.Text, nullable= True)
    instructor_id=db.Column(db.String(), nullable=False)
    created_at= db.Column(db.DateTime)

    def to_dict(self):
        return{
            "title": self.title,
            "description": self.description,
            "instructor_id": self.instructor_id,
            "created_at": self.created_at
        }

class Enrollment(db.Model):
    __tablename__="enrollments"

    id= db.Column(db.Integer, primary_key= True)
    student_id= db.Column(db.String(), db.ForeignKey('users.id'), nullable=False)
    course_id= db.Column(db.String(), db.ForeignKey('courses.id'), nullable=False)
    created_at= db.Column(db.DateTime)

    __table_args__=(db.UniqueConstraint(
        'student_id', 'course_id'),)
    

    def to_dict(self):
        return{
            "id": self.id,
            "student_id": self.student_id,
            "course_id" : self.course_id,
            "created_at": self.created_at
        }


    
    
class Assignment(db.Model):
    __tablename__="assignments"

    id= db.Column(db.Integer, primary_key= True)
    title=db.Column(db.String(255), nullable= False)
    description= db.Column(db.Text, nullable= True)
    instructor_id=db.Column(db.String(), db.ForeignKey('users.id'), nullable=False)
    course_id=db.Column(db.String(), db.ForeignKey('courses.id'), nullable=False)
    created_at= db.Column(db.DateTime)

    def to_dict(self):
        return{
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "instructor_id": self.instructor_id,
            "course_id": self.course_id,
            "created_at": self.created_at
        }

class Submission(db.Model):
    __tablename__="submissions"

    id= db.Column(db.String(), primary_key= True, default=lambda:str(uuid4()))
    assignment_id= db.Column(db.String(), db.ForeignKey('assignments.id'), nullable= False)
    student_id= db.Column(db.String(), db.ForeignKey('users.id'), nullable= False)
    content=db.Column(db.Text)
    grade= db.Column(db.Integer)
    submitted_at=(db.DateTime)

class AccessToken(db.Model):
    __tablename__="access_tokens"
    id=db.Column(db.String(), primary_key=True, default=lambda:str(uuid4()))
    user_id= db.Column(db.String(), nullable=False)
    token= db.Column(db.Text(), nullable=False)
    created_at=db.Column(db.DateTime)

    def __init__(self,user_id, token):
        self.user_id= user_id
        self.token= token


    
class RefreshToken(db.Model):
    __tablename__="refresh_tokens"
    id=db.Column(db.String(), primary_key=True, default=lambda:str(uuid4()))
    user_id= db.Column(db.String(), nullable=False)
    token= db.Column(db.Text(), nullable=False)
    created_at=db.Column(db.DateTime)

    def __init__(self,user_id, token):
        self.user_id= user_id
        self.token= token

class TokenBlocklist(db.Model):
    __tablename__= "token_blocklist"

    id=db.Column(db.Integer, primary_key=True)
    jti=db.Column(db.String(), nullable=False, index=True)
    created_at=db.Column(db.DateTime)