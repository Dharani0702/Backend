from flask import Flask, request, jsonify
from db import get_connection
from auth import auth


app = Flask(__name__)


@app.route("/api/reports/<int:report_id>", methods=["DELETE"])
def delete_report(report_id):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM reports WHERE id=%s",
        (report_id,)
    )

    connection.commit()
    deleted = cursor.rowcount

    cursor.close()
    connection.close()

    if deleted == 0:
        return jsonify({"error": "Report not found"}), 404

    return jsonify({"message": "Report deleted successfully"}), 200

app.register_blueprint(auth, url_prefix="/api/auth")


if __name__ == "__main__":
    app.run(port=5000, debug=True)