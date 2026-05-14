#!/usr/bin/env python3
"""SQLite data store for Aarogya Module 1."""

from __future__ import annotations

import sqlite3
import re
from pathlib import Path


DB_PATH = Path(__file__).resolve().with_name("aarogya_data.db")


SCHEMA = """
CREATE TABLE IF NOT EXISTS facilities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    facility_type TEXT NOT NULL,
    village TEXT NOT NULL,
    taluk TEXT NOT NULL,
    district TEXT NOT NULL,
    distance_km REAL NOT NULL,
    hours TEXT NOT NULL,
    services TEXT NOT NULL,
    phone TEXT NOT NULL DEFAULT '104'
);

CREATE TABLE IF NOT EXISTS schemes (
    code TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    states TEXT NOT NULL,
    keywords TEXT NOT NULL,
    eligibility TEXT NOT NULL,
    documents TEXT NOT NULL,
    next_step TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS maternal_guidance (
    topic TEXT PRIMARY KEY,
    keywords TEXT NOT NULL,
    guidance TEXT NOT NULL,
    danger_signs TEXT NOT NULL,
    next_step TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS immunization_schedule (
    vaccine TEXT PRIMARY KEY,
    due_age TEXT NOT NULL,
    purpose TEXT NOT NULL,
    notes TEXT NOT NULL,
    keywords TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS faq (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT NOT NULL,
    keywords TEXT NOT NULL,
    answer TEXT NOT NULL
);
"""


FACILITIES = [
    (
        "Government Primary Health Centre",
        "PHC",
        "sample village",
        "Sample Taluk",
        "Sample District",
        4,
        "Monday to Saturday, 9 AM to 4 PM",
        "OPD, fever clinic, ANC checkup, immunization, basic medicines, referrals",
        "104",
    ),
    (
        "Taluk Government Hospital",
        "CHC",
        "sample village",
        "Sample Taluk",
        "Sample District",
        12,
        "all days, 24 hours",
        "24x7 emergency care, delivery care, inpatient care, lab services, referrals",
        "104",
    ),
    (
        "District Government Hospital",
        "District hospital",
        "sample village",
        "Sample Taluk",
        "Sample District",
        31,
        "all days, 24 hours",
        "specialist OPD, emergency, surgery, obstetrics, pediatrics, diagnostics",
        "104",
    ),
    (
        "Tamil Nadu Health Sub Centre",
        "HSC",
        "rural habitation",
        "Block/Taluk",
        "Tamil Nadu",
        2,
        "Village outreach timings as announced by VAO/ASHA/VHN",
        "Village Health Nurse services, antenatal follow-up, immunization session support, NCD follow-up, basic health education",
        "104",
    ),
    (
        "Tamil Nadu Urban Primary Health Centre",
        "UPHC",
        "urban ward",
        "Corporation/Municipality",
        "Tamil Nadu",
        3,
        "Usually daytime OPD; check local corporation notice",
        "Urban OPD, NCD screening, maternal and child health, immunization, basic lab/referral",
        "104",
    ),
    (
        "Tamil Nadu Government Primary Health Centre",
        "PHC",
        "rural village",
        "Block/Taluk",
        "Tamil Nadu",
        5,
        "Usually Monday to Saturday daytime OPD",
        "OPD, ANC, immunization, family welfare, fever clinic, NCD medicines, referrals, public health field work",
        "104",
    ),
    (
        "Tamil Nadu Government Hospital / Taluk Hospital",
        "Taluk hospital",
        "taluk headquarters",
        "Taluk",
        "Tamil Nadu",
        15,
        "Emergency usually 24 hours; OPD timings vary",
        "General medicine, obstetrics, pediatrics, emergency care, basic surgery, lab, inpatient care, referrals",
        "104",
    ),
    (
        "Tamil Nadu District Headquarters Hospital",
        "District hospital",
        "district headquarters",
        "District",
        "Tamil Nadu",
        30,
        "Emergency 24 hours; OPD timings vary",
        "Specialist OPD, emergency, trauma stabilization, obstetrics, pediatrics, diagnostics, inpatient care",
        "104",
    ),
    (
        "CMCHIS / PMJAY Help Desk at Empanelled Hospital",
        "Insurance help desk",
        "empanelled hospital",
        "Tamil Nadu",
        "Tamil Nadu",
        20,
        "Hospital working hours; emergency desk may be 24 hours",
        "Eligibility verification, e-card/help desk support, package guidance, preauthorization support",
        "1800 425 3993",
    ),
    (
        "Karnataka Health Sub Centre",
        "HSC",
        "rural habitation",
        "Taluk",
        "Karnataka",
        2,
        "Village outreach timings as announced by ASHA/ANM",
        "ANM services, ANC follow-up, immunization session support, family welfare, health education",
        "104",
    ),
    (
        "Karnataka Primary Health Centre",
        "PHC",
        "rural village",
        "Taluk",
        "Karnataka",
        5,
        "Usually daytime OPD; some PHCs provide 24x7 delivery or emergency stabilization",
        "OPD, ANC, immunization, NCD screening, basic medicines, public health services, referrals",
        "104",
    ),
    (
        "Karnataka Community Health Centre",
        "CHC",
        "block/taluk area",
        "Taluk",
        "Karnataka",
        12,
        "Emergency usually 24 hours; OPD timings vary",
        "Referral care, delivery services, basic emergency care, inpatient services, lab, national programmes",
        "104",
    ),
    (
        "Karnataka Taluk Hospital",
        "Taluk hospital",
        "taluk headquarters",
        "Taluk",
        "Karnataka",
        18,
        "Emergency usually 24 hours; OPD timings vary",
        "General specialists, obstetrics, pediatrics, surgery, emergency care, diagnostics, referrals",
        "104",
    ),
    (
        "Karnataka District Hospital",
        "District hospital",
        "district headquarters",
        "District",
        "Karnataka",
        35,
        "Emergency 24 hours; OPD timings vary",
        "Specialist OPD, emergency care, maternity care, pediatrics, diagnostics, inpatient care, AB-ArK support",
        "104",
    ),
    (
        "AB-ArK / SAST Help Desk at Empanelled Hospital",
        "Insurance help desk",
        "empanelled hospital",
        "Karnataka",
        "Karnataka",
        20,
        "Hospital working hours; emergency desk may be 24 hours",
        "Ayushman Bharat-Arogya Karnataka eligibility, AB-ArK ID/e-card support, package and referral guidance",
        "104",
    ),
]


