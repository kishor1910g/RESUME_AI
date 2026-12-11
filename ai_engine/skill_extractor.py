"""Find skills in text using a dictionary of skill names and their aliases."""
import re

# Canonical name -> other spellings.  A leading "=" means case must match.
SKILLS = {
    "Python": [], "Java": [], "JavaScript": ["JS", "ECMAScript"],
    "TypeScript": [], "C++": ["CPP"], "C#": ["C Sharp"], "PHP": [],
    "Ruby": [], "=Go": ["Golang"], "=Rust": [], "Kotlin": [], "=Swift": [],
    "MATLAB": [], "HTML": ["HTML5"], "CSS": ["CSS3"], "Bootstrap": [],
    "Tailwind CSS": ["Tailwind"], "React": ["React.js", "ReactJS"],
    "Angular": ["AngularJS"], "Vue.js": ["Vue", "VueJS"],
    "Node.js": ["NodeJS", "=Node"], "Express.js": ["ExpressJS"],
    "Flask": [], "Django": [], "FastAPI": [], "Spring Boot": ["SpringBoot"],
    ".NET": ["Dotnet", "ASP.NET"],
    "SQL": [], "MySQL": [], "PostgreSQL": ["Postgres"], "SQLite": [],
    "MongoDB": ["Mongo"], "Redis": [], "Oracle": [], "Firebase": [],
    "REST API": ["REST APIs", "RESTful", "=REST"], "GraphQL": [],
    "Git": [], "GitHub": [], "Docker": [], "Kubernetes": ["K8s"],
    "Jenkins": [], "CI/CD": ["CICD"], "AWS": ["Amazon Web Services"],
    "Azure": ["Microsoft Azure"], "Google Cloud": ["GCP"], "Linux": [],
    "Machine Learning": ["=ML"], "Deep Learning": ["=DL"],
    "Artificial Intelligence": ["=AI"],
    "Natural Language Processing": ["=NLP"],
    "Computer Vision": [], "OpenCV": [], "TensorFlow": [], "PyTorch": [],
    "Keras": [], "scikit-learn": ["sklearn", "scikit learn"],
    "NumPy": [], "Pandas": [], "Matplotlib": [],
    "Data Analysis": ["Data Analytics"], "Data Structures": [],
    "Algorithms": [], "OOP": ["Object Oriented Programming",
                              "Object-Oriented Programming"],
    "=Excel": ["MS Excel", "Microsoft Excel"], "Power BI": ["PowerBI"],
    "Tableau": [], "Figma": [], "Android": [], "Flutter": [],
    "Arduino": [], "ESP32": [], "Raspberry Pi": [], "Embedded C": [],
    "ROS": ["ROS2", "Robot Operating System"], "IoT": ["Internet of Things"],
    "AutoCAD": [], "SolidWorks": [],
    "Communication": ["Communication Skills"], "Teamwork": ["Team Work"],
    "Leadership": [], "Problem Solving": ["Problem-Solving"],
    "Nursing": ["Nurse"], "Patient Care": [], "Emergency Care": ["First Aid"],
    "Phlebotomy": ["Blood Collection"], "Sample Testing": ["Lab Testing"],
    "Pharmacology": [], "Dispensing": [], "Inventory Management": ["Stock Management"],
    "Accounting": ["Accounts", "Bookkeeping"], "Tally": ["Tally ERP", "TallyPrime"],
    "=GST": [], "Quality Control": ["=QC"], "Teaching": [], "Lesson Planning": [],
    "Classroom Management": [], "=Sales": [], "Marketing": [], "=SEO": [],
    "Supply Chain": ["Logistics"], "Customer Service": [],
    "Marine Engineering": ["Marine Engine"], "Ship Handling": ["Navigation"],
    "Port Operations": ["Port Management"],
    "Safety Management": ["HSE", "Workplace Safety", "Safety Compliance"],
    "Preventive Maintenance": ["Equipment Maintenance"],
    "Textile Design": ["Fabric Design"], "Textile Production": ["Spinning", "Weaving"],
    "Agronomy": ["Crop Science"], "Crop Management": ["Crop Protection"],
    "Civil Engineering": ["Structural Design"], "Project Management": ["Project Planning"],
    "Site Supervision": ["Site Management"], "Surveying": [],
    "Hospitality": ["Hotel Management"], "Travel Planning": ["Tour Planning", "Ticketing"],
    "Electrical Engineering": ["Power Systems"], "Solar Energy": ["Solar PV", "Renewable Energy"],
    "Video Editing": ["Premiere Pro", "Final Cut"], "Content Writing": ["Copywriting"],
    "Aircraft Maintenance": ["Avionics"], "Mining Engineering": ["Mine Planning"],
    "Metallurgy": ["Materials Science"], "Networking": ["Computer Networks", "TCP/IP"],
    "Automotive Engineering": ["Vehicle Dynamics"],
}
# Too short or too ordinary to trust outside a list of skills.
LIST_ONLY = {"C", "R", "Go"}


def _forms(name):
    """All (spelling, case_sensitive) pairs for one dictionary entry."""
    for spelling in [name] + SKILLS.get(name, []):
        yield spelling.lstrip("="), spelling.startswith("=")


_BY_ALIAS = {}
for _name in SKILLS:
    for _spelling, _ in _forms(_name):
        _BY_ALIAS[_spelling.lower()] = _name


def canonical(skill):
    """'js' -> 'JavaScript'.  Unknown skills are returned unchanged."""
    cleaned = " ".join(skill.split())
    key = _BY_ALIAS.get(cleaned.lower())
    return key.lstrip("=") if key else cleaned


def _pattern(spelling, case_sensitive):
    flags = 0 if case_sensitive else re.IGNORECASE
    body = r"\s+".join(re.escape(part) for part in spelling.split())
    return re.compile(
        r"(?<![A-Za-z0-9&])(?<![A-Za-z0-9]\.)" + body
        + r"(?![A-Za-z0-9+#&]|\.[A-Za-z0-9])", flags)


def _is_list_line(line, spelling):
    """Is this short skill written as an item of a list, or as a language?"""
    item = re.escape(spelling)
    return bool(
        re.search(rf"(?:^|[,:;|/•(])\s*{item}\s*(?:$|[,;|/•).])", line)
        or re.search(rf"(?<![\w&]){item}\s+(?:programming|language)", line))


def find_skill(skill, text):
    """Return the line of text that shows the skill, or None."""
    name = canonical(skill)
    key = _BY_ALIAS.get(name.lower())
    forms = list(_forms(key)) if key else [(name, len(name) <= 2)]
    strict = name in LIST_ONLY
    patterns = [(spelling, _pattern(spelling, case or spelling in LIST_ONLY))
                for spelling, case in forms]
    for line in text.splitlines():
        for spelling, pattern in patterns:
            if not pattern.search(line):
                continue
            if strict and spelling in LIST_ONLY and not _is_list_line(line, spelling):
                continue
            return line.strip()[:200]
    return None


def extract_skills(text):
    """All dictionary skills (plus C and R) found in the text."""
    names = [name.lstrip("=") for name in SKILLS] + ["C", "R"]
    return sorted((n for n in names if find_skill(n, text)), key=str.lower)
