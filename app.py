from flask import Flask, request, jsonify, render_template_string
import mysql.connector

app = Flask(__name__)

# ---------- DATABASE CONNECTION ----------
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Abcd@1234",  # 🔴 change this
    database="auth_db"
)
cursor = db.cursor(dictionary=True)

# ---------- HOME PAGE ----------
@app.route("/")
def home():
    return render_template_string("""
<!DOCTYPE html>
<html>
<head>
<title>Login & Register</title>
<style>
body{
    font-family: Arial;
    background: linear-gradient(135deg,#667eea,#764ba2);
    height:100vh;
    display:flex;
    justify-content:center;
    align-items:center;
}
.box{
    background:white;
    width:360px;
    padding:25px;
    border-radius:15px;
    box-shadow:0 20px 40px rgba(0,0,0,0.3);
}
h2{text-align:center;}
input,button{
    width:100%;
    padding:12px;
    margin-top:10px;
    border-radius:8px;
}
button{
    background:#667eea;
    color:white;
    border:none;
    cursor:pointer;
}
button:hover{background:#5a67d8;}
.link{
    text-align:center;
    margin-top:10px;
    color:#667eea;
    cursor:pointer;
}
</style>
</head>

<body>

<div class="box" id="registerBox">
    <h2>Register</h2>
    <input id="rname" placeholder="Name">
    <input id="remail" placeholder="Email">
    <input id="rpassword" type="password" placeholder="Password">
    <button onclick="register()">Register</button>
    <div class="link" onclick="showLogin()">Already have account? Login</div>
</div>

<div class="box" id="loginBox" style="display:none">
    <h2>Login</h2>
    <input id="lemail" placeholder="Email">
    <input id="lpassword" type="password" placeholder="Password">
    <button onclick="login()">Login</button>
    <div class="link" onclick="showRegister()">New user? Register</div>
</div>

<script>
function showLogin(){
    registerBox.style.display="none";
    loginBox.style.display="block";
}
function showRegister(){
    loginBox.style.display="none";
    registerBox.style.display="block";
}

function register(){
    fetch("/register",{
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body:JSON.stringify({
            name:rname.value,
            email:remail.value,
            password:rpassword.value
        })
    })
    .then(res=>res.json())
    .then(data=>{
        alert(data.message);
        if(data.success) showLogin();
    });
}

function login(){
    fetch("/login",{
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body:JSON.stringify({
            email:lemail.value,
            password:lpassword.value
        })
    })
    .then(res=>res.json())
    .then(data=>{
        if(data.success){
            window.location="/dashboard/"+data.id;
        }else{
            alert("Invalid Login");
        }
    });
}
</script>

</body>
</html>
""")

# ---------- REGISTER ----------
@app.route("/register", methods=["POST"])
def register():
    d = request.json
    try:
        cursor.execute(
            "INSERT INTO users (name,email,password) VALUES (%s,%s,%s)",
            (d["name"], d["email"], d["password"])
        )
        db.commit()
        return jsonify({"success":True,"message":"Registration successful"})
    except:
        return jsonify({"success":False,"message":"Email already exists"})

# ---------- LOGIN ----------
@app.route("/login", methods=["POST"])
def login():
    d = request.json
    cursor.execute(
        "SELECT * FROM users WHERE email=%s AND password=%s",
        (d["email"], d["password"])
    )
    user = cursor.fetchone()
    if user:
        return jsonify({"success":True,"id":user["id"]})
    return jsonify({"success":False})

# ---------- DASHBOARD ----------
@app.route("/dashboard/<int:uid>")
def dashboard(uid):
    cursor.execute("SELECT name FROM users WHERE id=%s",(uid,))
    user = cursor.fetchone()
    return f"""
    <h2 style='font-family:Arial'>Welcome {user['name']} 🎉</h2>
    <p>Login successful</p>
    """

# ---------- RUN ----------
if __name__ == "__main__":
    app.run(debug=True)
