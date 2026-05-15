from flask import Flask, render_template

# Initialize the Flask application
app = Flask(__name__, template_folder="template", static_folder="static")

# Define a route for the homepage
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/auth.html")
def auth():
    return render_template("auth.html")

@app.route("/profile.html")
def profile():
    return render_template("profile.html")

@app.route("/feed.html")
def feed():
    return render_template("feed.html")

# Run the app if this file is executed directly
if __name__ == "__main__":
    app.run(debug=True)
