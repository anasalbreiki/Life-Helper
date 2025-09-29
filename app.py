import os
from flask import Flask, flash, redirect, render_template, request,jsonify, session, current_app  
import uuid
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename 
from helper import get_db, login_required, allowed_file

# to make flask reload templates and other files automatically
app = Flask(__name__)



app.secret_key = "MusabahAli9"  # Set a secret key for session management

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# select the allowed extrnsions
app.config["ALLOWED_EXTENSIONS"] = {"png", "jpg", "jpeg", "gif"}
#path of image store
app.config["UPLOAD_FOLDER"] = os.path.join("static", "uploads")



@app.route("/")
def index():
    """Render the index page"""
    if "user_id" in session:
        role = session.get("role")

        if not role:
            db = get_db()
            cursor = db.cursor(dictionary=True)
            cursor.execute("SELECT role FROM user WHERE id = %s", (session["user_id"],))
            row = cursor.fetchone()
            cursor.close()
            role = row["role"] if row else None

        if role:
            return redirect("/service")
    return render_template("index.html")  # Render the index page if not logged in


@app.route("/register", methods=["GET","POST"])
def register():
    """Register new user"""
    # user visiting register page use GET method 
    if request.method == "GET":
        return render_template("register.html") #show user register page
    
    else:
        # the variables below are used to get the data from inputs name in the HTML form
        username = request.form.get("username").strip()
        password = request.form.get("password")
        role = request.form.get("role")
        phone = request.form.get("phone").strip()
        confirmation = request.form.get("confirmation")
        email = request.form.get("email")
        email = email.strip() if email else None

         
        
        bio = None  # Optional field, can be left empty until needed
        location = None  # Optional field, can be left empty until needed
        profile_image = None  # Optional field, can be left empty until needed
        
        # Check if all input are filled (validation)
        if not username or not password or not phone or not confirmation:
            flash("Please fill out all fields.") # flash message showing to user
            return redirect("/register")
        
        if password != confirmation:
            flash("Password do not match.")
            return redirect("/register")
        
        # check if user has selected a valid role
        if role not in ["provider", "customer"]:
            flash("Please select a valid role (provider or customer).")
            return redirect("/register")
        
        if len(password) < 7: # Check if password is at least 8 characters long
            flash("Password must be at least 8 characters long.")
            return redirect("/register")
        
        
        db = get_db()  # Get the database connection

        # Check if insert data already exists in database
        cursor = db.cursor(dictionary=True) # return row as dict
        cursor.execute("SELECT * FROM user WHERE username = %s OR phone_number = %s", 
               (username, phone))
        
        
        existing_user = cursor.fetchone()


        # If user already exists, flash message to user and return user to register page
        if existing_user:
            flash("Username, email, or phone number already registered.")
            return redirect("/register")
        
        # Check if email is provided and if it already exists in the database
        if email:
            cursor.execute("SELECT * FROM user WHERE email = %s", (email,))
            if cursor.fetchone():
                flash("Email already registered.")
                return redirect("/register")

        
        # If user does not exist, insert new user into database
        hashed_password = generate_password_hash(password)  # Hash the password

        # Insert the new user
        cursor.execute(
            """
            INSERT INTO user (username, password_hash, role, phone_number, email, bio, location, profile_image)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,(username, hashed_password, role, phone, email, bio, location, profile_image)             
        )

        db.commit()  # Commit the changes to the database (important to save changes all the time)

        user_id = cursor.lastrowid  # Get the ID of the newly inserted user and store it in user_id variable
        cursor.close() # close the cursor to avoid memory leaks

        session["user_id"] = user_id  # Store the user ID in the session

        session ["role"] = role  # Store the user role in the session to identify user role later faster

        flash(f"Account created successful! Welcome, {username}!")  # use python f-string to flash message to show the user name welcome message

        if role == "provider":
            return redirect("/addservice")
        else:
            return redirect("/service")


    



@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""
    if request.method == "GET":
        return render_template("login.html")
    
    username = request.form.get("username")
    password = request.form.get("password")

    if not username or not password:
        flash("Please fill out all fields.")
        return redirect("/login")
    
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM user WHERE username = %s", (username,)) # get datails of user by username to check if user exists and compare password
    loginuser = cursor.fetchone()

    if not loginuser or not check_password_hash(loginuser["password_hash"], password):
        flash("invalid username or password.")
        return redirect("/login")
    
    # if user exists and password is correct, store user id and role in session
    # user_id and role, are created to identify user in the session (you can write any name you want)
    session["user_id"] = loginuser["id"]
    session["role"] = loginuser["role"]
    
    flash(f"Welcome back, {loginuser['username']}!") 
    return redirect("/service")  # Redirect to services page after successful login



@app.route("/addservice", methods=["GET", "POST"])
@login_required
def addservice():
    if request.method == "GET":
        return render_template("addservice.html")
    
    else:
        user_id = session["user_id"]

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        category = request.form.get("category", "").strip()
        location = request.form.get("location", "").strip()
        price = request.form.get("price", "").strip()

        if not title:
            flash("Service title is required.")
            return redirect("/addservice")
        if not description:
            flash("Description is required.")
            return redirect("/addservice")
        if not category:
            flash("Category is required.")
            return redirect("/addservice")
        if not location:
            flash("Location is required.")
            return redirect("/addservice")

        if not price:
            flash("Price is required")
            return redirect("/addservice")
        try:
            price = float(price)
        except ValueError:
            flash("Price must be a valid number")
            return redirect("/addservice")

        rap = request.form.get("rap") == "on"
        ap = request.form.get("ap", "").strip()

        if rap:
            if not ap:
                flash("Advance percentage is required")
                return redirect("/addservice")
            try:
                ap = int(ap)
            except ValueError:
                flash("Percentage must be a valid number")
                return redirect("/addservice")
            if ap <= 0 or ap > 100:
                flash("Percentage should be between 1 and 100")
                return redirect("/addservice")
        else:
            ap = None

        db = get_db()
        cursor = db.cursor()

        cursor.execute("""
            INSERT INTO service (provider_id, title, description,
            category, price, location, requires_advance_payment, advance_percentage)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (user_id, title, description, category, price, location, bool(rap), ap)
        )

        db.commit()
        service_id = cursor.lastrowid

        uploaded_files = request.files.getlist("images")
        for file in uploaded_files:
            if file and file.filename and allowed_file(file.filename):
                # create uniqe name uuid    
                unique_filename = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
                upload_path = os.path.join(current_app.config["UPLOAD_FOLDER"], unique_filename)
                file.save(upload_path)
                cursor.execute("INSERT INTO service_image (service_id, image_path) VALUES (%s, %s)", (service_id, unique_filename))
            elif file.filename:
                flash(f"File {file.filename} has an invalid extension and was skipped.")

        db.commit()
        cursor.close()
        db.close()

        flash(f"The service '{title}' has been added successfully.")
        return redirect("/service")


