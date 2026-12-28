from django.urls import reverse

from .models import Booking, Notification


def notify(user, text, page):
    Notification.objects.create(user=user, message=text, link=reverse(page))


def booking_requested(booking):
    day = booking.slot.date.strftime("%b %d")
    notify(booking.slot.tutor, booking.student.get_full_name() + " requested a session on " + day + ".", "tutor_bookings")
    return "Booking sent. You will be notified when the tutor answers."


def booking_changed(booking, old_status):
    student = booking.student
    tutor = booking.slot.tutor
    when = booking.slot.date.strftime("%b %d") + " at " + booking.slot.start_time.strftime("%H:%M")
    if booking.status == Booking.CONFIRMED:
        notify(student, tutor.get_full_name() + " accepted your session on " + when + ".", "my_bookings")
        return "Booking confirmed."
    if booking.status == Booking.DONE:
        notify(student, "Your session with " + tutor.get_full_name() + " is done. You can review it now.", "my_bookings")
        return "Session marked as done."
    if booking.cancelled_by == "student":
        notify(tutor, student.get_full_name() + " cancelled the session on " + when + ".", "tutor_bookings")
        return "Booking cancelled."
    if old_status == Booking.PENDING:
        notify(student, tutor.get_full_name() + " rejected your session on " + when + ".", "my_bookings")
        if booking.slot.has_started():
            return "Booking rejected."
        return "Booking rejected. The time slot is open again."
    notify(student, tutor.get_full_name() + " cancelled your session on " + when + ".", "my_bookings")
    return "Booking cancelled. The time slot is open again."


def booking_changed_by_admin(booking):
    text = "An admin changed your session on " + booking.slot.date.strftime("%b %d") + " to " + booking.status + "."
    notify(booking.student, text, "my_bookings")
    notify(booking.slot.tutor, text, "tutor_bookings")


def session_reviewed(review):
    booking = review.booking
    notify(booking.slot.tutor, booking.student.get_full_name() + " rated your session " + str(review.rating) + " out of 5.", "tutor_dashboard")
    return "Thanks, your review was saved."


def tutor_approved(tutor):
    notify(tutor, "An admin approved your account. Students can find you and book your free times now.", "tutor_dashboard")
