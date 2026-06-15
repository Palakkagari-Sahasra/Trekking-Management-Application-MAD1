from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    email = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    role = db.Column(
        db.String(20),
        nullable=False
    )

    approval_status = db.Column(
        db.String(20),
        nullable=False,
        default="Approved"
    )

    is_blacklisted = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    bookings = db.relationship(
        "Booking",
        backref="user",
        lazy=True
    )

    staff_assignments = db.relationship(
        "TrekStaffAssignment",
        backref="staff",
        lazy=True
    )

    def __repr__(self):
        return f"<User {self.username}>"



class Trek(db.Model):
    __tablename__ = "treks"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(
        db.String(100),
        nullable=False
    )

    location = db.Column(
        db.String(100),
        nullable=False
    )

    difficulty = db.Column(
        db.String(20),
        nullable=False
    )

    duration = db.Column(
        db.Integer,
        nullable=False
    )

    available_slots = db.Column(
        db.Integer,
        nullable=False
    )

    start_date = db.Column(
        db.Date,
        nullable=False
    )

    end_date = db.Column(
        db.Date,
        nullable=False
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="Open"
    )

    description = db.Column(
        db.Text,
        nullable=True
    )

    bookings = db.relationship(
        "Booking",
        backref="trek",
        lazy=True
    )

    staff_assignments = db.relationship(
        "TrekStaffAssignment",
        backref="trek",
        lazy=True
    )

    def __repr__(self):
        return f"<Trek {self.name}>"



class Booking(db.Model):
    __tablename__ = "bookings"

    __table_args__ = (
        db.UniqueConstraint(
            "user_id",
            "trek_id",
            name="unique_user_trek_booking"
        ),
    )

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    trek_id = db.Column(
        db.Integer,
        db.ForeignKey("treks.id"),
        nullable=False
    )

    booking_date = db.Column(
        db.Date,
        nullable=False
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="Booked"
    )

    def __repr__(self):
        return f"<Booking {self.id}>"



class TrekStaffAssignment(db.Model):
    __tablename__ = "trek_staff_assignments"

    __table_args__ = (
        db.UniqueConstraint(
            "staff_id",
            "trek_id",
            name="unique_staff_trek"
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    
    staff_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    trek_id = db.Column(
        db.Integer,
        db.ForeignKey("treks.id"),
        nullable=False
    )

    def __repr__(self):
        return f"<Assignment Staff:{self.staff_id} Trek:{self.trek_id}>"