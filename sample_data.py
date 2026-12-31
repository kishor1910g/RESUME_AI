"""Fictional resumes used for the demo and for testing."""
import pymupdf

import resume_builder

NOTE = "Made-up resume for the RESUME_AI demo"

JOB = {
    "title": "Sample: Junior Python Developer",
    "description": ("Build and maintain web applications in Python and Flask. "
                    "Write SQL queries, create REST APIs and work with Git."),
    "required_skills": "Python, Flask, SQL, Git",
    "preferred_skills": "REST API, Docker",
    "min_experience": 1.0,
    "education": "Bachelor's degree",
    "wanted_achievements": "internship,certification,hackathon",
}

# name, education, skills, experience, projects, achievements
PEOPLE = [
    ("Asha Verman", "B.Tech Computer Science, 2024",
     "Python, Flask, SQL, Git, HTML, CSS, REST API",
     "Python Developer Intern, Example Labs, Jan 2024 - Dec 2025\nBuilt Flask APIs backed by an SQL database.",
     "Library System: Flask web app with SQLite and login.",
     "Certified Python Programmer\nWon first place in a college hackathon."),
    ("Bharat Okoro", "B.E Information Technology, 2025",
     "Java, Spring Boot, MySQL, Git",
     "Java Intern, Sample Soft, Jun 2025 - Dec 2025\nMaintained Spring Boot services.",
     "Hostel Portal: Java web application for room booking.", ""),
    ("Chen Mirela", "M.Sc Data Science, 2025",
     "Python, Pandas, NumPy, Machine Learning, SQL",
     "Data Analyst Intern, Demo Metrics, Feb 2025 - Aug 2025\nWrote SQL reports and Python scripts.",
     "Sales Forecast: model built with scikit-learn.",
     "Published a conference paper on forecasting."),
    ("Devi Kumaran", "Diploma in Computer Engineering, 2023",
     "HTML, CSS, JavaScript, Bootstrap, Figma",
     "Web Designer, Placeholder Studio, 2023 - 2025\nDesigned responsive pages.",
     "Portfolio Site: responsive website using Bootstrap.",
     "Secretary of the design club."),
    ("Elias Fontaine", "B.Sc Computer Science, 2022",
     "Python, Django, PostgreSQL, Docker, Git, REST API, SQL",
     "Backend Developer, Mock Systems, Mar 2022 - Present\nDeveloped Python web services and reduced load time by 30%.",
     "Ticket Tracker: Django REST service deployed with Docker.",
     "Open source contributor to a Python library."),
    ("Farah Nadim", "B.Tech Electronics, 2025",
     "C, Embedded C, Arduino, ESP32, Python", "Fresher",
     "Home Automation: ESP32 relay control with a small Python dashboard.",
     "Won a robotics competition."),
    ("Gautam Pillai", "B.Tech Information Technology, 2024",
     "JavaScript, HTML, CSS, React, Node.js, Git, REST API",
     "Web Intern, Example Apps, Jan 2025 - Jun 2025\nBuilt React pages that use a REST API.",
     "Food Order Site: React front end with a Node.js server.", "Won a college hackathon."),
    ("Harini Dassan", "B.Sc Statistics, 2025",
     "SQL, Excel, Power BI, Python, Pandas, Data Analysis",
     "Data Intern, Sample Insights, Feb 2025 - Jul 2025\nBuilt weekly dashboards in Power BI.",
     "Store Dashboard: sales analysis with SQL and Excel.", "Certified in data analysis."),
    ("Imran Qadri", "M.Tech Artificial Intelligence, 2025",
     "Python, Machine Learning, Deep Learning, TensorFlow, PyTorch, Computer Vision, OpenCV",
     "Research Intern, Demo Labs, Aug 2024 - May 2025\nTrained image models.",
     "Defect Finder: OpenCV and PyTorch model for parts.", "Published a paper on image classification."),
    ("Janani Velu", "B.E Robotics, 2025",
     "Arduino, ESP32, Raspberry Pi, Embedded C, ROS, Python, IoT",
     "Robotics Intern, Mock Automation, Jan 2025 - Jun 2025\nTested sensor boards.",
     "Line Robot: ROS and Arduino robot that follows a path.", "Won a robotics competition."),
    ("Karthik Menon", "B.Sc Nursing, 2022",
     "Nursing, Patient Care, Emergency Care, Communication, Teamwork",
     "Staff Nurse, Sample Care Centre, 2022 - 2025\nLooked after ward patients.",
     "Ward Checklist: improved shift handover notes.", "Certified in emergency care."),
    ("Lavanya Iyer", "DMLT, 2023",
     "Phlebotomy, Sample Testing, Quality Control, Teamwork",
     "Lab Technician, Example Diagnostics, 2023 - 2025\nCollected and tested samples.",
     "Quality Log: tracked repeat tests.", ""),
    ("Manoj Sethi", "B.Pharm, 2024",
     "Pharmacology, Dispensing, Inventory Management, Customer Service",
     "Pharmacist, Placeholder Pharmacy, 2024 - 2025\nDispensed medicines and managed stock.",
     "Expiry Tracker: spreadsheet for stock dates.", ""),
    ("Nisha Fernandes", "B.Com, 2024",
     "Accounting, Tally, GST, Excel, Communication",
     "Accounts Intern, Demo Traders, Jun 2024 - May 2025\nPrepared GST entries in Tally.",
     "Expense Book: monthly accounts in Excel.", "Certified in Tally."),
    ("Omar Sheikh", "B.E Mechanical Engineering, 2023",
     "AutoCAD, SolidWorks, Quality Control, Problem Solving",
     "Design Engineer, Mock Motors, 2023 - 2025\nPrepared part drawings.",
     "Gearbox Model: SolidWorks assembly.", "Led the college design team."),
    ("Priya Natarajan", "M.A English, B.Ed, 2023",
     "Teaching, Lesson Planning, Classroom Management, Communication",
     "Teacher, Sample School, 2023 - 2025\nTaught classes six to eight.",
     "Reading Club: weekly reading programme.", ""),
    ("Rahul Bose", "BBA, 2024",
     "Sales, Marketing, SEO, Customer Service, Communication, Excel",
     "Sales Executive, Example Retail, 2024 - 2025\nRaised monthly sales by 15%.",
     "Campaign Plan: social media campaign for a shop.", ""),
    ("Sneha Kapoor", "B.Tech Computer Science, 2025",
     "Python, SQL, Git, Flask, Data Structures, Algorithms", "Fresher",
     "Attendance App: Flask and SQL web app.", "Solved problems in coding contests."),
    ("Tarun Reddy", "MBA Operations, 2024",
     "Supply Chain, Inventory Management, Excel, Communication, Leadership",
     "Operations Intern, Demo Logistics, Jan 2024 - Jun 2024\nPlanned stock movement.",
     "Warehouse Plan: reorder levels in Excel.", ""),
    ("Uma Shankar", "Diploma in Information Technology, 2022",
     "HTML, CSS, JavaScript, PHP, MySQL, Git",
     "Web Developer, Placeholder Web, 2022 - 2025\nMaintained small business sites.",
     "Booking Page: PHP and MySQL.", ""),
]


