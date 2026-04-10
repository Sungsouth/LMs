from flask import Flask
from extensions import db, jwt
from dotenv import load_dotenv
from auth import auth_bp


load_dotenv()
def create_app():

    app= Flask(__name__)

    app.config.from_prefixed_env()
    
    db.init_app(app)
    jwt.init_app(app)


    app.register_blueprint(auth_bp, url_prefix="/")
    return app

app=create_app()  

with app.app_context():
    db.create_all()

if __name__== "__main__":
    app.run(debug=True)


