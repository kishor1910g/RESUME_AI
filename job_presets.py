"""Ready-made job profiles for common roles (all fields can be edited)."""

PRESETS = {
    "Python developer": {
        "title": "Junior Python Developer",
        "description": "Build and maintain web applications in Python. Design database queries, create REST APIs and work with Git in a team.",
        "required_skills": "Python, SQL, Git",
        "preferred_skills": "Flask, Django, REST API, Docker"},
    "Web developer": {
        "title": "Frontend Web Developer",
        "description": "Create responsive, accessible web pages and interfaces, connect them to APIs and improve loading speed.",
        "required_skills": "HTML, CSS, JavaScript",
        "preferred_skills": "React, Bootstrap, TypeScript, Git"},
    "Data analyst": {
        "title": "Data Analyst",
        "description": "Collect and clean data, write SQL queries, build reports and dashboards and explain findings to the team.",
        "required_skills": "SQL, Excel, Data Analysis",
        "preferred_skills": "Python, Pandas, Power BI, Tableau"},
    "AI / ML engineer": {
        "title": "Machine Learning Engineer",
        "description": "Prepare data, train and test machine learning models and put them into working applications.",
        "required_skills": "Python, Machine Learning, scikit-learn",
        "preferred_skills": "TensorFlow, PyTorch, Computer Vision, Docker"},
    "Embedded / robotics": {
        "title": "Embedded Systems and Robotics Engineer",
        "description": "Program microcontrollers, connect sensors and motors, debug hardware and document the design.",
        "required_skills": "C, Arduino, ESP32",
        "preferred_skills": "Python, ROS, Raspberry Pi, IoT"},
    "Staff nurse": {
        "title": "Staff Nurse",
        "description": "Care for patients, give medicines as prescribed, record vital signs and work with doctors on each shift.",
        "required_skills": "Nursing, Patient Care",
        "preferred_skills": "Emergency Care, Communication",
        "education": "Diploma or B.Sc Nursing"},
    "Lab technician": {
        "title": "Medical Lab Technician",
        "description": "Collect samples, run laboratory tests, keep equipment calibrated and record results accurately.",
        "required_skills": "Phlebotomy, Sample Testing",
        "preferred_skills": "Quality Control, Communication",
        "education": "Diploma"},
    "Pharmacist": {
        "title": "Pharmacist",
        "description": "Dispense prescriptions, advise patients on medicines and manage pharmacy stock and records.",
        "required_skills": "Pharmacology, Dispensing",
        "preferred_skills": "Inventory Management, Communication",
        "education": "B.Pharm"},
    "Accounts executive": {
        "title": "Accounts Executive",
        "description": "Maintain books of accounts, reconcile bank statements, prepare GST returns and monthly reports.",
        "required_skills": "Accounting, Tally, GST",
        "preferred_skills": "Excel, Communication"},
    "Mechanical engineer": {
        "title": "Mechanical Design Engineer",
        "description": "Design machine parts, prepare drawings, support production and check quality on the shop floor.",
        "required_skills": "AutoCAD, SolidWorks",
        "preferred_skills": "Quality Control, MATLAB"},
    "Teacher": {
        "title": "School Teacher",
        "description": "Plan lessons, teach classes, assess students and keep parents informed about progress.",
        "required_skills": "Teaching, Lesson Planning",
        "preferred_skills": "Communication, Classroom Management",
        "education": "Bachelor's degree"},
    "Sales and marketing": {
        "title": "Sales and Marketing Executive",
        "description": "Find new customers, present products, run campaigns and follow up to meet monthly targets.",
        "required_skills": "Sales, Marketing, Communication",
        "preferred_skills": "SEO, Excel"},
    "Marine engineer": {
        "title": "Marine Engineer Trainee",
        "description": "Maintain ship engines and systems, follow safety rules at sea and in the yard, and record repairs.",
        "required_skills": "Marine Engineering, Safety Management, Preventive Maintenance",
        "preferred_skills": "AutoCAD, SolidWorks, Teamwork"},
    "Port operations": {
        "title": "Port Operations Executive",
        "description": "Plan berth and cargo movement, coordinate with ships and trucks, and keep the yard safe and on time.",
        "required_skills": "Port Operations, Supply Chain, Safety Management",
        "preferred_skills": "Excel, Communication, Ship Handling"},
    "Textile designer": {
        "title": "Textile Designer",
        "description": "Create fabric patterns and colour ranges, prepare samples and work with the production team.",
        "required_skills": "Textile Design, Figma, Communication",
        "preferred_skills": "Marketing, Teamwork"},
    "Textile production": {
        "title": "Textile Production Supervisor",
        "description": "Run spinning or weaving lines, keep output and quality on target and lead the shift team.",
        "required_skills": "Textile Production, Quality Control, Leadership",
        "preferred_skills": "Preventive Maintenance, Excel"},
    "Agronomist": {
        "title": "Agronomist",
        "description": "Advise farmers on crops, soil and protection, run field trials and report results.",
        "required_skills": "Agronomy, Crop Management, Communication",
        "preferred_skills": "Data Analysis, Excel"},
    "Civil engineer": {
        "title": "Civil Site Engineer",
        "description": "Read drawings, supervise site work, track materials and progress and follow safety rules.",
        "required_skills": "Civil Engineering, AutoCAD, Site Supervision",
        "preferred_skills": "Project Management, Surveying, Safety Management"},
    "Hotel operations": {
        "title": "Hotel Operations Executive",
        "description": "Look after guest arrival, rooms and service teams and solve guest problems quickly.",
        "required_skills": "Hospitality, Customer Service, Communication",
        "preferred_skills": "Teamwork, Leadership"},
    "Travel consultant": {
        "title": "Travel Consultant",
        "description": "Plan trips, book tickets and stays, and advise customers on routes, costs and rules.",
        "required_skills": "Travel Planning, Customer Service, Sales",
        "preferred_skills": "Communication, Excel"},
    "Power engineer": {
        "title": "Power Plant Engineer",
        "description": "Operate and maintain electrical equipment, read plant data and follow safety procedures.",
        "required_skills": "Electrical Engineering, Preventive Maintenance, Safety Management",
        "preferred_skills": "AutoCAD, Problem Solving, Data Analysis"},
    "Solar engineer": {
        "title": "Solar Project Engineer",
        "description": "Design and commission solar plants, monitor performance and prepare reports.",
        "required_skills": "Solar Energy, Electrical Engineering, AutoCAD",
        "preferred_skills": "Project Management, Python, Excel"},
    "Media editor": {
        "title": "Video Editor and Content Producer",
        "description": "Edit video, write scripts and captions and publish content on a schedule.",
        "required_skills": "Video Editing, Content Writing, Communication",
        "preferred_skills": "Figma, SEO, Teamwork"},
    "Aircraft technician": {
        "title": "Aircraft Maintenance Technician",
        "description": "Inspect and repair aircraft systems, follow checklists and keep exact records.",
        "required_skills": "Aircraft Maintenance, Safety Management, Quality Control",
        "preferred_skills": "Preventive Maintenance, Teamwork"},
    "Airline service": {
        "title": "Airport Customer Service Executive",
        "description": "Help passengers with check-in, boarding and changes, and handle problems calmly.",
        "required_skills": "Customer Service, Communication, Teamwork",
        "preferred_skills": "First Aid, Problem Solving"},
    "Mining engineer": {
        "title": "Mining Engineer Trainee",
        "description": "Plan mine work, survey sites, check ventilation and safety and report output.",
        "required_skills": "Mining Engineering, Surveying, Safety Management",
        "preferred_skills": "AutoCAD, Excel, Teamwork"},
    "Metallurgist": {
        "title": "Metallurgist",
        "description": "Test metals and alloys, control furnace and rolling quality and improve yield.",
        "required_skills": "Metallurgy, Quality Control, Data Analysis",
        "preferred_skills": "Excel, Problem Solving"},
    "Network engineer": {
        "title": "Network Engineer",
        "description": "Set up and monitor networks, fix outages and keep service quality high.",
        "required_skills": "Networking, Linux, Problem Solving",
        "preferred_skills": "Python, Communication"},
    "Automobile engineer": {
        "title": "Automobile Design Engineer",
        "description": "Design and test vehicle parts, prepare drawings and work with suppliers on quality.",
        "required_skills": "Automotive Engineering, SolidWorks, Quality Control",
        "preferred_skills": "AutoCAD, Problem Solving, Teamwork"},
    "Pharma quality": {
        "title": "Quality Control Analyst",
        "description": "Test raw materials and medicines, record results and follow good laboratory practice.",
        "required_skills": "Quality Control, Sample Testing, Pharmacology",
        "preferred_skills": "Excel, Teamwork"},
    "Supply chain": {
        "title": "Supply Chain Coordinator",
        "description": "Plan deliveries, track stock levels, coordinate with suppliers and reduce delays.",
        "required_skills": "Supply Chain, Inventory Management, Excel",
        "preferred_skills": "SQL, Communication"},
}
