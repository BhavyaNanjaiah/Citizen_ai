#!/usr/bin/env python3
"""Aarogya AI Module 1 local CLI prototype."""

from __future__ import annotations

import json
import re
import sys
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import aarogya_db


LOG_FILE = Path("aarogya_interactions.jsonl")
MESSAGE_FILE = Path("aarogya_messages.jsonl")


FACILITIES = [
    {
        "name": "Government Primary Health Centre",
        "type": "PHC",
        "location": "Sample Taluk",
        "village": "sample village",
        "distance_km": 4,
        "hours": "Monday to Saturday, 9 AM to 4 PM",
    },
    {
        "name": "Taluk Government Hospital",
        "type": "CHC",
        "location": "Sample Taluk",
        "village": "sample village",
        "distance_km": 12,
        "hours": "all days, 24 hours",
    },
]


TASK_KEYWORDS = {
    "appointment": [
        "appointment",
        "opd",
        "booking",
        "book",
        "register",
        "slot",
        "ನೇಮಕಾತಿ",
        "ಅಪಾಯಿಂಟ್ಮೆಂಟ್",
        "முன்பதிவு",
        "அப்பாயிண்ட்மென்ட்",
    ],
    "maternal": [
        "pregnancy",
        "pregnant",
        "mother",
        "antenatal",
        "delivery",
        "nutrition",
        "anc",
        "immunization",
        "immunisation",
        "vaccine",
        "child",
        "jsy",
        "pmmvy",
        "ಗರ್ಭ",
        "ಲಸಿಕೆ",
        "கர்ப்ப",
        "தடுப்பூசி",
    ],
    "scheme": [
        "scheme",
        "ayushman",
        "pmjay",
        "cmchis",
        "insurance",
        "benefit",
        "ಯೋಜನೆ",
        "ஆயுஷ்மான்",
        "திட்டம்",
    ],
    "hospital": [
        "hospital",
        "facility",
        "facilities",
        "centre",
        "center",
        "centres",
        "centers",
        "phc",
        "clinic",
        "treatment",
        "doctor",
        "where",
        "ಆಸ್ಪತ್ರೆ",
        "ಚಿಕಿತ್ಸೆ",
        "மருத்துவமனை",
        "சிகிச்சை",
    ],
}


