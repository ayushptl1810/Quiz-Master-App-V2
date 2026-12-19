from app import app
import os
from dotenv import load_dotenv
load_dotenv()

app.config.from_mapping({
    key: os.getenv(key) 
    for key in os.environ.keys() 
})

# env vars are strings; Flask-Mail needs real types
app.config['SECRET_KEY'] = os.environ['SECRET_KEY']
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('SQLALCHEMY_DATABASE_URI', 'sqlite:///quiz_app.db')
app.config['MAIL_PORT'] = int(os.getenv('MAIL_PORT', 587))
app.config['MAIL_USE_TLS'] = os.getenv('MAIL_USE_TLS', 'True').lower() == 'true'
