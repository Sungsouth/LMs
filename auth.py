from flask import jsonify,request
from flask import Blueprint
from flask_jwt_extended import get_jwt_identity, jwt_required
from dao import Userdao
from dao import Assignmentdao
from dao import RefreshTokendao
from dao import AcessTokendao
from dao import Submissiondao
from dao import Coursedao
from dao import Enrollmentdao
from dao import Notificationdao
from dao import Dashboarddao,Tokendao
from flask_jwt_extended import get_jwt,create_access_token,create_refresh_token



auth_bp= Blueprint("auth", __name__)
@auth_bp.route("/register", methods=['POST'])
def register_user():
        data=request.get_json()
        user= Userdao.get_user_by_username(username=data.get('username'))

        if user != None:
                return jsonify({"msg":"User already exists"})

        
        Userdao.create_user(
                username= data.get('username'),
                password= data.get('password'),
                role= data.get('role')

                )
        return jsonify({"msg": "User created"})

@auth_bp.route("/login", methods=["POST"])
def login_user():
        data=request.get_json()

        username=data.get('username')
        password=data.get('password')
        
        user=Userdao.get_user_by_username(username)
        
        if not user or not Userdao.check_password(user.password ,password):
                return({"msg": "Invalid Username or Password"}), 401
        
        access_token=create_access_token(identity=user.id)
        refresh_token=create_refresh_token(identity=user.id)

        AcessTokendao.create_tokens(user.id,access_token)
        RefreshTokendao.create_tokens(user.id,refresh_token)
        return jsonify({"msg": "Login successful", "access token": access_token, "refresh_token": refresh_token}),200

@auth_bp.route("/refresh", methods=['POST'])
@jwt_required(refresh=True)
def refresh():
        user_id= get_jwt_identity()
        new_access_token=create_access_token(id=user_id)
        AcessTokendao.create(user_id,new_access_token)
        return jsonify({"access_token": new_access_token}), 200



@auth_bp.route("/courses", methods=["POST"])
@jwt_required()
def create_course():
        data=request.get_json()
        title=data.get('title')
        description=data.get('description')

        user_id=get_jwt_identity()
        user=Userdao.get_user_by_id(user_id)
        role=user.role

        if role !="instructor":
                return jsonify({"msg": "Only instructor can create course"}),403
        
        if not title or not description:
                return jsonify({"msg": "Title is required"}),400
        course=Coursedao.create_course(title,description,user_id)
        Notificationdao.create_notification(user_id=course.instructor_id, message=f"Course '{title}' created successfully")
        return jsonify({"msg": "Course created"}),201

@auth_bp.route("/courses", methods=["GET"])
@jwt_required()
def get_courses():
        user_id= get_jwt_identity()
        user=Userdao.get_user_by_id(user_id)
        role= user.role

        if role=="instructor":
                courses=Coursedao.get_course_by_instructor(user_id)
        
        courses=Coursedao.get_all_courses()
        result= []
        for c in courses:
                result.append({
                        "id": c.id,
                        "title": c.title,
                        "description": c.description
                })
        return jsonify(result),200

@auth_bp.route("/enroll/<string:course_id>", methods=["POST"])
@jwt_required()
def enroll(course_id):
        user_id= get_jwt_identity()
        user=Userdao.get_user_by_id(user_id)
        if not user:
                return jsonify({"msg": "User not found"}),404
        
        role= user.role
        if role== "instructor":
                return jsonify ({"msg": "Instructors cannot enroll in courses"}), 403
        
        course=Coursedao.get_course_by_id(course_id)
        if not course: 
                return jsonify({"msg": "Course not found"}),404
        
        enrollment=Enrollmentdao.enroll_student(user_id,course_id)
        if not enrollment:
                return jsonify({"msg": "Already enrolled"}), 400
        
        Notificationdao.create_notification(user_id=user_id, message=f"You enrolled in {course.title}")
        Notificationdao.create_notification(user_id=course.instructor_id, message=f"A student enrolled in {course.title}")
        return jsonify({"msg": "Enrolled successfully"}),201


@auth_bp.route("/my_enrolled_courses", methods=["GET"])
@jwt_required()
def my_enrolled_courses():
        user_id= get_jwt_identity()
        user=Userdao.get_user_by_id(user_id)
        role=user.role
       
        if role != "student":
                enrollment=Enrollmentdao.get_student_courses(user_id)

        result=[]
        for e in enrollment:
                course=Coursedao.get_course_by_id(e.course_id)
                result.append({"course_id": course.id,
                               "title": course.title,
                               "description": course.description})
                return jsonify({"count": "len(result)",
                                "courses": result}), 200

