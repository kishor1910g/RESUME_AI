"""Fictional resumes used for the demo and for testing."""
import io

import docx
import pymupdf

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


def resume_text(name, education, skills, experience, projects, achievements):
    first = name.split()[0].lower()
    text = (f"{name}\n{first}@example.com | +91 90000 00000\n\n"
            f"SUMMARY\nFictional sample resume for testing.\n\n"
            f"SKILLS\n{skills}\n\nEDUCATION\n{education}\n\n"
            f"EXPERIENCE\n{experience}\n\nPROJECTS\n{projects}\n")
    if achievements:
        text += f"\nACHIEVEMENTS\n{achievements}\n"
    return text


def pdf_bytes(text):
    document = pymupdf.open()
    page = document.new_page()
    if text:
        page.insert_textbox(pymupdf.Rect(60, 60, 535, 780), text, fontsize=11)
    data = document.tobytes()
    document.close()
    return data


def docx_bytes(text):
    buffer = io.BytesIO()
    document = docx.Document()
    for line in text.splitlines():
        document.add_paragraph(line)
    document.save(buffer)
    return buffer.getvalue()


def files():
    """Yield (file name, content) for every sample resume."""
    for number, person in enumerate(PEOPLE):
        stem = person[0].replace(" ", "_")
        if number % 2:
            yield stem + ".docx", docx_bytes(resume_text(*person))
        else:
            yield stem + ".pdf", pdf_bytes(resume_text(*person))
