from flask import Flask, render_template, request, redirect, session, url_for
import random
import qrcode

app = Flask(__name__)
app.secret_key = "metro"

users = {}          
bookings = []       

# Fare table
routes = {
    ("Central", "Egmore"):(3,10),
    ("Central", "Airport"):(20,50),
    ("Central", "Guindy"):(15,30),
    ("Egmore","Guindy"):(12,30),
    ("Egmore","Airport"):(18,45),
    ("Guindy","Airport"):(10,25)
}

@app.route('/')
def home():
    return render_template("index.html")

# Register
@app.route('/register', methods=["GET","POST"])
def register():
    if request.method=="POST":
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        mobile = request.form['mobile']

        users[mobile] = {
            "username": username,
            "email": email,
            "password": password
        }

        return redirect("/login")
    return render_template("register.html")

# Login OTP
@app.route('/login', methods=["GET","POST"])
def login():
    if request.method=="POST":
        mobile = request.form['mobile']
        if mobile in users:
            otp = random.randint(1000,9999)
            session['otp'] = str(otp)
            session['mobile'] = mobile
            print("OTP:", otp)
            return render_template("login.html", otp=otp)
    return render_template("login.html")

# OTP Verify
@app.route('/verify', methods=["POST"])
def verify():
    user_otp = request.form['otp']
    if user_otp == session['otp']:
        session['user'] = session['mobile']
        return redirect("/booking")
    return "Wrong OTP. Try Again"


# 🚇 Booking Page
@app.route('/booking', methods=["GET","POST"])
def booking():
    if 'user' not in session:
        return redirect("/login")

    if request.method=="POST":

        name = request.form['name']
        from_station = request.form['from']
        to_station = request.form['to']
        tickets = int(request.form['tickets'])

        km, fare = routes.get((from_station,to_station),(10,20))
        total = fare * tickets

        # Payment step க்கு session save
        session['name'] = name
        session['from'] = from_station
        session['to'] = to_station
        session['tickets'] = tickets
        session['total'] = total
        session['km'] = km
        session['fare'] = fare

        return redirect("/payment")

    return render_template("booking.html")


# 💳 Payment Page
@app.route('/payment', methods=["GET","POST"])
def payment():

    amount = session.get('total',0)

    # UPI QR code generate
    upi_id = "metro@upi"
    upi_link = f"upi://pay?pa={upi_id}&pn=MetroTicket&am={amount}&cu=INR"

    img = qrcode.make(upi_link)
    qr_path = "static/payment_qr.png"
    img.save(qr_path)

    if request.method == "POST":

        name = session['name']
        from_station = session['from']
        to_station = session['to']
        tickets = session['tickets']
        total = session['total']
        km = session['km']
        fare = session['fare']

        ticket_no = random.randint(10000,99999)
        seat_no = random.randint(1,60)

        booking_data = {
            "ticket_no": ticket_no,
            "name": name,
            "from": from_station,
            "to": to_station,
            "tickets": tickets,
            "total": total,
            "seat": seat_no
        }

        bookings.append(booking_data)

        return render_template(
            "ticket.html",
            name=name,
            from_station=from_station,
            to_station=to_station,
            tickets=tickets,
            total=total,
            ticket_no=ticket_no,
            seat_no=seat_no,
            qr=qr_path,
            km=km,
            fare=fare
        )

    return render_template("payment.html", amount=amount, qr=qr_path)

# 📜 Booking History
@app.route('/history')
def history():
    return render_template("history.html", data=bookings)


if __name__ == "__main__":
    app.run(debug=True)