@app.route("/service")
@login_required
def service():
    """Render the services page"""
    # Here you would typically fetch services from the database and pass them to the template
    db = get_db()

    cursor= db.cursor(dictionary=True)

    query= """ 
        -- Fetch all services with their provider details and first image
        SELECT service.id,
            service.title,
            service.location AS service_location,
            service.category,
            service.requires_advance_payment,
            service.advance_percentage,
            service.is_active,
            user.username,
            user.profile_image AS provider_image,

            -- Use a (subquery) to get the first image for each service
            (SELECT CONCAT('uploads/', service_image.image_path)
             FROM service_image 
             WHERE service_image.service_id = service.id 
             ORDER BY service_image.id
            LIMIT 1) AS image_path,


            -- Calculate average rating and count reviews for each service
            -- review → payment → booking → service following id to connect cervice with reviews
            ( SELECT ROUND(AVG(review.rating), 2)
                FROM review
                JOIN payment ON review.payment_id = payment.id
                JOIN booking ON payment.booking_id = booking.id
                WHERE booking.help_id = service.id
            ) AS avg_rating,

            -- Count the number of reviews for each service
            ( SELECT COUNT(review.id)
                FROM review
                JOIN payment ON review.payment_id = payment.id
                JOIN booking ON payment.booking_id = booking.id
                WHERE booking.help_id = service.id
            ) AS reviews_count

        FROM service
        JOIN user ON service.provider_id = user.id
        WHERE service.is_active = 1;
        """
    cursor.execute(query)
    
    services = cursor.fetchall()  # all executed query results are stored in services variable
    cursor.close()
    db.close()
    
    return render_template( "service.html", services=services)  # send data that in(services) to the services.html template 



