from flask import Flask, render_template, request, redirect, session

app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = "supersecretkey"

# Hardcoded users
users = {
    "admin": {"password": "admin123", "role": "admin"},
    "client": {"password": "client123", "role": "client"}
}

# Temporary in-memory data
internships = []
client_skills = []

# ---------- ROUTES ----------

@app.route('/')
def home():
    return render_template("login.html")

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']
    role = request.form['role']

    if username in users:
        if users[username]["password"] == password and users[username]["role"] == role:
            session['role'] = role
            return redirect('/admin' if role == "admin" else '/client')

    return "Invalid Credentials"

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if 'role' in session and session['role'] == 'admin':
        if request.method == 'POST':
            title = request.form['title']
            skills = request.form['skills']
            internships.append({"title": title, "skills": skills})
        return render_template("admin.html", internships=internships)
    return redirect('/')

@app.route('/client', methods=['GET', 'POST'])
def client():
    if 'role' in session and session['role'] == 'client':
        match_results = []

        if request.method == 'POST':
            skills = request.form['skills']
            client_skills.clear()
            client_skills.extend(skills.lower().split(","))

            for internship in internships:
                internship_skills = internship["skills"].lower().split(",")
                matched = set(client_skills) & set(internship_skills)
                score = int((len(matched) / len(internship_skills)) * 100) if internship_skills else 0

                match_results.append({
                    "title": internship["title"],
                    "score": score,
                    "matched": ", ".join(matched)
                })

        return render_template("client.html", results=match_results)

    return redirect('/')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

if __name__ == "__main__":
    app.run(debug=True)