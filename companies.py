"""50 company names for a college prototype job portal.
The names belong to real organisations, which have nothing to do with this
app.  Every vacancy is made up, and nothing is sent to any of them."""
from job_presets import PRESETS

# name | industry | city | main role
_NAMES = """Zoho|Technology|Chennai|Python developer
Tata Consultancy Services|Technology|Mumbai|Python developer
Infosys|Technology|Bengaluru|Web developer
Wipro|Technology|Bengaluru|Data analyst
Google|Technology|Bengaluru|AI / ML engineer
Freshworks|Technology|Chennai|Web developer
HCLTech|Technology|Noida|Python developer
Bosch|Technology|Coimbatore|Embedded / robotics
GreyOrange|Technology|Gurugram|Embedded / robotics
Quick Heal|Technology|Pune|Python developer
Swiggy|Technology|Bengaluru|Web developer
NVIDIA|Technology|Pune|AI / ML engineer
Honeywell|Technology|Bengaluru|Embedded / robotics
Oracle|Technology|Hyderabad|Data analyst
Cognizant|Technology|Chennai|Python developer
Tech Mahindra|Technology|Pune|Web developer
Microsoft|Technology|Hyderabad|AI / ML engineer
Accenture|Technology|Bengaluru|Python developer
Apollo Hospitals|Healthcare|Chennai|Staff nurse
Fortis Healthcare|Healthcare|Gurugram|Staff nurse
Dr. Lal PathLabs|Healthcare|Delhi|Lab technician
Sun Pharma|Healthcare|Mumbai|Pharmacist
Siemens Healthineers|Healthcare|Bengaluru|Embedded / robotics
Practo|Healthcare|Bengaluru|Python developer
Manipal Hospitals|Healthcare|Bengaluru|Staff nurse
MedPlus|Healthcare|Hyderabad|Pharmacist
Metropolis Healthcare|Healthcare|Mumbai|Lab technician
Biocon|Healthcare|Bengaluru|Lab technician
HDFC Bank|Finance|Mumbai|Accounts executive
Razorpay|Finance|Bengaluru|Python developer
ICICI Bank|Finance|Mumbai|Accounts executive
LIC|Finance|Mumbai|Sales and marketing
Axis Bank|Finance|Mumbai|Accounts executive
Zerodha|Finance|Bengaluru|Data analyst
Larsen & Toubro|Manufacturing|Mumbai|Mechanical engineer
Ashok Leyland|Manufacturing|Chennai|Mechanical engineer
Titan Company|Manufacturing|Hosur|Mechanical engineer
Siemens|Manufacturing|Mumbai|Embedded / robotics
Tata Motors|Manufacturing|Pune|Mechanical engineer
Britannia|Manufacturing|Bengaluru|Supply chain
Vedantu|Education|Bengaluru|Teacher
Unacademy|Education|Bengaluru|Teacher
upGrad|Education|Mumbai|Sales and marketing
BYJU'S|Education|Bengaluru|Teacher
Reliance Retail|Retail|Mumbai|Sales and marketing
Flipkart|Retail|Bengaluru|Web developer
DMart|Retail|Mumbai|Supply chain
Delhivery|Logistics|Gurugram|Supply chain
Blue Dart|Logistics|Mumbai|Supply chain
Shipping Corporation of India|Logistics|Mumbai|Accounts executive"""

COMPANIES = [tuple(line.split("|")) for line in _NAMES.splitlines()]