SCHEMES = [
    (
        "AB-PMJAY",
        "Ayushman Bharat Pradhan Mantri Jan Arogya Yojana",
        "India",
        "ayushman,pmjay,ab-pmjay,insurance,scheme,benefit,card",
        "National health assurance for eligible beneficiary families under PM-JAY/state implementation rules; entitlement is verified at PMJAY/SHA help desks.",
        "Aadhaar card, ration card or family ID, mobile number, ABHA/Ayushman card if available, and previous medical records.",
        "Visit the nearest PMJAY help desk or government empanelled hospital to verify eligibility and generate or use the e-card.",
    ),
    (
        "CMCHIS",
        "Chief Minister's Comprehensive Health Insurance Scheme",
        "Tamil Nadu",
        "cmchis,chief minister,insurance,tamil nadu,scheme,benefit",
        "Tamil Nadu state health insurance for eligible families; used for approved procedures/packages in empanelled government and private hospitals.",
        "Ration card, Aadhaar card, income certificate or eligibility proof if asked, mobile number, CMCHIS smart card/e-card if available, and medical records.",
        "Visit a CMCHIS help desk or empanelled hospital. Toll-free support: 1800 425 3993.",
    ),
    (
        "IKNK-48",
        "Innuyir Kappom - Nammai Kaakkum 48",
        "Tamil Nadu",
        "innuyir,kappom,kaakkum,48,accident,trauma,road accident,emergency",
        "For road accident victims within Tamil Nadu limits; designed for emergency lifesaving care during the first 48 hours at enlisted hospitals, irrespective of CMCHIS eligibility.",
        "Patient identity if available, accident details, police/ambulance details if available; treatment should not be delayed for documents in emergency.",
        "Call 108 after a road accident or go to the nearest enlisted emergency hospital. Ask the casualty desk about IKNK-48/Nammai Kaakkum 48 coverage.",
    ),
    (
        "MTM",
        "Makkalai Thedi Maruthuvam",
        "Tamil Nadu",
        "makkalai thedi maruthuvam,mtm,ncd,diabetes,hypertension,home medicine,doorstep",
        "Tamil Nadu doorstep health service focus for eligible people needing NCD screening/follow-up, medicines and care continuity through local public health teams.",
        "Aadhaar or local ID if asked, health records, prescription, NCD card/book, mobile number.",
        "Contact the Village Health Nurse/PHC/UPHC or call 104 for local enrolment and medicine follow-up.",
    ),
    (
        "DMMBS",
        "Dr. Muthulakshmi Reddy Maternity Benefit Scheme",
        "Tamil Nadu",
        "muthulakshmi,maternity benefit,pregnancy,cash assistance,mother,benefit",
        "Tamil Nadu maternity benefit support for eligible pregnant women registered through public health channels, subject to state rules and instalment conditions.",
        "MCP/PICME registration details, Aadhaar, bank account details, ANC records, ration card/family details if asked.",
        "Register pregnancy early with VHN/PHC and ask about instalment status at the PHC or local health office.",
    ),
    (
        "AMMA-BABY-KIT",
        "Amma Baby Care Kit",
        "Tamil Nadu",
        "amma baby kit,baby care kit,newborn,delivery kit",
        "Newborn support kit linked to eligible deliveries in government health facilities as per Tamil Nadu programme rules.",
        "Mother's hospital records, delivery records, MCP card, Aadhaar or local ID if asked.",
        "Ask the maternity ward, VHN, or PHC after delivery in a government facility.",
    ),
    (
        "TN-108",
        "Tamil Nadu 108 Emergency Ambulance",
        "Tamil Nadu",
        "108,ambulance,emergency,accident,delivery,trauma",
        "Emergency transport and response service for accidents, pregnancy emergencies, serious illness, and life-threatening situations.",
        "No document should delay emergency call. Share location, patient condition, and contact number.",
        "Call 108 immediately for emergency ambulance support.",
    ),
    (
        "TN-104",
        "Tamil Nadu 104 Health Helpline",
        "Tamil Nadu",
        "104,helpline,health advice,complaint,information",
        "Public health information and guidance helpline for non-emergency health service questions.",
        "No fixed documents; share district, village/ward, issue, and contact number.",
        "Call 104 for health service information, PHC guidance, or non-emergency support.",
    ),
    (
        "AB-ARK",
        "Ayushman Bharat - Arogya Karnataka",
        "Karnataka",
        "ab-ark,abark,arogya karnataka,ayushman bharat karnataka,sast,insurance,scheme",
        "Karnataka's integrated Ayushman Bharat and Arogya Karnataka assurance scheme; eligibility/entitlement is verified using state/national databases and Aadhaar/PDS linkage.",
        "Aadhaar card, ration card/PDS details, mobile number, AB-ArK/Ayushman card if available, referral/medical records if needed.",
        "Visit an AB-ArK/SAST help desk at a government or empanelled hospital for eligibility, AB-ArK ID, referral and package guidance.",
    ),
    (
        "KASS",
        "Karnataka Arogya Sanjeevini Scheme",
        "Karnataka",
        "kass,karnataka arogya sanjeevini,government employee,cashless,kgid,ddo",
        "Cashless medical service scheme for eligible Karnataka state government employees and dependent family members at registered healthcare centres.",
        "KGID number, DDO e-signed copy/approval, employee and dependent details, Aadhaar if asked, and hospital records.",
        "Apply/verify through the employee's DDO/office and use registered KASS healthcare centres for cashless services.",
    ),
    (
        "JSS-KA",
        "Jyothi Sanjeevini Scheme",
        "Karnataka",
        "jyothi sanjeevini,jss,karnataka government employee,tertiary care,emergency care",
        "Health assurance for Karnataka government employees/dependants for tertiary and emergency care through empanelled super-speciality hospitals; newer KASS processes may apply for employees.",
        "Employee ID/KGID details, department/office details, Aadhaar if asked, referral/clinical records, dependent proof.",
        "Contact the SAST/help desk or employee department/DDO for current eligibility and empanelled hospital process.",
    ),
    (
        "VAS-KA",
        "Vajpayee Arogyashree / SAST tertiary care support",
        "Karnataka",
        "vajpayee arogyashree,vajpayee,arogyashree,sast,bpl,tertiary care",
        "Karnataka tertiary care assurance lineage for eligible poor/BPL families, now generally handled through SAST and AB-ArK processes.",
        "Aadhaar, ration card/BPL/PDS details, medical records, mobile number, referral documents if asked.",
        "Visit government hospital or SAST/AB-ArK help desk to check current package eligibility and referral process.",
    ),
    (
        "KA-108",
        "Karnataka 108 Emergency Ambulance",
        "Karnataka",
        "108,ambulance,karnataka,emergency,accident,delivery,trauma",
        "Emergency ambulance support for serious illness, accident, pregnancy emergency and life-threatening situations.",
        "No document should delay emergency call. Share exact location, patient condition, landmark and contact number.",
        "Call 108 immediately for ambulance support.",
    ),
    (
        "KA-104",
        "Karnataka 104 Arogya Vani Health Helpline",
        "Karnataka",
        "104,arogya vani,health helpline,karnataka,advice,information",
        "Health information and guidance helpline for non-emergency health questions and service navigation.",
        "No fixed documents; share district, taluk, issue and contact number.",
        "Call 104 for health guidance or service information.",
    ),
    (
        "JSSK",
        "Janani Shishu Suraksha Karyakram",
        "India",
        "jssk,janani shishu,free delivery,newborn,pregnancy,transport",
        "Supports free and cashless services for pregnant women and sick newborns/infants in public health institutions as per programme norms.",
        "MCP card, Aadhaar or local ID if asked, referral slip, ANC/delivery/newborn records.",
        "Ask the PHC, government hospital maternity ward, ASHA/ANM about free delivery, drugs, diagnostics, diet and transport support.",
    ),
    (
        "RBSK",
        "Rashtriya Bal Swasthya Karyakram",
        "India",
        "rbsk,child health,school health,anganwadi,defects,diseases,development delay",
        "Child health screening and early intervention for children through Anganwadi/school/mobile health teams and District Early Intervention Centres.",
        "Child ID/school or Anganwadi details, immunization card, previous medical records, parent contact number.",
        "Contact Anganwadi worker, school health team, PHC, or District Early Intervention Centre.",
    ),
    (
        "JSY",
        "Janani Suraksha Yojana",
        "India",
        "jsy,janani,pregnancy,delivery,mother,benefit",
        "For eligible pregnant women using institutional delivery services as per state and NHM rules; benefit amount and conditions can vary by state/category.",
        "MCP card, Aadhaar card, bank account details, ANC records, and local health worker details.",
        "Contact your ASHA/ANM or nearest PHC to verify benefit status and submit required documents.",
    ),
    (
        "PMMVY",
        "Pradhan Mantri Matru Vandana Yojana",
        "India",
        "pmmvy,matru,vandana,pregnancy,instalment,mother,benefit",
        "For eligible pregnant/lactating women as per current PMMVY rules, instalment conditions and exclusion criteria.",
        "Aadhaar card, bank account details, MCP card, pregnancy registration, and mobile number.",
        "Contact the Anganwadi centre, ASHA/ANM, or PHC to check registration and instalment status.",
    ),
]


