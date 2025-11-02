# routes/auth_routes.py

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from config import USERNAME, PASSWORD

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if username == USERNAME and password == PASSWORD:
            session["logged_in"] = True
            flash("Connexion réussie ✅", "success")
            return redirect(url_for("repetition.select_repetition"))
        else:
            flash("Nom d'utilisateur ou mot de passe incorrect ❌", "danger")
            return render_template("login.html")

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    session.pop("logged_in", None)
    flash("Vous avez été déconnecté.", "info")
    return redirect(url_for("auth.login"))
