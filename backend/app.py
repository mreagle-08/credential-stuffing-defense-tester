from flask import Flask, render_template

app = Flask(
    __name__,
    template_folder="../frontend/templates",
    static_folder="../frontend/static",
)


@app.get("/")
def home():
    return render_template("login.html")


if __name__ == "__main__":
    app.run(port=5000)