MATERNAL_GUIDANCE = [
    (
        "ANC checkup",
        "anc,antenatal,pregnant,pregnancy,mother,checkup",
        "Complete regular ANC checkups at the PHC. Carry MCP card, previous reports, Aadhaar, and any medicines.",
        "Heavy bleeding, severe abdominal pain, fits, fainting, severe headache, breathlessness, or reduced fetal movement need urgent care.",
        "Call 108 for danger signs. For routine ANC, contact ASHA/ANM or visit the PHC.",
    ),
    (
        "Child immunization",
        "immunization,immunisation,vaccine,vaccination,child,baby,infant",
        "Keep the child immunization card safe and follow the due date given by ANM/PHC.",
        "High fever, breathing difficulty, repeated vomiting, seizures, or unusual drowsiness after vaccination need urgent care.",
        "Visit the nearest PHC or immunization session site. Call 104 if you do not know the session date.",
    ),
    (
        "JSY benefit",
        "jsy,janani,suraksha,delivery,benefit",
        "JSY support is linked to eligible institutional delivery and local NHM rules.",
        "For delivery danger signs like bleeding, severe pain, or unconsciousness, call 108.",
        "Ask ASHA/ANM or PHC to verify eligibility and document status.",
    ),
    (
        "PMMVY instalment",
        "pmmvy,instalment,installment,matru,vandana",
        "PMMVY instalments depend on registration, required documents, and approved eligibility.",
        "For medical danger signs during pregnancy, call 108 immediately.",
        "Check status with Anganwadi worker, ASHA/ANM, or PHC.",
    ),
    (
        "High risk pregnancy",
        "high risk,anaemia,anemia,bp,hypertension,diabetes,swelling,bleeding,previous cesarean,twins",
        "High risk pregnancy needs closer follow-up at PHC/CHC/taluk hospital. Do not miss ANC dates, blood pressure checks, urine tests, Hb checks, and scans advised by the doctor.",
        "Bleeding, fits, severe headache, blurred vision, swelling of face/hands, severe abdominal pain, breathlessness, or reduced fetal movement need urgent care.",
        "Contact ASHA/ANM/PHC immediately and call 108 for emergency symptoms.",
    ),
    (
        "Postnatal care",
        "postnatal,pnc,after delivery,breastfeeding,new mother,post delivery",
        "Mother and newborn need postnatal follow-up after delivery. Watch feeding, bleeding, fever, wound pain, newborn temperature and jaundice.",
        "Heavy bleeding, fever, foul discharge, convulsions, severe weakness, baby not feeding, baby breathing difficulty, or blue lips need urgent care.",
        "Visit PHC/government hospital or call 108 for danger signs. Ask ASHA/ANM for home visit schedule.",
    ),
    (
        "Nutrition in pregnancy",
        "nutrition,iron,folic acid,ifa,calcium,diet,food,pregnancy diet",
        "Take IFA/calcium as advised, eat regular meals with dal/egg/milk/greens where possible, and attend ANC for weight and Hb checks.",
        "Severe weakness, fainting, breathlessness, or very low Hb symptoms need prompt medical review.",
        "Ask PHC/ANM about IFA, calcium, deworming, and nutrition support available locally.",
    ),
]