# use API to connect between JS in service.html and backend (JOSN)
@app.route("/api/services/search")
@login_required
def search_service():
    q = request.args.get("q", "").strip()
    db = get_db()
    cursor = db.cursor(dictionary=True)

    query = """
        SELECT service.id,
               service.title,
               service.price,
               user.username,
               (SELECT service_image.image_path
                  FROM service_image
                  WHERE service_image.service_id = service.id
                  ORDER BY service_image.id
                  LIMIT 1) AS image_path,
               (SELECT ROUND(AVG(review.rating), 2)
                  FROM review
                  JOIN payment ON review.payment_id = payment.id
                  JOIN booking ON payment.booking_id = booking.id
                  WHERE booking.help_id = service.id) AS avg_rating
        FROM service
        JOIN user ON service.provider_id = user.id
        WHERE service.title LIKE %s OR user.username LIKE %s
        LIMIT 20;
    """

    cursor.execute(query, (f"%{q}%", f"%{q}%"))
    services = cursor.fetchall()

    cursor.close()
    db.close()

    return jsonify(services)




# dynamic route using int and take user sevice datail
@app.route("/servicedetail/<int:service_id>")
@login_required
def servicedetail(service_id): 
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT service.*,
               user.username, user.phone_number, user.email 
        FROM service 
        JOIN user ON service.provider_id = user.id
        WHERE service.id = %s
    """, (service_id,))
    
    service = cursor.fetchone()
    
    if service is None:
        cursor.close()
        db.close()
        return render_template("apology.html", message="Service not found."), 404
    
    cursor.execute("SELECT service_image.image_path FROM service_image WHERE service_image.service_id = %s", (service_id,))
    images = cursor.fetchall()

    cursor.execute("""
        SELECT AVG(review.rating) AS avg_rating,
               COUNT(review.id) AS total_reviews
        FROM review
        JOIN payment ON review.payment_id = payment.id
        JOIN booking ON payment.booking_id = booking.id
        WHERE booking.help_id = %s
    """, (service_id,))
    reviews = cursor.fetchone()
    
    if reviews and reviews["avg_rating"]:
        reviews["avg_rating"] = round(float(reviews["avg_rating"]), 1)
    
    cursor.close()
    db.close()
    
    return render_template("servicedetail.html", service=service, image=images, reviews=reviews)





@app.route("/profile/<int:user_id>", methods=["GET", "POST"])
@login_required
def profile(user_id):
    #check
    if user_id != session["user_id"]:
        flash("Unauthorized access.")
        return redirect("/service")

    db = get_db()
    cursor = db.cursor(dictionary=True)

    if request.method == "POST":
        username = request.form.get("username")
        phone_number = request.form.get("phone_number")
        email = request.form.get("email")
        email = email.strip() if email else None
        bio = request.form.get("bio")
        location = request.form.get("location")
        profile_image = request.files.get("profile_image")

        # Get old image
        cursor.execute("SELECT profile_image FROM user WHERE id = %s", (user_id,))
        result = cursor.fetchone()
        old_image = result["profile_image"] if result else None

        image_path = old_image

        if profile_image and profile_image.filename != "":
            filename = secure_filename(profile_image.filename)
            if allowed_file(filename):
                filename = f"user_{user_id}_{filename}"
                save_path = os.path.join("static/profile_image", filename)
                profile_image.save(save_path)
                image_path = f"profile_image/{filename}"
            else:
                flash("Invalid file type. Please upload an image (png, jpg, jpeg, gif).")
                return redirect(f"/profile/{user_id}")

        # Update user info
        cursor.execute("""
            UPDATE user 
            SET username = %s, phone_number = %s, email = %s, bio = %s, location = %s, profile_image = %s
            WHERE id = %s
        """, (username, phone_number, email, bio, location, image_path, user_id))

        db.commit()
        flash("Profile updated successfully!")
        return redirect(f"/profile/{user_id}")

    # GET request
    cursor.execute("SELECT * FROM user WHERE id = %s", (user_id,))
    user = cursor.fetchone()

    cursor.close()
    db.close()
    return render_template("profile.html", user=user)





@app.route("/myservice")
@login_required
def myservice():
    user_id = session["user_id"]

    db = get_db()
    cursor = db.cursor(dictionary=True)

    # to show all details with pic so we use two table and use AS to manage it for html 
    cursor.execute("""
    SELECT service.*, MIN(service_image.image_path) AS img_path
    FROM service
    LEFT JOIN service_image ON service_image.service_id = service.id
    WHERE service.provider_id = %s
    GROUP BY service.id
    ORDER BY service.created_at DESC
    """, (user_id,))


    services = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("myservice.html", services=services)



# BOOK, PAYMENT, REVIEW
@app.route("/book/<int:service_id>", methods=["GET", "POST"])
@login_required
def book(service_id):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    user_id = session["user_id"]
    #sevice detail
    cursor.execute("SELECT * FROM service WHERE id = %s", (service_id,))
    service = cursor.fetchone()
    if service is None:
        cursor.close()
        db.close()
        return render_template("apology.html", message="Service not found!")
    
    #image
    cursor.execute("""
        SELECT image_path FROM service_image
        WHERE service_id = %s
        ORDER BY id ASC LIMIT 1
    """, (service_id,))
    image = cursor.fetchone()

    service_image_path = image["image_path"] if image else "default1.png"

    #booking
    if request.method == "POST":
        cursor.execute("""
            INSERT INTO booking (help_id, customer_id, status)
            VALUES (%s, %s, %s)
        """, (service_id, user_id, 'pending'))
        db.commit()
        booking_id = cursor.lastrowid

        #if advace payment
        if service["requires_advance_payment"]:
            amount = request.form.get("amount")
            payment_method = request.form.get("payment_method", "cash")

            try:
                amount = float(amount)
            except (TypeError, ValueError):
                amount = 0

            cursor.execute("""
                INSERT INTO payment (booking_id, amount_paid, payment_method)
                VALUES (%s, %s, %s)
            """, (booking_id, amount, payment_method))
            db.commit()
            flash("Payment successful! Your booking is confirmed.")
        else:
            flash("Booking successful! Your booking is confirmed.")

        cursor.close()
        db.close()
        return redirect(f"/book/{service_id}")

    cursor.execute("""
        SELECT booking.id AS booking_id, booking.status, payment.id AS payment_id
        FROM booking
        LEFT JOIN payment ON payment.booking_id = booking.id
        WHERE booking.help_id = %s AND booking.customer_id = %s
        ORDER BY booking.booking_date DESC
        LIMIT 1
    """, (service_id, user_id))
    booking_data = cursor.fetchone()

    cursor.close()
    db.close()

    return render_template(
        "book.html",
        service=service,
        booking=booking_data,
        service_image=service_image_path
    )


@app.route("/update_status/<int:booking_id>", methods=["POST"])
@login_required
def update_status(booking_id):
    new_status = request.form.get("status")  #  new status
    
    user_id = session.get("user_id")

    db = get_db()
    cursor = db.cursor()

    # check
    cursor.execute("""
        SELECT booking.id FROM booking
        JOIN service ON booking.help_id = service.id
        WHERE booking.id = %s AND service.provider_id = %s
    """, (booking_id, user_id))
    booking = cursor.fetchone()

    if not booking:
        cursor.close()
        db.close()
        flash("Booking not found or you don't have permission.")
        return redirect("/myorder")

    #  update status
    cursor.execute("""
        UPDATE booking SET status = %s WHERE id = %s
    """, (new_status, booking_id))
    db.commit()

    cursor.close()
    db.close()

    flash(f"Booking status updated to '{new_status}'.")
    return redirect("/myorder")



@app.route('/myorder')
@login_required
def myorder():
    user_id = session.get('user_id')
    role = session.get('role')

    db = get_db()
    cursor = db.cursor(dictionary=True)

    if role == 'customer':
        query = """
            SELECT 
                book.id AS booking_id,
                service.title AS service_name,
                user.username AS provider_name,
                user.phone_number AS provider_phone,
                book.status,
                book.booking_date,
                MAX(payment.id) AS payment_id
            FROM booking AS book
            JOIN service ON book.help_id = service.id
            JOIN user ON service.provider_id = user.id
            LEFT JOIN payment ON book.id = payment.booking_id
            WHERE book.customer_id = %s
            GROUP BY book.id, service.title, user.username, user.phone_number, book.status, book.booking_date
            ORDER BY book.booking_date DESC
        """
        cursor.execute(query, (user_id,))
        bookings = cursor.fetchall()
        cursor.close()
        db.close()
        return render_template('myorder.html', role='customer', bookings=bookings)

    elif role == 'provider':
        query = """
            SELECT 
                book.id AS booking_id,
                service.title AS service_name,
                user.username AS customer_name,
                user.phone_number AS customer_phone,
                book.status,
                book.booking_date,
                MAX(payment.id) AS payment_id
            FROM booking AS book
            JOIN service ON book.help_id = service.id
            JOIN user ON book.customer_id = user.id
            LEFT JOIN payment ON book.id = payment.booking_id
            WHERE service.provider_id = %s
            GROUP BY book.id, service.title, user.username, user.phone_number, book.status, book.booking_date
            ORDER BY book.booking_date DESC
        """
        cursor.execute(query, (user_id,))
        bookings = cursor.fetchall()

        has_new = any(b['status'] == 'pending' for b in bookings)

        cursor.close()
        db.close()
        return render_template('myorder.html', role='provider', bookings=bookings, has_new=has_new)


@app.route("/api/review", methods=["POST"])
@login_required
def api_review():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    try:
        data = request.get_json()
        payment_id = data.get("payment_id")
        rating = data.get("rating")
        comment = data.get("comment", "")

        # check
        if not payment_id or not rating:
            return jsonify({"success": False, "error": "Missing payment_id or rating"}), 400

        try:
            rating = int(rating)
            if rating < 1 or rating > 10:
                raise ValueError
        except ValueError:
            return jsonify({"success": False, "error": "Rating must be integer 1-10"}), 400

        user_id = session["user_id"]

        #check
        cursor.execute("""
            SELECT booking.customer_id, review.id AS existing_review
            FROM booking 
            JOIN payment ON payment.booking_id = booking.id
            LEFT JOIN review ON review.payment_id = payment.id
            WHERE payment.id = %s
        """, (payment_id,))
        row = cursor.fetchone()

        if not row:
            return jsonify({"success": False, "error": "Payment not found"}), 404

        if row["customer_id"] != user_id:
            return jsonify({"success": False, "error": "You are not allowed to review this payment"}), 403

        if row["existing_review"]:
            return jsonify({"success": False, "error": "You have already reviewed this payment"}), 400

        #  insert rate
        cursor.execute("""
            INSERT INTO review (payment_id, rating, comment)
            VALUES (%s, %s, %s)
        """, (payment_id, rating, comment))
        db.commit()

        return jsonify({"success": True})

    finally:
        cursor.close()
        db.close()






@app.route("/logout")
def logout():
    """Log user out"""

    # clear user_id in session
    session.clear()

    flash("You are Logged out.")

    # Redirect user to login form
    return redirect("/")




@app.route("/about")
def about():

    return render_template("about.html")





@app.route("/apology")
def abology():
    message = "Error, please try again"
    code = 400

    return render_template("apology.html", message = message, code = code )