# name | industry | city | roles (separated by ;).  Vacancies are made up.
_MORE = """Cochin Shipyard|Marine|Kochi|Marine engineer;Port operations
Mazagon Dock Shipbuilders|Marine|Mumbai|Marine engineer;Mechanical engineer
Great Eastern Shipping|Marine|Mumbai|Marine engineer;Accounts executive
Adani Ports|Marine|Ahmedabad|Port operations;Supply chain
Chowgule Steamships|Marine|Goa|Port operations;Marine engineer
Arvind|Textiles|Ahmedabad|Textile designer;Textile production
Raymond|Textiles|Thane|Textile designer;Sales and marketing
Welspun|Textiles|Mumbai|Textile production;Supply chain
Page Industries|Textiles|Bengaluru|Textile production;Sales and marketing
KPR Mill|Textiles|Coimbatore|Textile production;Mechanical engineer
Trident|Textiles|Ludhiana|Textile production;Textile designer
UPL|Agriculture|Mumbai|Agronomist;Sales and marketing
Coromandel International|Agriculture|Hyderabad|Agronomist;Supply chain
Godrej Agrovet|Agriculture|Mumbai|Agronomist;Data analyst
Kaveri Seed|Agriculture|Secunderabad|Agronomist;Lab technician
Rallis India|Agriculture|Mumbai|Agronomist;Sales and marketing
Tata Projects|Construction|Hyderabad|Civil engineer;Mechanical engineer
Shapoorji Pallonji|Construction|Mumbai|Civil engineer;Accounts executive
NCC Limited|Construction|Hyderabad|Civil engineer;Supply chain
DLF|Construction|Gurugram|Civil engineer;Sales and marketing
UltraTech Cement|Construction|Mumbai|Civil engineer;Metallurgist
Godrej Properties|Construction|Mumbai|Civil engineer;Sales and marketing
Indian Hotels Company|Hospitality|Mumbai|Hotel operations;Travel consultant
ITC Hotels|Hospitality|Gurugram|Hotel operations;Accounts executive
Oberoi Hotels|Hospitality|Delhi|Hotel operations;Sales and marketing
Lemon Tree Hotels|Hospitality|Gurugram|Hotel operations;Accounts executive
MakeMyTrip|Hospitality|Gurugram|Travel consultant;Web developer
Thomas Cook India|Hospitality|Mumbai|Travel consultant;Sales and marketing
NTPC|Energy|Noida|Power engineer;Accounts executive
Tata Power|Energy|Mumbai|Power engineer;Solar engineer
Adani Green Energy|Energy|Ahmedabad|Solar engineer;Power engineer
ONGC|Energy|Dehradun|Power engineer;Mechanical engineer
Indian Oil|Energy|Mumbai|Power engineer;Supply chain
Suzlon|Energy|Pune|Power engineer;Solar engineer
Sun TV Network|Media|Chennai|Media editor;Sales and marketing
Zee Entertainment|Media|Mumbai|Media editor;Data analyst
Network18|Media|Noida|Media editor;Web developer
PVR INOX|Media|Mumbai|Sales and marketing;Media editor
Hindustan Aeronautics|Aviation|Bengaluru|Aircraft technician;Embedded / robotics
IndiGo|Aviation|Gurugram|Airline service;Aircraft technician
Air India|Aviation|Gurugram|Airline service;Aircraft technician
Airports Authority of India|Aviation|Delhi|Airline service;Civil engineer
Akasa Air|Aviation|Mumbai|Airline service;Data analyst
Tata Steel|Mining and Metals|Jamshedpur|Metallurgist;Mining engineer
JSW Steel|Mining and Metals|Mumbai|Metallurgist;Supply chain
Coal India|Mining and Metals|Kolkata|Mining engineer;Accounts executive
Hindalco|Mining and Metals|Mumbai|Metallurgist;Mechanical engineer
NMDC|Mining and Metals|Hyderabad|Mining engineer;Civil engineer
Vedanta|Mining and Metals|Mumbai|Mining engineer;Metallurgist
Bharti Airtel|Telecom|Delhi|Network engineer;Sales and marketing
Jio Platforms|Telecom|Mumbai|Network engineer;Python developer
Vodafone Idea|Telecom|Pune|Network engineer;Data analyst
BSNL|Telecom|Delhi|Network engineer;Accounts executive
Maruti Suzuki|Automobile|Gurugram|Automobile engineer;Supply chain
Mahindra and Mahindra|Automobile|Mumbai|Automobile engineer;Embedded / robotics
Hero MotoCorp|Automobile|Delhi|Automobile engineer;Sales and marketing
TVS Motor|Automobile|Chennai|Automobile engineer;Mechanical engineer
Bajaj Auto|Automobile|Pune|Automobile engineer;Supply chain
Royal Enfield|Automobile|Chennai|Automobile engineer;Sales and marketing
Dr. Reddy's Laboratories|Pharmaceuticals|Hyderabad|Pharma quality;Pharmacist
Cipla|Pharmaceuticals|Mumbai|Pharma quality;Lab technician
Lupin|Pharmaceuticals|Mumbai|Pharma quality;Pharmacist
Zydus Lifesciences|Pharmaceuticals|Ahmedabad|Pharma quality;Sales and marketing
Aurobindo Pharma|Pharmaceuticals|Hyderabad|Pharma quality;Supply chain
Hindustan Unilever|Consumer Goods|Mumbai|Sales and marketing;Supply chain
ITC|Consumer Goods|Kolkata|Sales and marketing;Pharma quality
Nestle India|Consumer Goods|Gurugram|Supply chain;Pharma quality
Dabur|Consumer Goods|Ghaziabad|Sales and marketing;Pharma quality
Amul|Consumer Goods|Anand|Supply chain;Pharma quality"""
MORE_COMPANIES = [(n, i, c, r.split(";")) for n, i, c, r in
                  (line.split("|") for line in _MORE.splitlines())]