@auth_bp.route("/assignment", methods=["POST"])
@jwt_required()
def assignment():
        
        current_user=get_jwt_identity()
        user_id= current_user["id"]
        role=current_user["role"]

        if role != "student":
                return ({"msg": "Only students can do this"}),403
        
        data=request.get_json()
        title=data.get('title')
        description=data.get('description')
        course_id=data.get('course_id')

        if not title or description:
                return jsonify({"msg": "Title and no description"}), 400
        
        # creates assignment
        Assignmentdao.create_assignment(title,description, user_id,course_id)

        # Get all students offering the course
        enrollments=Enrollmentdao.get_students_by_course(course_id)
        for e in enrollments:
                Notificationdao.create_notification(user_id=e.student_id, message=f"Students! New assignment added: {title}")

        return jsonify({"msg": "Assignment created"}), 200

@auth_bp.route("/assignment", methods=["GET"])
@jwt_required()
def get_assignments():
        current_user=get_jwt_identity()
        user_id= current_user["id"]
        role=current_user["role"]

        if role != "student":
                return jsonify({"You can't view assigmen"})
        

        Assignmentdao.get_all_assignments(user_id)
        return jsonify({"msg": "This is all assignment"})

@auth_bp.route("/submission", methods=["POST"])
@jwt_required()
def submit():
        student_id=get_jwt_identity()
        data=request.get_json()

        content=data.get('content')
        assignment_id=data.get('assignment_id')

        if not content or not assignment_id:
                return jsonify({"msg": "No content"}), 400
        
        Submissiondao.submit_assignment(content, student_id,assignment_id)
        
        
        assignment=Assignmentdao.get_assignment_id(assignment_id)
        if assignment:
                Notificationdao.create_notification(user_id=assignment.instructor_id, message=f"A student {student_id} submitted an assignment")
                Notificationdao.create_notification(user_id=assignment.student_id, message=f"You have sucessfully submitted an assignment")
        
        return jsonify({"msg": "Assignment submitted"}), 200


@auth_bp.route("/submission/<int:submission_id>/grade", methods=["PUT"])
@jwt_required()
def update_grade(submission_id):
        data=request.get_json()
        grade=data.get("grade")

        if grade is None:
                return jsonify({"msg": "Grade is required"}),400
        
        submission=Submissiondao.get_submission_by_id(submission_id)
        if not submission:
                return jsonify({"msg": "Submission not found"}),404
        

        # only instructor should update grade

        updated_submission= Submissiondao.update_grade(submission_id,grade)
        student_id=submission.student_id
        Notificationdao.create_notification(user_id=student_id,message=f"Your assignment has been graded. Score: {grade}")
        return jsonify({"msg": "grade updated successfully "})





@auth_bp.route("/submission/grade/get_grade", methods=["GET"])
def get_grade(submission_id):
        Submissiondao.get_graded_assigment(submission_id)
        return jsonify ({"msg": "This is your grade"})

@auth_bp.route("/notifications", methods=["Get"])
@jwt_required()
def get_notifications():
        user_id=get_jwt_identity()

        notifications=Notificationdao.get_user_notifications(user_id)

        result=[]
        for n in notifications:
                result.append({
                        "id": n.id,
                        "message": n.message,
                        "created_at": n.created_at,
                })
                return jsonify(result), 200
        
@auth_bp.route("/notifications/<int:id>/read", methods=["PATCH"])
@jwt_required()
def mark_read(id):
        user_id=get_jwt_identity()

        notification=Notificationdao.mark_as_read(id,user_id)

        if not notification:
                return jsonify({"msg": "Notification not found"}),404
        
        return jsonify({"mgs": "Marked as read"}), 200

@auth_bp.route("/dashboard", methods=["GET"])
@jwt_required()
def get_dashboard():
        user_id= get_jwt_identity()
        enrolled_courses=Dashboarddao.get_by_student_dashboard(student_id=user_id)
        return jsonify (enrolled_courses)



@auth_bp.route("/instructor/dashboard", methods=['GET'])
@jwt_required()
def instructor_dashboard():
        user_id= get_jwt_identity()
        courses=Dashboarddao.get_all_my_created_courses(student_id=user_id).all()
        return{
                "total_courses": len(courses)
        }

@auth_bp.route("/logout", methods=["POST"])
@jwt_required()
def logout():
        jwt_data=get_jwt()
        jti=jwt_data["jti"]

        Tokendao.add_token_to_blocklist(jti)

        return jsonify({"message": "Successfully logged out"}), 200