MESSAGES = {
    "english": {
        "role": "Are you a citizen, health worker, or district officer?",
        "location": "Please tell me your village or taluk.",
        "scheme_q": "Please tell me your ration card type, annual family income, state, and whether your family is SECC listed.",
        "appointment_q": "Please tell me the facility, department, and preferred date.",
        "out": "I can only help with hospitals, health schemes, appointments, and maternal health. For anything else, please call 104 or visit your nearest PHC.",
        "uncertain": "Please contact your nearest PHC or call 104.",
    },
    "tamil": {
        "role": "நீங்கள் குடிமகனா, சுகாதார பணியாளரா, அல்லது மாவட்ட அதிகாரியா?",
        "location": "தயவு செய்து உங்கள் கிராமம் அல்லது தாலுகாவை சொல்லுங்கள்.",
        "scheme_q": "தயவு செய்து ரேஷன் கார்டு வகை, ஆண்டு குடும்ப வருமானம், மாநிலம், மற்றும் SECC பட்டியலில் உள்ளீர்களா என்பதை சொல்லுங்கள்.",
        "appointment_q": "தயவு செய்து மருத்துவமனை, துறை, மற்றும் விரும்பும் தேதியை சொல்லுங்கள்.",
        "out": "நான் மருத்துவமனைகள், சுகாதார திட்டங்கள், முன்பதிவுகள், மற்றும் தாய் நலன் பற்றி மட்டுமே உதவ முடியும். மற்ற விஷயங்களுக்கு 104-க்கு அழைக்கவும் அல்லது அருகிலுள்ள PHC-க்கு செல்லவும்.",
        "uncertain": "தயவு செய்து அருகிலுள்ள PHC-க்கு செல்லுங்கள் அல்லது 104-க்கு அழைக்கவும்.",
    },
    "kannada": {
        "role": "ನೀವು ನಾಗರಿಕರಾ, ಆರೋಗ್ಯ ಕಾರ್ಯಕರ್ತರಾ, ಅಥವಾ ಜಿಲ್ಲಾ ಅಧಿಕಾರಿಯಾ?",
        "location": "ದಯವಿಟ್ಟು ನಿಮ್ಮ ಗ್ರಾಮ ಅಥವಾ ತಾಲ್ಲೂಕನ್ನು ತಿಳಿಸಿ.",
        "scheme_q": "ದಯವಿಟ್ಟು ರೇಷನ್ ಕಾರ್ಡ್ ಪ್ರಕಾರ, ವಾರ್ಷಿಕ ಕುಟುಂಬ ಆದಾಯ, ರಾಜ್ಯ, ಮತ್ತು ನಿಮ್ಮ ಕುಟುಂಬ SECC ಪಟ್ಟಿಯಲ್ಲಿದೆಯೇ ಎಂದು ತಿಳಿಸಿ.",
        "appointment_q": "ದಯವಿಟ್ಟು ಆಸ್ಪತ್ರೆ, ವಿಭಾಗ, ಮತ್ತು ಬೇಕಾದ ದಿನಾಂಕವನ್ನು ತಿಳಿಸಿ.",
        "out": "ನಾನು ಆಸ್ಪತ್ರೆಗಳು, ಆರೋಗ್ಯ ಯೋಜನೆಗಳು, ಅಪಾಯಿಂಟ್ಮೆಂಟ್‌ಗಳು, ಮತ್ತು ತಾಯಿ ಆರೋಗ್ಯದ ಬಗ್ಗೆ ಮಾತ್ರ ಸಹಾಯ ಮಾಡಬಹುದು. ಇತರ ವಿಷಯಗಳಿಗೆ 104-ಕ್ಕೆ ಕರೆ ಮಾಡಿ ಅಥವಾ ಹತ್ತಿರದ PHC-ಗೆ ಭೇಟಿ ನೀಡಿ.",
        "uncertain": "ದಯವಿಟ್ಟು ಹತ್ತಿರದ PHC-ಗೆ ಭೇಟಿ ನೀಡಿ ಅಥವಾ 104-ಕ್ಕೆ ಕರೆ ಮಾಡಿ.",
    },
}


@dataclass
class Session:
    session_id: str
    user_type: str = "citizen"
    active_module: str = "module_1"
    detected_language: str = "english"
    location: str = ""
    mobile: str = ""
    pending_reminder_topic: str = ""
    pending_reminder_weeks: int = 0
    pending_appointment_facility: str = ""
    pending_appointment_department: str = ""
    pending_appointment_date: str = ""


def detect_language(text: str) -> str:
    if re.search(r"[\u0b80-\u0bff]", text):
        return "tamil"
    if re.search(r"[\u0c80-\u0cff]", text):
        return "kannada"
    return "english"


def classify_task(text: str) -> str | None:
    lowered = text.lower()
    for task, keywords in TASK_KEYWORDS.items():
        for keyword in keywords:
            item = keyword.lower()
            if len(item) <= 3 and item.isalnum():
                if re.search(rf"\b{re.escape(item)}\b", lowered):
                    return task
            elif item in lowered:
                return task
    return None


def log_interaction(session: Session, user_input: str, response: str) -> None:
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "session_id": session.session_id,
        "user_type": session.user_type,
        "module_used": session.active_module,
        "detected_language": session.detected_language,
        "location": session.location,
        "user_input": user_input,
        "response": response,
    }
    with LOG_FILE.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def nearest_facility(village: str) -> dict:
    facility = aarogya_db.nearest_facility(village)
    if facility:
        return {
            "name": facility["name"],
            "type": facility["facility_type"],
            "location": facility["taluk"],
            "village": facility["village"],
            "distance_km": facility["distance_km"],
            "hours": facility["hours"],
            "services": facility["services"],
            "phone": facility["phone"],
        }
    return FACILITIES[0]


