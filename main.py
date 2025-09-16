from flask import Flask

app = Flask(__name__)
app.secret_key = '@raunak'

if __name__ == "__main__":
    from urls import *
    app.run(debug=True)
