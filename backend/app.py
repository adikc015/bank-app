from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import time
from flask_cors import CORS


app = Flask(__name__)
CORS(app)

time.sleep(10)

app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://root:Adi12345@localhost:3306/bank_db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class Account(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    acc_no = db.Column(db.String(20), unique=True)
    name = db.Column(db.String(100))
    balance = db.Column(db.Float)
    aadhaar = db.Column(db.String(20))
    pan = db.Column(db.String(20))
    phone = db.Column(db.String(15))
    salary = db.Column(db.Float)
    acc_type = db.Column(db.String(20))



with app.app_context():
    db.create_all()

VALID_USERS = ["user1", "user2", "user3", "user4", "user5"]

@app.route("/")
def home():
    return {"msg": "Bank API running"}


@app.route("/login", methods=["POST"])
def login():
    user = request.json.get("user_id")
    if user in VALID_USERS:
        return jsonify({"msg": "Login success"})
    return jsonify({"msg": "Invalid user"}), 401


@app.route("/accounts", methods=["POST"])
def create_account():
    try:
        data = request.json
        print("Incoming:", data)

        acc = Account(
            acc_no=data.get("acc_no"),
            name=data.get("name"),
            balance=float(data.get("balance")),
            aadhaar=data.get("aadhaar"),
            pan=data.get("pan"),
            phone=data.get("phone"),
            salary=float(data.get("salary")),
            acc_type=data.get("acc_type")
        )

        db.session.add(acc)
        db.session.commit()

        return {"msg": "Account created"}

    except Exception as e:
        print("ERROR:", e)
        return {"error": str(e)}, 500


@app.route("/accounts", methods=["GET"])
def get_accounts():
    accounts = Account.query.all()
    return jsonify([
        {
            "acc_no": a.acc_no,
            "name": a.name,
            "balance": a.balance,
            "type": a.acc_type
        } for a in accounts
    ])

@app.route("/accounts/<acc_no>", methods=["PUT"])
def update_balance(acc_no):
    acc = Account.query.filter_by(acc_no=acc_no).first()
    if not acc:
        return jsonify({"msg": "Not found"}), 404

    acc.balance = request.json.get("balance", acc.balance)
    db.session.commit()
    return jsonify({"msg": "Updated"})


@app.route("/accounts/<acc_no>", methods=["DELETE"])
def delete_account(acc_no):
    acc = Account.query.filter_by(acc_no=acc_no).first()
    if not acc:
        return jsonify({"msg": "Not found"}), 404

    db.session.delete(acc)
    db.session.commit()
    return jsonify({"msg": "Deleted"})


@app.route("/loan/<acc_no>")
def loan(acc_no):
    acc = Account.query.filter_by(acc_no=acc_no).first()
    if not acc:
        return jsonify({"msg": "Not found"}), 404

    eligible = acc.salary >= 30000
    return jsonify({
        "acc_no": acc_no,
        "loan_eligible": eligible
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
