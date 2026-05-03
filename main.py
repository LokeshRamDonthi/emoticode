from dotenv import load_dotenv
from app.routes import bp, init_db
from flask import Flask

load_dotenv()

app = Flask(__name__)
app.register_blueprint(bp)

if __name__ == "__main__":
    init_db()
    print("EmotiCode is running on http://localhost:5000")
    app.run(debug=True, port=5000)