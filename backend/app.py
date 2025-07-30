from flask import Flask
from flask_cors import CORS
from mail import init_mail

app = Flask(__name__)
import config

init_mail(app)

CORS(app, resources={r"/*": {"origins": "http://localhost:5173"}})

import models
import routes


if __name__ == '__main__':
    app.run(debug=True) 