# More made-up people, so the demo companies outside IT have a real ranking too.
MORE_PEOPLE = [
    ("Meera Joseph", "B.Sc Nursing, 2021",
     "Nursing, Patient Care, Emergency Care, First Aid, Communication, Teamwork",
     "Staff Nurse, Example Hospital, Jan 2022 - Present\nCared for patients in a 30-bed ward.",
     "Hand Hygiene Drive: reminder charts for the ward.", "Certified in basic life support."),
    ("Anitha Selvam", "Diploma in Nursing, 2024", "Nursing, Teamwork, Communication",
     "Nursing Intern, Mock Clinic, Jan 2025 - Jun 2025\nHelped with daily rounds.",
     "Health Camp: helped at a free check-up camp.", ""),
    ("Joel Thomas", "B.Sc Medical Laboratory Technology, 2022",
     "Phlebotomy, Sample Testing, Quality Control, Microbiology, Communication",
     "Lab Technician, Sample Diagnostics, 2022 - Present\nTested blood samples each day.",
     "Sample Tracker: labels that cut mix-ups by 20%.", "Certified in phlebotomy."),
    ("Divya Raman", "DMLT, 2025", "Sample Testing, Teamwork", "Fresher",
     "Lab Notes: short guide to sample storage.", ""),
    ("Sanjay Patil", "M.Pharm, 2022",
     "Pharmacology, Dispensing, Inventory Management, Quality Control, Communication",
     "Pharmacist, Example Medicals, 2022 - Present\nChecked prescriptions and stock.",
     "Medicine Guide: easy leaflets for patients.", "Certified in clinical pharmacy."),
    ("Ritu Malhotra", "M.Com, 2022", "Accounting, Tally, GST, Excel, Taxation, Communication",
     "Accounts Executive, Example Finance, 2022 - Present\nFiled GST returns and closed monthly accounts.",
     "Cash Flow Sheet: monthly report in Excel.", "Certified in Tally."),
    ("Ajay Kulkarni", "B.Com, 2025", "Accounting, Excel, Communication", "Fresher",
     "Budget Planner: Excel sheet for a college event.", ""),
    ("Neha Saxena", "MBA Marketing, 2023",
     "Sales, Marketing, Communication, Customer Service, Market Research",
     "Sales Executive, Sample Brands, 2023 - Present\nIncreased branch sales by 18%.",
     "Loyalty Plan: offers for returning customers.", "Won a best performer award."),
    ("Farhan Ali", "B.Sc Mathematics, 2024", "SQL, Excel, Data Analysis, Python",
     "Data Analyst Intern, Mock Data, Jan 2025 - Jul 2025\nCleaned data and built Excel reports.",
     "Bus Delay Study: data analysis with SQL.", "Certified in SQL."),
    ("Vignesh Kumar", "B.E Mechanical Engineering, 2022",
     "AutoCAD, SolidWorks, Quality Control, Manufacturing, Teamwork",
     "Design Engineer, Example Auto Parts, 2022 - Present\nDesigned truck brackets in SolidWorks.",
     "Suspension Model: SolidWorks design for a small vehicle.", "Won a design competition."),
    ("Pooja Nambiar", "Diploma in Mechanical Engineering, 2024", "AutoCAD, Quality Control",
     "Trainee, Sample Works, Jan 2025 - Jun 2025\nUpdated drawings in AutoCAD.",
     "Tool Rack: AutoCAD drawing for a workshop.", ""),
    ("Suresh Babu", "MBA Supply Chain, 2022",
     "Supply Chain, Inventory Management, Excel, Logistics, Leadership",
     "Supply Chain Executive, Mock Movers, 2022 - Present\nReduced late deliveries by 12%.",
     "Route Plan: Excel planner for delivery vans.", ""),
    ("Nandini Rao", "B.E Electronics and Communication, 2023",
     "C, Embedded C, Arduino, ESP32, Python, IoT, PCB Design",
     "Embedded Engineer, Example Controls, 2023 - Present\nWrote ESP32 firmware for sensor boards.",
     "Smart Meter: ESP32 energy meter with a display.", "Published a paper on IoT meters."),
    ("Arvind Swamy", "B.Tech Information Technology, 2023",
     "HTML, CSS, JavaScript, React, Bootstrap, Git",
     "Frontend Developer, Mock Shop, 2023 - Present\nBuilt shopping pages in React.",
     "Cart Demo: React shopping cart.", "Open source contributor."),
]


