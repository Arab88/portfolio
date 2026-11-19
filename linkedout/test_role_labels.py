"""Run: python model/test_role_labels.py"""
from role_labels import classify_role

CASES = {
    "Sr. Mechanical Design Engineer at Tesla": "hardware",
    "Senior Control and Automation Engineer (SCADA, PLC, DCS)": "hardware",
    "Mining Engineer": "hardware",
    "Senior AQA Engineer at Kazakhstan Stock Exchange": "qa",
    "Junior Network Engineer в компании Kcell АО": "devops",
    "Senior Cloud Network Engineer at LLP Hyper Cloud Solutions": "devops",
    "MlOps Engineer": "data_scientist",
    "Engineer at Apple": "swe",
    "Software Engineer at Kaspi.kz": "swe",
    "Frontend Developer | React": "frontend",
    "Student at SDU University": "student",
    "": "unknown",
}

for headline, expected in CASES.items():
    got = classify_role(headline)
    assert got == expected, f"{headline!r}: expected {expected}, got {got}"
print(f"OK: {len(CASES)} cases")
