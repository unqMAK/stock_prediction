from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# Configure SQLAlchemy
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///messages.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Define Message model
class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100))
    subject = db.Column(db.String(100))
    message = db.Column(db.Text)

# Route for contact form
@app.route('/contact', methods=['POST'])
def contact():
    # Retrieve form data
    name = request.form['name']
    email = request.form['email']
    subject = request.form['subject']
    message = request.form['message']

    # Save data to the database
    new_message = Message(name=name, email=email, subject=subject, message=message)
    db.session.add(new_message)
    db.session.commit()

    return 'Your message has been sent. Thank you!'

if __name__ == '__main__':
    app.run(debug=True)