def resume_data(name, education, skills, experience, projects, achievements):
    """The same made-up person as filled-in resume builder details."""
    degree, _, year = education.rpartition(", ")
    words = skills.split(", ")
    data = {
        "name": name, "email": f"{name.split()[0].lower()}@example.com",
        "phone": "+91 90000 00000", "skills": skills,
        "summary": (f"{degree} graduate with working knowledge of {words[0]} and "
                    f"{words[1]}. Looking for a role to use these skills and keep learning."),
        "education": [{"degree": degree, "school": "Example College", "year": year}],
        "achievements": "\n".join(line for line in achievements.splitlines()
                                  if not line.startswith("Certified")),
        "certifications": "\n".join(line for line in achievements.splitlines()
                                    if line.startswith("Certified")),
        "design": "classic",
    }
    job, _, details = experience.partition("\n")
    if ", " in job:
        role, org, period = job.split(", ", 2)
        data["experience"] = [{"role": role, "org": org, "period": period,
                               "details": details}]
    title, _, about = projects.partition(": ")
    data["projects"] = [{"title": title, "details": about[:1].upper() + about[1:]}]
    return data


def pdf_bytes(text):
    document = pymupdf.open()
    page = document.new_page()
    if text:
        page.insert_textbox(pymupdf.Rect(60, 60, 535, 780), text, fontsize=11)
    data = document.tobytes()
    document.close()
    return data


def files():
    """Yield (file name, content) for every sample resume."""
    for number, person in enumerate(PEOPLE):
        stem, data = person[0].replace(" ", "_"), resume_data(*person)
        if number % 2:
            yield stem + ".docx", resume_builder.make_docx(data)
        else:
            yield stem + ".pdf", resume_builder.make_pdf(data, NOTE)
