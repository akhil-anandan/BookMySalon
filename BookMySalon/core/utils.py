from datetime import datetime, timedelta, time
from core.models import Appointment, AppointmentService

# ===============================
# SALON WORKING HOURS
# ===============================
OPEN_TIME = time(10, 0)    # 10:00 AM
CLOSE_TIME = time(20, 0)   # 08:00 PM
SLOT_INTERVAL = 15         # minutes


# ===============================
# GENERATE ALL TIME SLOTS
# ===============================
def generate_all_slots():
    slots = []

    current = datetime.combine(datetime.today(), OPEN_TIME)
    end = datetime.combine(datetime.today(), CLOSE_TIME)

    while current < end:
        slots.append(current.time())
        current += timedelta(minutes=SLOT_INTERVAL)

    return slots


# ===============================
# GET BLOCKED SLOTS
# ===============================
def get_blocked_slots(salon, appointment_date):
    blocked = []

    appointments = Appointment.objects.filter(
        salon=salon,
        date=appointment_date,
        status__in=["PENDING", "CONFIRMED"]
    )

    for appt in appointments:
        services = AppointmentService.objects.filter(appointment=appt)

        total_duration = sum(
            service.service.duration for service in services
        )

        start_dt = datetime.combine(appointment_date, appt.time)
        end_dt = start_dt + timedelta(minutes=total_duration)

        current = start_dt
        while current < end_dt:
            blocked.append(current.time())
            current += timedelta(minutes=SLOT_INTERVAL)

    return blocked


# ===============================
# GET AVAILABLE SLOTS
# ===============================
def get_available_slots(salon, appointment_date):
    all_slots = generate_all_slots()
    blocked_slots = get_blocked_slots(salon, appointment_date)

    return [
        slot for slot in all_slots
        if slot not in blocked_slots
    ]