def hospital_response(session: Session, user_input: str) -> str:
    text = user_input.lower()
    wants_list = any(word in text for word in ["facility", "facilities", "centre", "center", "centres", "centers", "available"])
    if wants_list:
        rows = aarogya_db.all_facilities()
        state = "Tamil Nadu" if "tamil" in text else "Karnataka" if "karnataka" in text else ""
        if state:
            rows = [row for row in rows if row["district"].lower() == state.lower()]
        if rows:
            summary = "; ".join(
                f"{row['facility_type']}: {row['name']} ({row['services']})"
                for row in rows[:8]
            )
            scope = f" in {state}" if state else ""
            return f"Facility centres{scope}: {summary}. For exact nearest centre and timings, call 104 or share your village/taluk."

    if not session.location:
        guessed = extract_location(user_input)
        if guessed:
            session.location = guessed
        else:
            return MESSAGES[session.detected_language]["location"]

    facility = nearest_facility(session.location)
    if session.detected_language == "tamil":
        return f"உங்கள் அருகிலுள்ள PHC {facility['name']} {facility['location']} பகுதியில் உள்ளது, {session.location} இலிருந்து {facility['distance_km']} கி.மீ. தொலைவில். இது {facility['hours']} திறந்திருக்கும்."
    if session.detected_language == "kannada":
        return f"ನಿಮ್ಮ ಹತ್ತಿರದ PHC {facility['name']} {facility['location']} ನಲ್ಲಿ ಇದೆ, {session.location} ಇಂದ {facility['distance_km']} ಕಿ.ಮೀ. ದೂರದಲ್ಲಿದೆ. ಇದು {facility['hours']} ತೆರೆದಿರುತ್ತದೆ."
    services = facility.get("services", "OPD and referral services")
    return f"Your nearest {facility['type']} is {facility['name']} in {facility['location']}, {facility['distance_km']} km from {session.location}. It is open {facility['hours']}. Services: {services}. For help call {facility.get('phone', '104')}."


def scheme_response(session: Session, user_input: str) -> str:
    text = user_input.lower()
    scheme_record = aarogya_db.find_scheme(user_input)
    has_income = bool(re.search(r"\b([0-9]+(?:\.[0-9]+)?)\s*(lakh|lac|lakhs|l)\b", text) or re.search(r"\b[0-9]{5,7}\b", text))
    has_state = any(state in text for state in ["tamil nadu", "karnataka", "தமிழ்நாடு", "கர்நாடக", "ಕರ್ನಾಟಕ"])
    has_card = "card" in text or "ration" in text or "ரேஷன்" in text or "ಕಾರ್ಡ್" in text
    if not (has_income and has_state and has_card):
        if scheme_record:
            return (
                f"{scheme_record['name']} ({scheme_record['code']}): {scheme_record['eligibility']} "
                f"Documents: {scheme_record['documents']} Next step: {scheme_record['next_step']}"
            )
        return MESSAGES[session.detected_language]["scheme_q"]

    income = parse_income_lakh(text)
    secc_listed = any(word in text for word in ["secc", "listed", "yes", "ஆம்", "ಹೌದು"])
    tamil_nadu = "tamil nadu" in text or "தமிழ்நாடு" in text
    mentions_cmchis = "cmchis" in text or "முதல்வர்" in text
    mentions_pmjay = "pmjay" in text or "ayushman" in text or "ஆயுஷ்மான்" in text

    if mentions_cmchis:
        eligible = tamil_nadu
        scheme = "CMCHIS"
        action = scheme_record["next_step"] if scheme_record else "visit the nearest government empanelled hospital with your ration card and Aadhaar card"
    elif mentions_pmjay:
        eligible = income is not None and income < 2.5 and secc_listed
        scheme = "AB-PMJAY"
        action = scheme_record["next_step"] if scheme_record else "visit the nearest PMJAY help desk with your Aadhaar card and ration card"
    else:
        eligible = income is not None and income < 2.5 and secc_listed
        scheme = "AB-PMJAY"
        action = scheme_record["next_step"] if scheme_record else "visit the nearest scheme help desk with your Aadhaar card and ration card"

    yes_no = {
        "english": ("are", "are not"),
        "tamil": ("தகுதியானவர்", "தகுதியற்றவர்"),
        "kannada": ("ಅರ್ಹರಾಗಿದ್ದೀರಿ", "ಅರ್ಹರಾಗಿಲ್ಲ"),
    }
    status = yes_no[session.detected_language][0 if eligible else 1]

    if session.detected_language == "tamil":
        return f"NHM திட்ட வழிகாட்டுதலின்படி, நீங்கள் {scheme} திட்டத்திற்கு {status}. உங்கள் அடுத்த படி: {action}."
    if session.detected_language == "kannada":
        return f"NHM ಕಾರ್ಯಕ್ರಮ ಮಾರ್ಗಸೂಚಿಯ ಪ್ರಕಾರ, ನೀವು {scheme} ಯೋಜನೆಗೆ {status}. ನಿಮ್ಮ ಮುಂದಿನ ಹಂತ: {action}."
    return f"Based on NHM programme guidance and what you told me, you {status} eligible for {scheme}. Your next step is to {action}."


