"""Short descriptions and logo badges for the company list."""
import os
import re

ABOUT = {
    "Zoho": "Business software for companies.",
    "Tata Consultancy Services": "IT services and consulting.",
    "Infosys": "IT services and consulting.",
    "Wipro": "IT services and consulting.",
    "Google": "Search, cloud and software products.",
    "Freshworks": "Customer support and IT service software.",
    "HCLTech": "IT services and engineering.",
    "Bosch": "Engineering, vehicle parts and appliances.",
    "GreyOrange": "Warehouse robotics and software.",
    "Quick Heal": "Antivirus and security software.",
    "Swiggy": "Online food and grocery delivery.",
    "NVIDIA": "Graphics processors and AI computing.",
    "Honeywell": "Automation, building and aerospace technology.",
    "Oracle": "Databases and cloud software.",
    "Cognizant": "IT services and consulting.",
    "Tech Mahindra": "IT services for telecom and other industries.",
    "Microsoft": "Software, cloud and devices.",
    "Accenture": "Consulting and technology services.",
    "Apollo Hospitals": "Hospitals, clinics and pharmacies.",
    "Fortis Healthcare": "A hospital network.",
    "Dr. Lal PathLabs": "Diagnostic laboratory tests.",
    "Sun Pharma": "Medicines and pharmaceuticals.",
    "Siemens Healthineers": "Medical imaging and diagnostic equipment.",
    "Practo": "Doctor appointments and online health services.",
    "Manipal Hospitals": "A hospital network.",
    "MedPlus": "Retail pharmacy chain.",
    "Metropolis Healthcare": "Diagnostic laboratory tests.",
    "Biocon": "Biotechnology and medicines.",
    "HDFC Bank": "Private sector bank.",
    "Razorpay": "Online payments for businesses.",
    "ICICI Bank": "Private sector bank.",
    "LIC": "Life insurance.",
    "Axis Bank": "Private sector bank.",
    "Zerodha": "Online stock broking.",
    "Larsen & Toubro": "Engineering and construction.",
    "Ashok Leyland": "Trucks and buses.",
    "Titan Company": "Watches, jewellery and eyewear.",
    "Siemens": "Industrial automation and electrical technology.",
    "Tata Motors": "Motor vehicles.",
    "Britannia": "Biscuits, bread and dairy foods.",
    "Vedantu": "Online classes for students.",
    "Unacademy": "Online exam preparation.",
    "upGrad": "Online courses for working people.",
    "BYJU'S": "Learning apps and classes.",
    "Reliance Retail": "Retail stores and online shopping.",
    "Flipkart": "Online shopping.",
    "DMart": "Supermarket chain.",
    "Delhivery": "Parcel delivery and logistics.",
    "Blue Dart": "Courier and express delivery.",
    "Shipping Corporation of India": "Cargo shipping.",
}

ABOUT.update({
    "Cochin Shipyard": "Ship building and repair.",
    "Mazagon Dock Shipbuilders": "Warships and submarines.",
    "Great Eastern Shipping": "Crude oil and gas shipping.",
    "Adani Ports": "Ports and cargo terminals.",
    "Chowgule Steamships": "Dry cargo and port services.",
    "Arvind": "Denim, shirting and apparel fabrics.",
    "Raymond": "Suiting fabrics and clothing.",
    "Welspun": "Home textiles and towels.",
    "Page Industries": "Innerwear and loungewear.",
    "KPR Mill": "Yarn, fabric and garments.",
    "Trident": "Towels, bed linen and yarn.",
    "UPL": "Crop protection and seeds.",
    "Coromandel International": "Fertilisers and crop care.",
    "Godrej Agrovet": "Animal feed and crop products.",
    "Kaveri Seed": "Hybrid seeds for farmers.",
    "Rallis India": "Agri inputs and crop care.",
    "Tata Projects": "Large construction and infrastructure projects.",
    "Shapoorji Pallonji": "Buildings and infrastructure.",
    "NCC Limited": "Roads, buildings and water projects.",
    "DLF": "Homes and office buildings.",
    "UltraTech Cement": "Cement and concrete.",
    "Godrej Properties": "Residential and commercial property.",
    "Indian Hotels Company": "Taj hotels and resorts.",
    "ITC Hotels": "Luxury hotels.",
    "Oberoi Hotels": "Luxury hotels and resorts.",
    "Lemon Tree Hotels": "Mid-priced hotels.",
    "MakeMyTrip": "Online travel bookings.",
    "Thomas Cook India": "Holidays and foreign exchange.",
    "NTPC": "Electric power generation.",
    "Tata Power": "Power generation and distribution.",
    "Adani Green Energy": "Solar and wind power.",
    "ONGC": "Oil and gas exploration.",
    "Indian Oil": "Petroleum refining and fuel.",
    "Suzlon": "Wind turbines.",
    "Sun TV Network": "Television and radio.",
    "Zee Entertainment": "Television channels and content.",
    "Network18": "News and entertainment media.",
    "PVR INOX": "Cinema halls.",
    "Hindustan Aeronautics": "Aircraft and helicopters.",
    "IndiGo": "Passenger airline.",
    "Air India": "Passenger airline.",
    "Airports Authority of India": "Airports and air traffic services.",
    "Akasa Air": "Passenger airline.",
    "Tata Steel": "Steel making.",
    "JSW Steel": "Steel making.",
    "Coal India": "Coal mining.",
    "Hindalco": "Aluminium and copper.",
    "NMDC": "Iron ore mining.",
    "Vedanta": "Metals and mining.",
    "Bharti Airtel": "Mobile and broadband networks.",
    "Jio Platforms": "Mobile and digital services.",
    "Vodafone Idea": "Mobile networks.",
    "BSNL": "Telephone and broadband.",
    "Maruti Suzuki": "Passenger cars.",
    "Mahindra and Mahindra": "SUVs, tractors and trucks.",
    "Hero MotoCorp": "Motorcycles and scooters.",
    "TVS Motor": "Two and three wheelers.",
    "Bajaj Auto": "Motorcycles and three wheelers.",
    "Royal Enfield": "Motorcycles.",
    "Dr. Reddy's Laboratories": "Medicines and active ingredients.",
    "Cipla": "Medicines and inhalers.",
    "Lupin": "Medicines for many illnesses.",
    "Zydus Lifesciences": "Medicines and vaccines.",
    "Aurobindo Pharma": "Generic medicines.",
    "Hindustan Unilever": "Soaps, foods and household goods.",
    "ITC": "Foods, paper and consumer goods.",
    "Nestle India": "Packaged foods and drinks.",
    "Dabur": "Ayurvedic and personal care products.",
    "Amul": "Milk and dairy products.",
})

LOGO_TYPES = (".svg", ".png", ".jpg", ".webp")
_COLOURS = ("#0f6b5c", "#7a3e8e", "#b4532a", "#245a8d", "#8a6d0b", "#a23b57",
            "#3f6b2a", "#4a4f8c")


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower().replace("'", "")).strip("-")


def logo_file(static_folder, name):
    """The logo the project owner put in static/logos, if there is one."""
    for extension in LOGO_TYPES:
        filename = slug(name) + extension
        if os.path.isfile(os.path.join(static_folder, "logos", filename)):
            return "logos/" + filename
    return None


def initials(name):
    words = [w for w in re.findall(r"[A-Za-z]+", name) if w.lower() != "of"]
    if len(words) > 1:
        return (words[0][0] + words[1][0]).upper()
    return name[:2].upper()


def colour(name):
    return _COLOURS[sum(map(ord, name)) % len(_COLOURS)]
