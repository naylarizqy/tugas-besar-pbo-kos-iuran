from flask import Flask
from controllers.iuran_controller import iuran_bp

app = Flask(__name__)
app.secret_key = "rahasia-kos-iuran-dev"
app.register_blueprint(iuran_bp)

if __name__ == "__main__":
    app.run(debug=True)