def parse_income_lakh(text: str) -> float | None:
    lakh_match = re.search(r"\b([0-9]+(?:\.[0-9]+)?)\s*(?:lakh|lac|lakhs|l)\b", text)
    if lakh_match:
        return float(lakh_match.group(1))
    rupee_match = re.search(r"\b([0-9]{5,7})\b", text)
    if rupee_match:
        return int(rupee_match.group(1)) / 100000
    return None


def extract_mobile(text: str) -> str:
    match = re.search(r"(?:\+?91[\s-]?)?[6-9](?:[\s-]?\d){9}\b", text)
    if not match:
        return ""
    digits = re.sub(r"\D", "", match.group(0))
    mobile = digits[-10:] if len(digits) > 10 and digits.startswith("91") else digits
    return mobile if re.fullmatch(r"[6-9]\d{9}", mobile) else ""


def remember_mobile(session: Session, text: str) -> str:
    mobile = extract_mobile(text) or session.mobile
    if mobile:
        session.mobile = mobile
    return mobile


def mask_mobile(mobile: str) -> str:
    return f"{mobile[:2]}XXXX{mobile[-4:]}" if mobile else ""


def log_outgoing_message(session: Session, mobile: str, body: str, context: str) -> str:
    message_id = f"MSG-{uuid.uuid4().hex[:6].upper()}"
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "message_id": message_id,
        "session_id": session.session_id,
        "mobile": mobile,
        "body": body,
        "context": context,
        "status": "ready_to_send",
    }
    with MESSAGE_FILE.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    return message_id


def appointment_sms_body(booking_id: str, facility: str, department: str, preferred_date: str) -> str:
    return (
        f"Aarogya AI: OPD request {booking_id} recorded. Facility: {facility}. "
        f"Department: {department}. Date: {preferred_date}. Carry Aadhaar/health card "
        "for confirmation. Emergency: 108."
    )