IMMUNIZATION = [
    ("BCG", "At birth or as early as possible", "Protection against severe childhood TB", "Given at birth session or PHC.", "bcg,birth,tb"),
    ("OPV-0", "At birth", "Polio protection", "Zero dose is given at birth.", "opv,polio,birth"),
    ("Hepatitis B birth dose", "At birth, preferably within 24 hours", "Hepatitis B protection", "Ask delivery facility or PHC if missed.", "hepatitis,hep b,birth"),
    ("Pentavalent", "6, 10, and 14 weeks", "Diphtheria, pertussis, tetanus, hepatitis B, Hib protection", "Follow the PHC immunization card schedule.", "penta,pentavalent,6 weeks,10 weeks,14 weeks"),
    ("OPV", "6, 10, and 14 weeks", "Polio protection", "Additional pulse polio rounds may be announced locally.", "opv,polio,drops"),
    ("Rotavirus", "6, 10, and 14 weeks where available", "Protection against severe rotavirus diarrhea", "Availability can vary by programme supply.", "rotavirus,diarrhea"),
    ("MR", "9-12 months and 16-24 months", "Measles and rubella protection", "Carry immunization card for due dates.", "mr,measles,rubella"),
    ("DPT booster", "16-24 months and 5-6 years", "Booster for diphtheria, pertussis, tetanus", "Check with school/PHC for booster due date.", "dpt,booster"),
    ("Japanese Encephalitis", "As per endemic district schedule", "Protection against Japanese Encephalitis in notified endemic areas", "Applicable only in selected districts/areas; verify with PHC.", "je,japanese encephalitis"),
    ("Td", "10 years, 16 years, and during pregnancy as advised", "Tetanus and diphtheria protection", "Pregnant women and adolescents should follow ANM/PHC schedule.", "td,tt,tetanus,pregnancy,teen"),
]


