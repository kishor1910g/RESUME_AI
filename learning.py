"""A short, offline study plan for a skill that a resume does not show."""

# skill: (learn the basics, practise, something to show)
PLANS = {
    "Python": ("variables, functions, lists and dictionaries", "solve small problems and read files", "a script that cleans a real data file"),
    "Java": ("classes, objects and collections", "write small console programs", "a student record system"),
    "JavaScript": ("variables, functions, the DOM and events", "make pages react to clicks and forms", "a to-do list that saves its items"),
    "TypeScript": ("types and interfaces", "convert a small JavaScript project", "a typed version of your to-do list"),
    "HTML": ("page structure, forms and tables", "copy the layout of simple pages", "your own portfolio page"),
    "CSS": ("the box model, flexbox and grid", "make one page work on a phone", "a responsive portfolio"),
    "React": ("components, props and state", "build forms and lists", "a small app that reads from an API"),
    "Flask": ("routes, templates and forms", "add a database and login", "a notes app with sign in"),
    "Django": ("models, views and the admin", "build create, edit and delete pages", "a library system"),
    "SQL": ("SELECT, WHERE, JOIN and GROUP BY", "write queries on a sample database", "a report with five useful queries"),
    "Git": ("commit, branch and merge", "use it for every small project", "a public repository with clear history"),
    "REST API": ("requests, methods and status codes", "call a public API from code", "an API with four working routes"),
    "Docker": ("images, containers and Dockerfiles", "put one of your apps in a container", "a project that runs with one command"),
    "Machine Learning": ("training, testing and accuracy", "try scikit-learn on a small dataset", "a model with an honest test score"),
    "Pandas": ("tables, filtering and grouping", "clean a messy spreadsheet", "a short analysis with charts"),
    "=Excel": ("formulas, lookups and pivot tables", "rebuild a monthly budget", "a dashboard sheet"),
    "Power BI": ("importing data and visuals", "build charts from a spreadsheet", "a one-page dashboard"),
    "Arduino": ("pins, sensors and serial output", "read a sensor and drive an LED", "a small automatic system"),
    "ESP32": ("Wi-Fi, pins and a web server", "send a sensor reading over Wi-Fi", "a relay you control from a phone"),
    "ROS": ("nodes, topics and messages", "run the beginner tutorials", "a simulated robot that avoids walls"),
    "AutoCAD": ("drawing and editing commands", "redraw real parts with dimensions", "a set of drawings of one assembly"),
    "Communication": ("clear short messages", "explain your project aloud to a friend", "a talk or a written report"),
}
PLANS["Excel"] = PLANS.pop("=Excel")


def plan(skill):
    basics, practise, show = PLANS.get(skill, (
        f"what {skill} is used for and its main ideas",
        f"do a beginner course or supervised practice in {skill}",
        f"one piece of real work where you used {skill}"))
    return [f"Learn: {basics}", f"Practise: {practise}", f"Show it: {show}"]
