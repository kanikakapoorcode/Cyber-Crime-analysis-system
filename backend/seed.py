#!/usr/bin/env python3
"""
Seed database with synthetic crime data.
"""

import random
import argparse
from datetime import date, timedelta
from sqlalchemy import create_engine, delete
from sqlalchemy.orm import sessionmaker

from models import (
    Base, Crime, Suspect, Victim, Evidence,
    crime_suspect, crime_victim
)
from config import DATABASE_URL

print(">>> SEEDING INTO:", DATABASE_URL)


# ---------- Configurable Lists ----------
CITIES = [
    ("Mumbai", "Maharashtra"), ("Delhi", "Delhi"), ("Bengaluru", "Karnataka"),
    ("Hyderabad", "Telangana"), ("Chennai", "Tamil Nadu"), ("Pune", "Maharashtra"),
    ("Kolkata", "West Bengal"), ("Ahmedabad", "Gujarat"), ("Jaipur", "Rajasthan"),
    ("Lucknow", "Uttar Pradesh")
]

TYPES = ["Phishing", "Hacking", "Fraud", "Identity Theft", "Ransomware", "DDoS", "Malware"]
EVID_TYPES = ["Log File", "Email Header", "IP Trace", "Bank Statement", "Screenshot", "Packet Capture"]


# ---------- Helper Functions ----------
def random_ip():
    return ".".join(str(random.randint(1, 254)) for _ in range(4))


def random_date_within_months(months_back=12):
    today = date.today()
    month_offset = random.randint(0, max(0, months_back - 1))
    approx_start = today - timedelta(days=30 * month_offset)
    rand_day = random.randint(0, 27)
    return (approx_start - timedelta(days=random.randint(0, 27))) + timedelta(days=rand_day)


def generate_crimes(n=1000, months_back=12):
    crimes = []
    for _ in range(n):
        city, state = random.choice(CITIES)
        typ = random.choice(TYPES)
        severity = random.randint(1, 5)
        desc = f"{typ} incident reported in {city}."
        ip = random_ip()
        d = random_date_within_months(months_back)

        crimes.append({
            "type": typ,
            "date": d,
            "city": city,
            "state": state,
            "severity": severity,
            "description": desc,
            "ip_address": ip
        })
    return crimes


def generate_people(seed_people=200):
    suspects = []
    victims = []
    for i in range(seed_people):
        suspects.append({
            "name": f"Suspect {i+1}",
            "age": random.randint(18, 70),
            "gender": random.choice(["M", "F"]),
            "address": "Unknown",
            "criminal_history": random.choice([None, "Prior Fraud", "Prior Hacking", "Prior Arrest"])
        })
        victims.append({
            "name": f"Victim {i+1}",
            "age": random.randint(16, 80),
            "gender": random.choice(["M", "F"]),
            "address": "Unknown"
        })
    return suspects, victims


def generate_evidence_for_crime(crime_id, prob=0.4):
    items = []
    if random.random() > prob:
        return items
    for _ in range(random.randint(1, 3)):
        et = random.choice(EVID_TYPES)
        items.append({
            "crime_id": crime_id,
            "type": et,
            "description": f"{et} related to crime {crime_id}",
            "file_path": None
        })
    return items


# ---------- Database Loader ----------
def load_to_db(crimes, seed_people=200, evidence_prob=0.4, clear=False):
    print(">>> Using DB:", DATABASE_URL)

    engine = create_engine(DATABASE_URL, future=True)
    Base.metadata.create_all(engine)

    SessionLocal = sessionmaker(bind=engine, future=True)

    # Stats dictionary
    inserted_counts = {
        "crimes": 0,
        "suspects": 0,
        "victims": 0,
        "evidence": 0,
        "links": 0
    }

    with SessionLocal() as session:
        try:
            if clear:
                print(">>> Clearing tables...")
                session.execute(delete(Evidence))
                session.execute(delete(crime_suspect))
                session.execute(delete(crime_victim))
                session.execute(delete(Suspect))
                session.execute(delete(Victim))
                session.execute(delete(Crime))
                session.commit()

            # Insert crimes
            print(">>> Inserting crimes...")
            crime_objs = [Crime(**c) for c in crimes]
            session.add_all(crime_objs)
            session.flush()
            inserted_counts["crimes"] = len(crime_objs)
            crime_ids = [c.crime_id for c in crime_objs]

            # Insert suspects & victims
            print(">>> Inserting suspects & victims...")
            suspects_data, victims_data = generate_people(seed_people)
            suspect_objs = [Suspect(**s) for s in suspects_data]
            victim_objs = [Victim(**v) for v in victims_data]

            session.add_all(suspect_objs + victim_objs)
            session.flush()

            inserted_counts["suspects"] = len(suspect_objs)
            inserted_counts["victims"] = len(victim_objs)

            suspect_ids = [s.suspect_id for s in suspect_objs]
            victim_ids = [v.victim_id for v in victim_objs]

            # Evidence
            print(">>> Generating evidence...")
            evidence_objs = []
            for cid in crime_ids:
                for e in generate_evidence_for_crime(cid, prob=evidence_prob):
                    evidence_objs.append(Evidence(**e))

            if evidence_objs:
                session.add_all(evidence_objs)
            inserted_counts["evidence"] = len(evidence_objs)

            # Linking suspects & victims
            print(">>> Linking crimes ↔ suspects/victims...")
            links = 0
            for cid in crime_ids:
                for sid in random.sample(suspect_ids, random.randint(0, 3)):
                    session.execute(crime_suspect.insert().values(crime_id=cid, suspect_id=sid))
                    links += 1
                for vid in random.sample(victim_ids, random.randint(0, 3)):
                    session.execute(crime_victim.insert().values(crime_id=cid, victim_id=vid))
                    links += 1

            inserted_counts["links"] = links

            session.commit()
            print(">>> Seeding complete!")

        except Exception as e:
            session.rollback()
            print("❌ ERROR DURING SEED:", e)
            raise

        return inserted_counts


# ---------- CLI ----------
def main():
    parser = argparse.ArgumentParser(description="Seed synthetic crime data into DB.")
    parser.add_argument("--n_crimes", type=int, default=1200)
    parser.add_argument("--months_back", type=int, default=14)
    parser.add_argument("--seed_people", type=int, default=300)
    parser.add_argument("--evidence_prob", type=float, default=0.4)
    parser.add_argument("--clear", action="store_true")

    args = parser.parse_args()

    print(f"Seeding: crimes={args.n_crimes}, months_back={args.months_back}, "
          f"seed_people={args.seed_people}, evidence_prob={args.evidence_prob}, clear={args.clear}")

    crimes = generate_crimes(args.n_crimes, args.months_back)
    counts = load_to_db(crimes,
                        seed_people=args.seed_people,
                        evidence_prob=args.evidence_prob,
                        clear=args.clear)

    print("\nInsert summary:", counts)
    
def seed_database(n_crimes=1200, months_back=14, seed_people=300, evidence_prob=0.4, clear=False):
    """
    Wrapper function so other modules (like Flask) can call seeding easily.
    """
    print(">>> Running seed_database()")
    crimes = generate_crimes(n=n_crimes, months_back=months_back)
    return load_to_db(crimes, seed_people=seed_people, evidence_prob=evidence_prob, clear=clear)



if __name__ == "__main__":
    main()
