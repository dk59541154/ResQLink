from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

# MySQL database connection
def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "resqlink")
    )


# Test backend
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "message": "ResQLink Backend is running!"
    })


# Create emergency request
@app.route("/api/requests", methods=["POST"])
def create_request():
    data = request.get_json(silent=True) or {}

    patient_name = data.get("patientName", "").strip()
    phone = data.get("phone", "").strip()
    pickup = data.get("pickup", "").strip()
    emergency_type = data.get("emergencyType", "Other")
    details = data.get("details", "")

    if not patient_name or not phone or not pickup:
        return jsonify({
            "error": "Name, phone and pickup location are required"
        }), 400

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        sql = """
        INSERT INTO emergency_requests
        (patient_name, phone, pickup_location,
         emergency_type, details, status)
        VALUES (%s, %s, %s, %s, %s, %s)
        """

        values = (
            patient_name,
            phone,
            pickup,
            emergency_type,
            details,
            "Pending"
        )

        cursor.execute(sql, values)
        connection.commit()

        request_id = cursor.lastrowid

        return jsonify({
            "message": "Emergency request created successfully",
            "requestId": request_id,
            "status": "Pending"
        }), 201

    finally:
        cursor.close()
        connection.close()


# Get all emergency requests
@app.route("/api/requests", methods=["GET"])
def get_requests():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT * FROM emergency_requests
            ORDER BY created_at DESC
        """)

        requests = cursor.fetchall()

        for item in requests:
            if item.get("created_at"):
                item["created_at"] = item["created_at"].isoformat()

        return jsonify(requests)

    finally:
        cursor.close()
        connection.close()


# Update request status
@app.route("/api/requests/<int:request_id>/status",
           methods=["PATCH"])
def update_status(request_id):
    data = request.get_json(silent=True) or {}
    status = data.get("status")

    allowed_statuses = [
        "Pending",
        "Assigned",
        "On the Way",
        "Completed",
        "Cancelled"
    ]

    if status not in allowed_statuses:
        return jsonify({"error": "Invalid status"}), 400

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            UPDATE emergency_requests
            SET status = %s
            WHERE id = %s
        """, (status, request_id))

        connection.commit()

        if cursor.rowcount == 0:
            return jsonify({"error": "Request not found"}), 404

        return jsonify({
            "message": "Status updated successfully",
            "requestId": request_id,
            "status": status
        })

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    app.run(debug=True, port=5000)
