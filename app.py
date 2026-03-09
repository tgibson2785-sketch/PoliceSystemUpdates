from flask import Flask, request, redirect, session
import requests
import zipfile
import io
import os
import shutil

app = Flask(__name__)
app.secret_key = "securekey"

SYSTEM_NAME = "Information System Platform"
CURRENT_BUILD = "2026.50"
LATEST_BUILD = "2026.51"
TERMINAL_NAME = "OPS Terminal LN-042"

UPDATE_URL = "https://github.com/octocat/Hello-World/archive/refs/heads/master.zip"


# -------------------------
# DASHBOARD
# -------------------------

@app.route("/")
def dashboard():

    if "user" not in session:
        return redirect("/login")

    return f"""
<h2>{SYSTEM_NAME}</h2>

<a href="/check_updates">Check for Updates</a>

<br><br>

<p>User: {session['user']}</p>
<p>Role: {session['role']}</p>
<p>Terminal: {TERMINAL_NAME}</p>
<p>Build: {CURRENT_BUILD}</p>

<br><br>

<a href="/logout">Logout</a>
"""


# -------------------------
# UPDATE PAGE
# -------------------------

@app.route("/check_updates")
def check_updates():
 update_available = CURRENT_BUILD != LATEST_BUILD
 return f"""
<h2>System Update Manager</h2>

<hr>

<p><b>Current Build:</b> {CURRENT_BUILD}</p>
<p><b>Latest Build:</b> {LATEST_BUILD}</p>
<p>{ "Update Available" if update_available else "System Up To Date" }</p>
<br>

<h3>Release Notes</h3>

<ul>
<li>New interface layout</li>
<li>Dashboard tiles</li>
<li>Clearance override screens</li>
<li>Template system</li>
<li>Role-based navigation</li>
</ul>

<br><br>

{ '<a href="/install_update">Install Update</a>' if update_available else '' }

<br><br>

<a href="/">Back</a>
"""


# -------------------------
# INSTALL UPDATE PAGE
# -------------------------

@app.route("/install_update")
def install_update():

    global CURRENT_BUILD

    r = requests.get(UPDATE_URL)

    z = zipfile.ZipFile(io.BytesIO(r.content))
    z.extractall("update_temp")
    CURRENT_BUILD = LATEST_BUILD
    for file in os.listdir("update_temp"):
        if file.endswith(".py") or file == "templates":

            src = os.path.join("update_temp", file)
            dst = os.path.join(".", file)

            if os.path.isdir(src):

                if os.path.exists(dst):
                    shutil.rmtree(dst)

                shutil.copytree(src, dst)

            else:

                shutil.copy2(src, dst)

    return """
<h2>Installing Update</h2>

<p>Please wait...</p>

<div style="width:300px;background:#eee;border-radius:6px;">
  <div id="bar" style="width:0%;background:#4caf50;color:white;padding:5px;border-radius:6px;">
  0%
  </div>
</div>

<script>

var width = 0;

var interval = setInterval(function(){

  if(width >= 100){
    clearInterval(interval);
    window.location.href="/";
  }

  width++;

  document.getElementById("bar").style.width = width + "%";
  document.getElementById("bar").innerHTML = width + "%";

},40);

</script>

<br><br>

Installing system update...
"""


# -------------------------
# LOGOUT
# -------------------------

@app.route("/logout")
def logout():

    session.clear()
    return redirect("/login")


# -------------------------
# LOGIN
# -------------------------

@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        if username and password:

            session["user"] = username
            session["role"] = "Officer"

            return redirect("/")

    return """
<h2>System Login</h2>

<form method="post">

User ID<br>
<input name="username"><br><br>

Password<br>
<input name="password" type="password"><br><br>

<button>Login</button>

</form>
"""


# -------------------------
# RUN SERVER
# -------------------------

if __name__ == "__main__":
    app.run(debug=True)