FAQS = [
    ("emergency", "emergency,heavy bleeding,chest pain,breathing,unconscious,severe", "This may be urgent. Call 108 immediately or go to the nearest emergency facility."),
    ("documents", "aadhaar,document,documents,proof,card", "For PHC or OPD visits, carry Aadhaar or another ID, health card, ration card if scheme-related, and previous prescriptions or reports."),
    ("helpline", "104,helpline,phone,call,contact", "For non-emergency public health guidance, call 104. For emergency ambulance support, call 108."),
    ("hours", "hours,time,open,timing", "PHCs are usually daytime OPD facilities; CHC and district hospitals may provide 24 hour emergency care. Confirm local timing with 104 or the facility."),
    ("symptoms", "fever,cough,vomit,diarrhea,pain", "I cannot diagnose symptoms. Visit the nearest PHC or call 104. If symptoms are severe, call 108 immediately."),
    ("tn_facilities", "tamil nadu facility,tamil nadu phc,tamil nadu hospital,tamilnadu government hospital", "Tamil Nadu public care usually starts at HSC/PHC/UPHC for routine OPD, ANC, immunization and NCD care; taluk/government hospitals handle referral and emergency care; district and medical college hospitals provide specialist care."),
    ("ka_facilities", "karnataka facility,karnataka phc,karnataka hospital,arogya karnataka hospital", "Karnataka public care usually starts at HSC/PHC for OPD, ANC, immunization and NCD care; CHC/taluk hospitals provide referral and emergency care; district and medical college hospitals provide specialist care and AB-ArK help desks."),
    ("insurance_helpdesk", "insurance help desk,scheme help desk,empanelled hospital,smart card,e-card", "For insurance or scheme treatment, ask for the PMJAY/CMCHIS/AB-ArK/SAST help desk at an empanelled hospital. Carry Aadhaar, ration card/PDS details, mobile number and medical records."),
    ("referral", "referral,refer,referred,package,preauthorization,preauthorisation", "For higher centre treatment, first visit PHC/government hospital unless it is an emergency. The doctor/help desk can guide referral, package eligibility and preauthorization."),
    ("cashless", "cashless,free treatment,free surgery,package", "Cashless/free treatment depends on eligibility, scheme package, empanelled hospital and approval. Verify at the scheme help desk before planned admission; do not delay emergency care."),
    ("tn_cmchis_contact", "cmchis contact,cmchis phone,cmchis helpline", "For Tamil Nadu CMCHIS support, use the CMCHIS help desk at an empanelled hospital or the toll-free support number 1800 425 3993."),
    ("abark_contact", "abark contact,ab-ark help,sast help,karnataka insurance help", "For Karnataka AB-ArK/SAST support, ask at the AB-ArK/SAST help desk in a government or empanelled hospital, or call 104 for navigation."),
]