def appointment_response(session: Session, user_input: str) -> str:
    text = user_input.lower()
    mobile = remember_mobile(session, user_input)
    facility_match = re.search(
        r"\b(?:at|in|near)\s+([a-zA-Z ]*?(?:phc|chc|hospital|clinic|health centre|medical college))(?=\s+(?:for|on|today|tomorrow|monday|tuesday|wednesday|thursday|friday|saturday|sunday|\d{4}-\d{2}-\d{2})|$)",
        user_input,
        re.IGNORECASE,
    )
    date_match = re.search(
        r"\b(today|tomorrow|monday|tuesday|wednesday|thursday|friday|saturday|sunday|\d{4}-\d{2}-\d{2}|\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?)\b",
        user_input,
        re.IGNORECASE,
    )
    department_options = [
        "general medicine",
        "obstetrics",
        "obg",
        "pediatrics",
        "paediatrics",
        "fever clinic",
        "fever",
        "general",
        "medicine",
        "opd",
    ]
    department = next((option.title() for option in department_options if option in text), "")
    facility = facility_match.group(1).strip() if facility_match else session.pending_appointment_facility
    department = department or session.pending_appointment_department
    preferred_date = date_match.group(1) if date_match else session.pending_appointment_date

    missing = []
    if not facility:
        missing.append("facility")
    if not department:
        missing.append("department")
    if not preferred_date:
        missing.append("preferred date")
    if not mobile:
        missing.append("mobile number")
    if missing:
        session.pending_appointment_facility = facility
        session.pending_appointment_department = department
        session.pending_appointment_date = preferred_date
        if session.detected_language == "tamil":
            return f"OPD முன்பதிவு செய்தியை அனுப்ப {', '.join(missing)} தேவை. தயவு செய்து 10 இலக்க மொபைல் எண்ணையும் பகிருங்கள்."
        if session.detected_language == "kannada":
            return f"OPD ನೇಮಕಾತಿ ಸಂದೇಶ ಕಳುಹಿಸಲು {', '.join(missing)} ಬೇಕಾಗಿದೆ. ದಯವಿಟ್ಟು 10 ಅಂಕಿಯ ಮೊಬೈಲ್ ಸಂಖ್ಯೆಯನ್ನೂ ಕಳುಹಿಸಿ."
        return f"I need the {', '.join(missing)} to create the OPD request and send the appointment message. Please share the missing details."

    booking_id = f"OPD-{uuid.uuid4().hex[:6].upper()}"
    message_id = log_outgoing_message(
        session,
        mobile,
        appointment_sms_body(booking_id, facility, department, preferred_date),
        "appointment",
    )
    session.pending_appointment_facility = ""
    session.pending_appointment_department = ""
    session.pending_appointment_date = ""
    if session.detected_language == "tamil":
        mobile_text = f" செய்தி {mask_mobile(mobile)} எண்ணுக்கு தயாராக உள்ளது. செய்தி எண் {message_id}."
        return f"உங்கள் OPD கோரிக்கை பதிவு செய்யப்பட்டது. குறிப்பு எண் {booking_id}. மருத்துவமனை: {facility}. துறை: {department}. தேதி: {preferred_date}.{mobile_text} உறுதிப்படுத்த உங்கள் ஆதார் அட்டை அல்லது சுகாதார அட்டையுடன் PHC கவுண்டருக்கு செல்லுங்கள்; அவசர நிலை என்றால் 108-க்கு அழைக்கவும்."
    if session.detected_language == "kannada":
        mobile_text = f" ಸಂದೇಶವು {mask_mobile(mobile)} ಸಂಖ್ಯೆಗೆ ಸಿದ್ಧವಾಗಿದೆ. ಸಂದೇಶ ಸಂಖ್ಯೆ {message_id}."
        return f"ನಿಮ್ಮ OPD ವಿನಂತಿ ದಾಖಲಿಸಲಾಗಿದೆ. ಉಲ್ಲೇಖ ಸಂಖ್ಯೆ {booking_id}. ಆಸ್ಪತ್ರೆ: {facility}. ವಿಭಾಗ: {department}. ದಿನಾಂಕ: {preferred_date}.{mobile_text} ದೃಢೀಕರಣಕ್ಕಾಗಿ ಆಧಾರ್ ಅಥವಾ ಆರೋಗ್ಯ ಕಾರ್ಡ್ ಜೊತೆಗೆ PHC ಕೌಂಟರ್‌ಗೆ ಭೇಟಿ ನೀಡಿ; ತುರ್ತು ಪರಿಸ್ಥಿತಿಯಲ್ಲಿ 108-ಕ್ಕೆ ಕರೆ ಮಾಡಿ."
    mobile_text = f" Appointment message {message_id} is ready for {mask_mobile(mobile)}."
    return f"Your OPD appointment request is recorded. Reference {booking_id}. Facility: {facility}. Department: {department}. Preferred date: {preferred_date}.{mobile_text} Please carry Aadhaar or your health card to the PHC counter for confirmation; for emergencies call 108."


