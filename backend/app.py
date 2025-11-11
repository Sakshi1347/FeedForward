"""Main application file for the Student Feedback System"""

from flask import Flask
from flask_cors import CORS
from config import Config
from db_manager import init_database
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.feedback import feedback_bp
from routes.pages import pages_bp
from routes.doubt_desk import doubt_bp
from routes.analytics import analytics_bp

app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

init_database()

app.register_blueprint(auth_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(feedback_bp)
app.register_blueprint(pages_bp)
app.register_blueprint(doubt_bp)
app.register_blueprint(analytics_bp)

if __name__ == '__main__':
    app.run(debug=Config.DEBUG, host=Config.HOST, port=Config.PORT)