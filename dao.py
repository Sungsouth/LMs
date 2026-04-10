from models import User
from models import Assignment
from models import Submission
from models import Course
from models import Notification
from models import Enrollment
from models import RefreshToken
from models import AccessToken
from models import TokenBlocklist
from werkzeug.security import generate_password_hash, check_password_hash
from models import db

class Dashboarddao:
    @staticmethod
    def get_by_student_dashboard(student_id):
        enrollments=Enrollment.query.filter_by(student_id=student_id).all()
        
        total_courses= len(enrollments)

        course_ids= (en.course_id for en in enrollments)

        courses=Course.query.filter(Course.id.in_(course_ids)).all()
        return {"total_courses": total_courses, 
                "courses":[
                    {
                        'id':course.id,
                        "title":course.title  
                    } for course in courses
                ]
            }
    
    @staticmethod
    def get_all_my_enrolled_courses(student_id):
        return Enrollment.query.filter_by(student_id).all()
    
    @staticmethod
    def get_all_my_created_courses(instructor_id):
        return Course.query.filter_by(instructor_id)



    @staticmethod
    def get_by_instructor_dashboard(user_id):
        courses=Course.query.filter_by(instructor_id=user_id).all()
        
        total_courses= len(courses)

        course_ids= [course.id for course in courses]

        total_students=Enrollment.query.filter(Enrollment.course_id.in_(course_ids)).count()
        return{"total_courses":total_courses,
               "total_students": total_students,
               "courses":[
                   {
                       "id":course.id,
                       "title":course.title
                   } for course in courses
               ]
               }


class Userdao:
    @staticmethod
    def create_user(username, password, role):
        hashed_password= generate_password_hash(password)
        user=User(username=username, password=hashed_password, role=role)
        db.session.add(user)
        db.session.commit()
        return user
    
    def delete(self):
        db.session.delete(self)
        db.session.commit()
    
    @staticmethod
    def check_password(hashed_password, password):
        return check_password_hash(hashed_password,password)
    
    
    def get_user_by_username( username):
        return User.query.filter_by(username=username).first()
    
    def get_user_by_id(user_id):
        return User.query.get(user_id)
    
    
class AcessTokendao:
    @staticmethod
    def create_tokens(user_id,token):
        access_token=AccessToken(user_id=user_id, token=token)
        db.session.add(access_token)
        db.session.commit()
        return access_token
    
    @staticmethod
    def get_by_token(token):
        return AccessToken.query.filter_by(token=token).first()
    
    @staticmethod
    def get_by_user(user_id):
        return AccessToken.query.filter_by(user_id=user_id).all()
    

class RefreshTokendao:
    @staticmethod
    def create_tokens(user_id, token):
        refresh_token=RefreshToken(user_id=user_id, token=token)
        db.session.add(refresh_token)
        db.session.commit()
        return refresh_token
    
    @staticmethod
    def get_by_token(token):
        return RefreshToken.query.filter_by(token=token).first()
    
    @staticmethod
    def get_by_user(user_id):
        return RefreshToken.query.filter_by(user_id=user_id).all()
   
class Coursedao:
    @staticmethod
    def create_course(title,description, instructor_id):
        course= Course(
            title=title, 
            description=description,
            instructor_id=instructor_id)
        db.session.add(course)
        db.session.commit()
        return course
    
    @staticmethod
    def get_all_courses():
        return Course.query.all()
    
    
    
    @staticmethod
    def get_course_by_id(course_id):
        return Course.query.get(course_id)
    
    @staticmethod
    def get_course_by_instructor(user_id):
        return Course.query.filter_by(instructor_id=user_id).all()
    
class Enrollmentdao:
    @staticmethod
    def enroll_student(student_id,course_id):
        existing= Enrollment.query.filter_by(student_id=student_id,course_id=course_id).first()

        if existing: 
            return None
        enrollment=Enrollment(student_id=student_id,course_id=course_id)
        db.session.add(enrollment)
        db.session.commit()
        return enrollment
    
    @staticmethod
    def get_student_courses(student_id):
        return Enrollment.query.filter_by(student_id=student_id).all()

class Assignmentdao:
    @staticmethod
    def create_assignment(title, description, user_id):
        assignment= Assignment(title=title, description=description, user_id=user_id)
        db.session.add(assignment)
        db.session.commit()
        return assignment
    
    @staticmethod
    def get_all_assignments(user_id):
        return Assignment.query.filter_by(user_id=user_id).all()
    
    @staticmethod
    def get_assignment_id(assignment_id):
        return Assignment.query.get(assignment_id)
    
    @staticmethod
    def delete_assignment(assignment):
        db.session.delete(assignment)
        db.session.commit()

class Submissiondao:
    @staticmethod
    def submit_assignment(content,student_id, assignment_id):
        submission= Submission(content=content, student_id=student_id, assignment_id=assignment_id)
        return submission


    @staticmethod
    def get_submission_by_id(submission_id):
        return Submissiondao.query.get(submission_id)
    
    @staticmethod
    def update_grade(submission_id,grade):
        submission=Submissiondao.query.get(submission_id)

        if not submission:
            return None
        
        submission.grade=grade
        db.sesion.commit()
        return submission
    
    @staticmethod
    def assign_grade(submission_id, grade):
        submission=Submissiondao.update_grade(submission_id,grade)

        if not submission:
            return {"msg": "Submission not found"},404
        return {"msg": "Grade updated successfully", "submission_id": submission.id, "grade":submission.grade}, 200
    
class Notificationdao:
    @staticmethod
    def create_notification(user_id, message):
        notification= Notification(user_id=user_id, message=message)
        db.session.add(notification)
        db.session.commit()
        return notification
    
    @staticmethod
    def get_user_notifications(user_id):
        return Notification.query.filter_by(user_id=user_id)\
            .order_by(Notification.created_at.desc()).all()
    
    @staticmethod
    def mark_as_read(notification_id, user_id):
        notification=Notification.query.filter_by(id=notification_id, user_id=user_id).first()

        if not notification:
            return None
        
        notification.is_read= True
        db.session.commit()
        return notification
    
class Tokendao:
    @staticmethod
    def add_token_to_blocklist(jti):
        token=TokenBlocklist(jti=jti)
        db.session.add(token)
        db.session.commit()

    @staticmethod
    def is_token_revoked(jti):
        return TokenBlocklist.query.filter_by(jti=jti).first is not None