def maternal_response(session: Session, user_input: str) -> str:
    text = user_input.lower()
    mobile = remember_mobile(session, user_input)
    week_match = re.search(r"\b(\d{1,2})\s*(?:week|weeks|வாரம்|ವಾರ|ವಾರಗಳು)\b", user_input, re.IGNORECASE)
    weeks = int(week_match.group(1)) if week_match else session.pending_reminder_weeks or 4
    topic_key = session.pending_reminder_topic or "ANC checkup"
    if any(word in text for word in ["immunization", "immunisation", "vaccine", "vaccination", "child", "தடுப்பூசி", "ಲಸಿಕೆ"]):
        topic_key = "Child immunization"
    elif any(word in text for word in ["jsy", "janani", "ಜನನಿ"]):
        topic_key = "JSY benefit"
    elif any(word in text for word in ["pmmvy", "instalment", "installment", "கಂತು", "ಕಂತು"]):
        topic_key = "PMMVY instalment"

    db_topic = aarogya_db.find_maternal_topic(user_input)
    if db_topic:
        topic_key = db_topic["topic"]

    immunization = aarogya_db.find_immunization(user_input)
    if immunization and topic_key == "Child immunization":
        guidance = (
            f"{immunization['vaccine']} is due: {immunization['due_age']}. "
            f"Purpose: {immunization['purpose']}. {immunization['notes']}"
        )
    elif db_topic:
        guidance = f"{db_topic['guidance']} Danger signs: {db_topic['danger_signs']} Next step: {db_topic['next_step']}"
    else:
        guidance = ""

    topics = {
        "english": {
            "ANC checkup": "ANC checkup",
            "Child immunization": "child immunization",
            "JSY benefit": "JSY benefit",
            "PMMVY instalment": "PMMVY instalment",
        },
        "tamil": {
            "ANC checkup": "ANC பரிசோதனை",
            "Child immunization": "குழந்தை தடுப்பூசி",
            "JSY benefit": "JSY நலன்",
            "PMMVY instalment": "PMMVY தவணை",
        },
        "kannada": {
            "ANC checkup": "ANC ತಪಾಸಣೆ",
            "Child immunization": "ಮಕ್ಕಳ ಲಸಿಕೆ",
            "JSY benefit": "JSY ಸೌಲಭ್ಯ",
            "PMMVY instalment": "PMMVY ಕಂತು",
        },
    }
    topic = topics[session.detected_language][topic_key]
    wants_reminder = bool(
        session.pending_reminder_topic
        or mobile
        or any(word in text for word in ["reminder", "remind", "sms", "message", "notify"])
    )
    if not wants_reminder:
        if guidance:
            return guidance
        return f"{topic}: Please visit your nearest PHC or contact ASHA/ANM for the next due service. Call 108 for danger signs."

    if not mobile:
        session.pending_reminder_topic = topic_key
        session.pending_reminder_weeks = weeks
        if session.detected_language == "tamil":
            return f"{topic} நினைவூட்டலை பதிவு செய்ய 10 இலக்க மொபைல் எண்ணை அனுப்புங்கள். உதாரணம்: 9876543210."
        if session.detected_language == "kannada":
            return f"{topic} ನೆನಪನ್ನು ದಾಖಲಿಸಲು 10 ಅಂಕಿಯ ಮೊಬೈಲ್ ಸಂಖ್ಯೆಯನ್ನು ಕಳುಹಿಸಿ. ಉದಾಹರಣೆ: 9876543210."
        extra = f" {guidance}" if guidance else ""
        return f"Please send the user's 10 digit mobile number to save the {topic} reminder. Example: 9876543210.{extra}"

    reminder_id = f"REM-{uuid.uuid4().hex[:6].upper()}"
    session.pending_reminder_topic = ""
    session.pending_reminder_weeks = 0
    if session.detected_language == "tamil":
        return f"NHM திட்ட வழிகாட்டுதலின்படி, {topic} தொடர்பான அடுத்த சேவை {weeks} வாரங்களில் உள்ளது. 2 நாட்களுக்கு முன் {mask_mobile(mobile)} எண்ணுக்கு நினைவூட்டல் அனுப்ப பதிவு செய்யப்பட்டது. குறிப்பு எண் {reminder_id}. அதிக இரத்தப்போக்கு, கடுமையான வயிற்று வலி, மயக்கம், அல்லது குழந்தைக்கு அதிக காய்ச்சல் இருந்தால் உடனே 108-க்கு அழைக்கவும்."
    if session.detected_language == "kannada":
        return f"NHM ಕಾರ್ಯಕ್ರಮ ಮಾರ್ಗಸೂಚಿಯ ಪ್ರಕಾರ, {topic} ಸಂಬಂಧಿಸಿದ ಮುಂದಿನ ಸೇವೆ {weeks} ವಾರಗಳಲ್ಲಿ ಇದೆ. 2 ದಿನಗಳ ಮೊದಲು {mask_mobile(mobile)} ಸಂಖ್ಯೆಗೆ ನೆನಪಿನ ಸಂದೇಶ ಕಳುಹಿಸಲು ದಾಖಲಿಸಲಾಗಿದೆ. ಉಲ್ಲೇಖ ಸಂಖ್ಯೆ {reminder_id}. ಭಾರೀ ರಕ್ತಸ್ರಾವ, ತೀವ್ರ ಹೊಟ್ಟೆ ನೋವು, ಮೂರ್ಛೆ, ಅಥವಾ ಮಗುವಿಗೆ ಹೆಚ್ಚು ಜ್ವರ ಇದ್ದರೆ ತಕ್ಷಣ 108-ಕ್ಕೆ ಕರೆ ಮಾಡಿ."
    guidance_text = f" {guidance}" if guidance else ""
    return f"Your next {topic} service is due in {weeks} weeks under NHM programme guidance. I saved reminder {reminder_id}; it is queued for {mask_mobile(mobile)} 2 days before the visit.{guidance_text} If there is heavy bleeding, severe abdominal pain, fainting, or high fever in the child, call 108 immediately."


