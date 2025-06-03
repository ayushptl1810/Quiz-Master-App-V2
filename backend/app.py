from flask import Flask
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

import config
import models
import routes

if __name__ == '__main__':
    app.run(debug=True) 