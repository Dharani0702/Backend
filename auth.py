from flask import Blueprint, request, jsonify
import bcrypt
from db import get_connection

auth = Blueprint("auth", __name__)

@auth.route("/register", methods=["POST"])
def register():

    data = request.get_json(silent=True)

    if not data:
       return jsonify({
          "error": "Please send data in JSON format"
        }), 400


    name = data.get("name")
    email = data.get("email")
    password = data.get("password")

    if not name or not email or not password:
        return jsonify({
            "error": "All fields are required"
        }), 400

    if len(password) < 8:
        return jsonify({
            "error": "Password must contain at least 8 characters"
        }), 400

    # STEP 1: Convert password into a hash
    hashed_password = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    )

    # STEP 2: Connect to MySQL
    connection = get_connection()
    cursor = connection.cursor()

    try:
        # STEP 3: Store the hash in MySQL
        query = """
            INSERT INTO users (name, email, password_hash)
            VALUES (%s, %s, %s)
        """

        cursor.execute(
            query,
            (name, email, hashed_password.decode("utf-8"))
        )

        connection.commit()

        return jsonify({
            "message": "Registration successful"
        }), 201

    except Exception as e:
        connection.rollback()

        return jsonify({
            "error": "Registration failed. Check the email or try again."
        }), 400

    finally:
        cursor.close()
        connection.close()



@auth.route("/login", methods=["POST"])
def login():

    data = request.get_json()

    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({
            "error": "Email and password are required"
        }), 400

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM users WHERE email = %s",
            (email,)
        )

        user = cursor.fetchone()

        if user is None:
            return jsonify({
                "error": "Invalid email or password"
            }), 401

        # Verify entered password against stored hash
        if bcrypt.checkpw(
            password.encode("utf-8"),
            user["password_hash"].encode("utf-8")
        ):

            return jsonify({
                "message": "Login successful",
                "user_id": user["id"]
            }), 200

        return jsonify({
            "error": "Invalid email or password"
        }), 401

    finally:
        cursor.close()
        connection.close()