def extract_location(text: str) -> str:
    match = re.search(r"\b(?:from|in|near|village|taluk)\s+([a-zA-Z ]{3,40})", text, re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return ""


def handle_input(session: Session, user_input: str) -> str:
    if session.detected_language == "english":
        session.detected_language = detect_language(user_input)

    mobile_only = bool(extract_mobile(user_input)) and not re.sub(r"[\d\s+()-]", "", user_input).strip()
    has_pending_appointment = any(
        [
            session.pending_appointment_facility,
            session.pending_appointment_department,
            session.pending_appointment_date,
        ]
    )
    if mobile_only and has_pending_appointment:
        task = "appointment"
    elif mobile_only and session.pending_reminder_topic:
        task = "maternal"
    else:
        task = classify_task(user_input)
    if task == "hospital":
        response = hospital_response(session, user_input)
    elif task == "scheme":
        response = scheme_response(session, user_input)
    elif task == "appointment":
        response = appointment_response(session, user_input)
    elif task == "maternal":
        response = maternal_response(session, user_input)
    else:
        immunization = aarogya_db.find_immunization(user_input)
        faq = aarogya_db.find_faq(user_input)
        scheme = aarogya_db.find_scheme(user_input)
        maternal = aarogya_db.find_maternal_topic(user_input)
        if immunization:
            response = (
                f"{immunization['vaccine']} is due: {immunization['due_age']}. "
                f"Purpose: {immunization['purpose']}. {immunization['notes']}"
            )
        elif scheme:
            response = (
                f"{scheme['name']} ({scheme['code']}): {scheme['eligibility']} "
                f"Documents: {scheme['documents']} Next step: {scheme['next_step']}"
            )
        elif maternal:
            response = f"{maternal['guidance']} Danger signs: {maternal['danger_signs']} Next step: {maternal['next_step']}"
        elif faq:
            response = faq["answer"]
        else:
            response = MESSAGES[session.detected_language]["out"]

    log_interaction(session, user_input, response)
    return response


def run_demo() -> None:
    session = Session(session_id=str(uuid.uuid4()))
    examples = [
        "Where is the nearest PHC from sample village?",
        "Am I eligible for Ayushman PMJAY? ration card, income 2 lakh, Tamil Nadu, SECC listed yes",
        "I want to book OPD appointment at PHC for general medicine tomorrow",
        "I am pregnant and need ANC checkup reminder",
    ]
    print("Aarogya AI Module 1 demo")
    print(f"Session: {session.session_id}")
    for example in examples:
        print(f"Citizen> {example}")
        print(f"Aarogya> {handle_input(session, example)}")


def main() -> None:
    if len(sys.argv) > 1:
        if sys.argv[1] == "--demo":
            run_demo()
            return
        if sys.argv[1] == "--ask" and len(sys.argv) > 2:
            session = Session(session_id=str(uuid.uuid4()))
            user_input = " ".join(sys.argv[2:]).strip()
            print(handle_input(session, user_input))
            return
        print("Usage: python3 aarogya_module1.py [--demo | --ask \"your question\"]")
        return

    session = Session(session_id=str(uuid.uuid4()))
    print("Aarogya AI Module 1 is running. Type 'exit' to quit.")
    print("Try: Where is the nearest PHC from sample village?")
    print(f"Session: {session.session_id}")

    while True:
        try:
            user_input = input("Citizen> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if user_input.lower() in {"exit", "quit"}:
            break
        if not user_input:
            continue
        print(f"Aarogya> {handle_input(session, user_input)}")


if __name__ == "__main__":
    main()
