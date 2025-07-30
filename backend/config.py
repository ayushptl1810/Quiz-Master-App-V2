from app import app
import os
from dotenv import load_dotenv
load_dotenv()

app.config.from_mapping({
    key: os.getenv(key) 
    for key in os.environ.keys() 
})

for key in os.environ.keys():
    globals()[key] = os.getenv(key)