_FIRST_VERSION = (
    "Neem Byte Labs|Kurinji Cloudworks|Blue Peacock Systems|Tamarind Data Co|Silver Kite AI|Banyan Stack|Marina Soft|Vetri Embedded|Monsoon Robotics|Granite Gate Security|Indigo Harbour Apps|Firefly Vision Labs|Windmill Smart Homes|Quartz Query Systems|Cobalt Kolam Software|Evergreen Code Works|Sparrow Mind AI|Clay Pot Computing|Lotus Care Hospitals|Silver Banyan Clinics|Jeevan Path Diagnostics|Blue Lily Pharma|Coral Medical Devices|Jasmine Health Tech|Sunrise Valley Hospital|Herbal Ridge Pharmacy|Clearview Labs|Meadow Bio Research|Orchid Finserve|Moonstone Payments|Copper Coin Advisors|Teak Trust Insurance|River Ledger Services|Amber Capital Analytics|Anvil Works Engineering|Redwheel Motors|Nilgiri Precision Tools|Sundial Automation|Sandalwood Electricals|Palm Grove Foods|Paper Boat Schools|Ivory Tower Academy|Kite Flight Learning|Honeycomb Skill Institute|Green Parrot Retail|Mango Cart Online|Cinnamon Market Stores|Lighthouse Logistics|Kingfisher Freight|Tidal Pool Shipping"
).split("|")
_WANTED = ["internship", "certification", "hackathon", "", "internship,impact"]
_TECH_ONLY = {"hackathon", "impact"}


def _rename(db):
    """Give a database from the first portal version the new names.
    Ids stay the same, so accounts, jobs and applications are kept."""
    for before, (name, _, city, _) in zip(_FIRST_VERSION, COMPANIES):
        db.execute("UPDATE companies SET name = ?, city = ? WHERE name = ?",
                   (name, city, before))


EXAMPLE_ROLES = {
    "Technology": ["Python developer", "Web developer", "Data analyst",
                   "AI / ML engineer", "Embedded / robotics"],
    "Healthcare": ["Staff nurse", "Lab technician", "Pharmacist"],
    "Finance": ["Accounts executive", "Data analyst", "Sales and marketing"],
}
OTHER_ROLES = ["Sales and marketing", "Supply chain", "Data analyst",
               "Mechanical engineer", "Teacher"]