def connect() -> sqlite3.Connection:
    init_db()
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    connection = sqlite3.connect(DB_PATH)
    try:
        connection.executescript(SCHEMA)
        connection.execute("DELETE FROM faq")
        connection.executemany(
            """
            INSERT OR REPLACE INTO facilities
            (name, facility_type, village, taluk, district, distance_km, hours, services, phone)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            FACILITIES,
        )
        connection.executemany(
            """
            INSERT OR REPLACE INTO schemes
            (code, name, states, keywords, eligibility, documents, next_step)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            SCHEMES,
        )
        connection.executemany(
            """
            INSERT OR REPLACE INTO maternal_guidance
            (topic, keywords, guidance, danger_signs, next_step)
            VALUES (?, ?, ?, ?, ?)
            """,
            MATERNAL_GUIDANCE,
        )
        connection.executemany(
            """
            INSERT OR REPLACE INTO immunization_schedule
            (vaccine, due_age, purpose, notes, keywords)
            VALUES (?, ?, ?, ?, ?)
            """,
            IMMUNIZATION,
        )
        connection.executemany(
            "INSERT INTO faq (category, keywords, answer) VALUES (?, ?, ?)",
            FAQS,
        )
        connection.commit()
    finally:
        connection.close()


def _matches(text: str, keywords: str) -> bool:
    lowered = text.lower()
    for keyword in keywords.split(","):
        item = keyword.strip().lower()
        if not item:
            continue
        if len(item) <= 3 and item.isalnum():
            if re.search(rf"\b{re.escape(item)}\b", lowered):
                return True
        elif item in lowered:
            return True
    return False


