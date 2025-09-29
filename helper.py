import os
import mysql.connector
import uuid
from flask import request, redirect, render_template, session, jsonify, Blueprint, current_app 
from functools import wraps
from werkzeug.utils import secure_filename


# connect to the MySQL database 
def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="update with your password", # Update with your MySQL password
        database="lifehelper"
    )


# Decorator to require login for certain routes
# This function checks if the user is logged in by checking if user_id is in session
def login_required(f):
    """
    Decorate routes to require login.

    https://flask.palletsprojects.com/en/latest/patterns/viewdecorators/
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)

    return decorated_function

def allowed_file(filename):
    """ Checks for allowed file extensions """
    #if no '.' in file name so not allow
    if '.' not in filename:
        return False
    
    #take the extension after last '.' and make sure it exite in setting
    ext = filename.rsplit('.', 1)[1].lower()

    return ext in current_app.config['ALLOWED_EXTENSIONS']