def add_examples(db):
    """Once: give every listed company more made-up vacancies."""
    if db.execute("PRAGMA user_version").fetchone()[0] >= 1:
        return
    listed = {row[0] for row in COMPANIES}
    rows = db.execute("SELECT id, name, sector FROM companies").fetchall()
    for number, (company_id, name, sector) in enumerate(rows):
        if name not in listed:
            continue
        have = {r[0] for r in db.execute(
            "SELECT title FROM jobs WHERE company_id = ?", (company_id,))}
        roles = EXAMPLE_ROLES.get(sector, OTHER_ROLES)
        wanted_count = 6 if name == "Zoho" else 2
        if name == "Zoho":
            roles = roles + ["Sales and marketing", "Accounts executive"]
        added = 0
        for offset in range(len(roles)):
            job = PRESETS[roles[(number + offset) % len(roles)]]
            if job["title"] in have or added == wanted_count:
                continue
            db.execute(
                """INSERT INTO jobs (company_id, title, description,
                       required_skills, preferred_skills, min_experience,
                       education, positions)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (company_id, job["title"], job["description"],
                 job["required_skills"], job["preferred_skills"],
                 (number + offset) % 2,
                 job.get("education", "Bachelor's degree"),
                 1 + (number + offset) % 5))
            have.add(job["title"])
            added += 1
    db.execute("PRAGMA user_version = 1")


def add_industries(db):
    """Once: add more industries, each with well-known companies and
    made-up vacancies.  Databases that already have a company keep it."""
    if db.execute("PRAGMA user_version").fetchone()[0] >= 2:
        return
    for number, (name, industry, city, roles) in enumerate(MORE_COMPANIES):
        row = db.execute("SELECT id FROM companies WHERE name = ?",
                         (name,)).fetchone()
        if row is None:
            company_id = db.execute(
                "INSERT INTO companies (name, sector, city) VALUES (?, ?, ?)",
                (name, industry, city)).lastrowid
        else:
            company_id = row[0]
        have = {r[0] for r in db.execute(
            "SELECT title FROM jobs WHERE company_id = ?", (company_id,))}
        for offset, role in enumerate(roles):
            job = PRESETS[role]
            if job["title"] in have:
                continue
            db.execute(
                """INSERT INTO jobs (company_id, title, description,
                       required_skills, preferred_skills, min_experience,
                       education, positions, wanted_achievements)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (company_id, job["title"], job["description"],
                 job["required_skills"], job["preferred_skills"],
                 (number + offset) % 2, job.get("education", "Bachelor's degree"),
                 1 + (number * 3 + offset) % 6,
                 _WANTED[(number + offset) % 5].replace("hackathon", "")
                 .replace("impact", "").strip(",")))
    db.execute("PRAGMA user_version = 2")


def seed(db, with_jobs):
    """Add the companies (and their sample vacancies) to an empty database."""
    if db.execute("SELECT 1 FROM companies LIMIT 1").fetchone():
        _rename(db)
        return
    for number, (name, industry, city, role) in enumerate(COMPANIES):
        company_id = db.execute(
            "INSERT INTO companies (name, sector, city) VALUES (?, ?, ?)",
            (name, industry, city)).lastrowid
        if not with_jobs:
            continue
        roles = [role]
        if number % 3 == 0 and industry == "Technology":
            roles.append("Web developer" if role != "Web developer"
                         else "Python developer")
        for chosen in roles:
            job = PRESETS[chosen]
            wanted = _WANTED[number % 5].split(",")
            if industry != "Technology":
                wanted = [w for w in wanted if w not in _TECH_ONLY]
            db.execute(
                """INSERT INTO jobs (company_id, title, description,
                       required_skills, preferred_skills, min_experience,
                       education, wanted_achievements)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (company_id, job["title"], job["description"],
                 job["required_skills"], job["preferred_skills"],
                 number % 3 % 2, job.get("education", "Bachelor's degree"),
                 ",".join(wanted)))