def _keyword_score(text: str, keywords: str, code: str = "", name: str = "") -> int:
    lowered = text.lower()
    score = 0
    if code and code.lower() in lowered:
        score += 12
    for word in name.lower().replace("-", " ").split():
        if len(word) > 3 and word in lowered:
            score += 2
    generic = {"scheme", "insurance", "benefit", "card", "health", "tamil nadu", "karnataka"}
    for keyword in keywords.split(","):
        item = keyword.strip().lower()
        if not item:
            continue
        if len(item) <= 3 and item.isalnum():
            matched = bool(re.search(rf"\b{re.escape(item)}\b", lowered))
        else:
            matched = item in lowered
        if not matched:
            continue
        if item in generic:
            score += 1
        elif " " in item or "-" in item:
            score += 8
        else:
            score += 4
    return score


def nearest_facility(village: str = "", facility_type: str = "") -> sqlite3.Row | None:
    with connect() as connection:
        rows = connection.execute("SELECT * FROM facilities ORDER BY distance_km ASC").fetchall()
    normalized_village = village.strip().lower()
    normalized_type = facility_type.strip().lower()
    filtered = [
        row
        for row in rows
        if (not normalized_village or normalized_village in row["village"].lower())
        and (not normalized_type or normalized_type in row["facility_type"].lower())
    ]
    return (filtered or rows)[0] if rows else None


def all_facilities() -> list[sqlite3.Row]:
    with connect() as connection:
        return connection.execute("SELECT * FROM facilities ORDER BY distance_km ASC").fetchall()


def find_scheme(text: str) -> sqlite3.Row | None:
    with connect() as connection:
        rows = connection.execute("SELECT * FROM schemes").fetchall()
    ranked = [
        (_keyword_score(text, row["keywords"], row["code"], row["name"]), row)
        for row in rows
    ]
    ranked.sort(key=lambda item: item[0], reverse=True)
    return ranked[0][1] if ranked and ranked[0][0] >= 4 else None


def find_maternal_topic(text: str) -> sqlite3.Row | None:
    with connect() as connection:
        rows = connection.execute("SELECT * FROM maternal_guidance").fetchall()
    for row in rows:
        if row["topic"].lower() in text.lower() or _matches(text, row["keywords"]):
            return row
    return None


def find_immunization(text: str) -> sqlite3.Row | None:
    with connect() as connection:
        rows = connection.execute("SELECT * FROM immunization_schedule").fetchall()
    for row in rows:
        if row["vaccine"].lower() in text.lower() or _matches(text, row["keywords"]):
            return row
    if any(word in text.lower() for word in ["immunization", "immunisation", "vaccine", "vaccination"]):
        return rows[0] if rows else None
    return None


def find_faq(text: str) -> sqlite3.Row | None:
    with connect() as connection:
        rows = connection.execute("SELECT * FROM faq").fetchall()
    for row in rows:
        if _matches(text, row["keywords"]):
            return row
    return None


if __name__ == "__main__":
    init_db()
    print(f"Initialized {DB_PATH}")
