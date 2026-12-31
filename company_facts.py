"""General facts about the listed companies, for their page in the portal.

These are well-known public facts typed in for the demo.  They were not sent
by the companies.  Whatever a company account enters on its own profile page
is shown in place of these.  A blank year or website means it was left out."""

# name | founded | website | what it does
_FACTS = """Zoho|1996|zoho.com|Makes business software used through the web, including tools for sales, email, accounts and office documents. It is known for running development work from smaller towns such as Tenkasi as well as Chennai.
Tata Consultancy Services|1968|tcs.com|Builds and runs computer systems for banks, shops, airlines and governments around the world. It is part of the Tata group.
Infosys|1981|infosys.com|Provides software development, consulting and digital services to large companies. It runs a large training campus in Mysuru for new graduates.
Wipro|1945|wipro.com|Began as a vegetable oil maker and is now an IT services and consulting company working with clients in many countries.
Google|1998|about.google|Runs Google Search, Android, YouTube and Google Cloud. Its India offices work on engineering, cloud and sales.
Freshworks|2010|freshworks.com|Makes customer support, sales and IT service software. It started in Chennai and now also has its head office in the United States.
HCLTech||hcltech.com|Provides IT services, engineering and software products to companies around the world.
Bosch|1886|bosch.in|A German engineering group that makes vehicle parts, power tools, home appliances and industrial technology. Coimbatore is one of its software and engineering centres in India.
GreyOrange|2011|greyorange.com|Makes robots and software that move and sort goods inside warehouses.
Quick Heal||quickheal.co.in|Makes antivirus and security software for homes and businesses.
Swiggy|2014|swiggy.com|Runs an app for food delivery, quick grocery delivery and eating out in Indian cities.
NVIDIA|1993|nvidia.com|Designs graphics processors and the chips and software used to train and run AI.
Honeywell|1906|honeywell.com|Makes control systems and equipment for buildings, factories and aircraft.
Oracle|1977|oracle.com|Makes database software, business applications and cloud services.
Cognizant|1994|cognizant.com|Provides IT services, consulting and business support. It began in Chennai and has a large share of its staff in India.
Tech Mahindra|1986|techmahindra.com|Provides IT services, with much of its work in telecom networks. It is part of the Mahindra group.
Microsoft|1975|microsoft.com|Makes Windows, Office, the Azure cloud and developer tools. Hyderabad is home to its large India development centre.
Accenture|1989|accenture.com|Advises companies on strategy and builds and runs their technology.
Apollo Hospitals|1983|apollohospitals.com|Started with one hospital in Chennai and now runs hospitals, clinics, pharmacies and online health services.
Fortis Healthcare||fortishealthcare.com|Runs hospitals and diagnostic centres in several Indian cities.
Dr. Lal PathLabs|1949|lalpathlabs.com|Runs laboratories and collection centres for blood and other medical tests.
Sun Pharma|1983|sunpharma.com|Makes generic and speciality medicines and sells them in India and many other countries.
Siemens Healthineers||siemens-healthineers.com|Makes scanners, laboratory equipment and software used in hospitals.
Practo|2008|practo.com|Helps people find doctors, book visits and consult online, and gives clinics software to manage patients.
Manipal Hospitals||manipalhospitals.com|Runs multi-speciality hospitals across India.
MedPlus|2006|medplusmart.com|Runs a chain of medicine shops and an online pharmacy.
Metropolis Healthcare||metropolisindia.com|Runs laboratories that carry out medical tests for patients and hospitals.
Biocon|1978|biocon.com|Develops medicines made with biotechnology, including insulin and treatments for cancer.
HDFC Bank|1994||A private bank offering accounts, loans, cards and services for businesses through branches and online.
Razorpay|2014|razorpay.com|Lets businesses accept online payments and manage payouts and payroll.
ICICI Bank|1994||A private bank offering accounts, loans, cards and investment services.
LIC|1956|licindia.in|A government-owned company that sells life insurance and pension plans across India.
Axis Bank|1993||A private bank offering accounts, loans and cards to people and businesses.
Zerodha|2010|zerodha.com|Runs an online platform for buying and selling shares and mutual funds.
Larsen & Toubro|1938|larsentoubro.com|Builds roads, metro lines, power plants and factories, and makes heavy engineering equipment.
Ashok Leyland|1948|ashokleyland.com|Makes trucks, buses, light vehicles, engines and defence vehicles. It is part of the Hinduja group and has its head office in Chennai.
Titan Company|1984|titancompany.in|Makes and sells watches, jewellery and eyewear through brands such as Titan, Tanishq and Fastrack. It began as a joint venture of the Tata group and TIDCO.
Siemens|1847|siemens.com|Makes automation, power and transport technology for factories, buildings and railways.
Tata Motors|1945|tatamotors.com|Makes cars, electric vehicles, trucks and buses.
Britannia|1892|britannia.co.in|Makes biscuits, bread, cakes and dairy foods. Its brands include Good Day and Marie Gold.
Vedantu||vedantu.com|Teaches school students through live online classes and test preparation.
Unacademy|2015|unacademy.com|Offers online classes and practice for competitive exams.
upGrad|2015|upgrad.com|Offers online degrees and career courses, often with universities.
BYJU'S|2011|byjus.com|Made learning apps and classes for school students and exam preparation.
Reliance Retail|2006|relianceretail.com|Runs stores and online shops for groceries, electronics and fashion. It is part of the Reliance group.
Flipkart|2007|flipkart.com|Runs an online shopping site and app selling electronics, fashion and everyday goods.
DMart|2002|dmartindia.com|Runs large supermarkets selling food, clothing and household goods at low prices.
Delhivery|2011|delhivery.com|Delivers parcels and freight and runs warehouses for online sellers and businesses.
Blue Dart|1983|bluedart.com|Delivers documents and parcels by air and road across India.
Shipping Corporation of India|1961|shipindia.com|Runs ships that carry oil, bulk goods and containers.
Cochin Shipyard|1972|cochinshipyard.in|Builds and repairs ships, including India's first home-built aircraft carrier, INS Vikrant.
Mazagon Dock Shipbuilders||mazagondock.in|Builds warships and submarines for the Indian Navy.
Great Eastern Shipping|1948|greatship.com|Owns ships that carry crude oil, oil products, gas and dry goods.
Adani Ports|1998|adaniports.com|Runs ports and cargo terminals, including the port at Mundra in Gujarat.
Arvind|1931|arvind.com|Makes denim and other fabrics and garments for clothing brands.
Raymond|1925|raymond.in|Known for suiting fabrics and ready-made clothing for men.
Welspun|1985||Makes towels, bed sheets and other home textiles, many of them for export.
Page Industries|1994|pageind.com|Makes and sells Jockey innerwear and leisure wear in India.
KPR Mill|1984|kprmilllimited.com|Makes yarn, knitted fabric and garments in Tamil Nadu.
Trident|1990|tridentindia.com|Makes towels, bed linen, yarn and paper.
UPL|1969|upl-ltd.com|Makes crop protection products and seeds used by farmers in many countries.
Coromandel International||coromandel.biz|Makes fertilisers and crop protection products. It is part of the Murugappa group.
Godrej Agrovet|1991|godrejagrovet.com|Makes animal feed, crop protection products and palm oil.
Kaveri Seed|1976|kaveriseeds.in|Develops and sells hybrid seeds for crops such as cotton, maize and rice.
Rallis India||rallis.com|Makes crop protection products and seeds. It is part of the Tata group.
Tata Projects|1979|tataprojects.com|Builds power plants, metro lines, railways and large buildings.
Shapoorji Pallonji|1865|shapoorjipallonji.com|Builds offices, homes, stadiums and infrastructure.
NCC Limited|1978|ncclimited.com|Builds roads, buildings, water supply systems and railway projects.
DLF|1946|dlf.in|Develops homes, offices and shopping centres, and planned much of modern Gurugram.
UltraTech Cement||ultratechcement.com|Makes cement and ready-mix concrete. It is part of the Aditya Birla group.
Godrej Properties|1990|godrejproperties.com|Develops homes and offices in large Indian cities.
Indian Hotels Company||ihcltata.com|Runs Taj, Vivanta and Ginger hotels. It is part of the Tata group.
ITC Hotels||itchotels.com|Runs luxury and business hotels across India.
Oberoi Hotels|1934|oberoihotels.com|Runs luxury hotels and resorts under the Oberoi and Trident names.
Lemon Tree Hotels|2002|lemontreehotels.com|Runs mid-priced and economy hotels, and is known for hiring people with disabilities.
MakeMyTrip|2000|makemytrip.com|Sells flights, hotels, trains, buses and holidays online.
Thomas Cook India|1881|thomascook.in|Sells holidays and business travel and changes foreign currency.
NTPC|1975|ntpc.co.in|A government-owned company that generates electricity from coal, gas, water and the sun.
Tata Power||tatapower.com|Generates and supplies electricity, and installs rooftop solar and vehicle chargers.
Adani Green Energy|2015|adanigreenenergy.com|Builds and runs solar and wind power plants.
ONGC|1956|ongcindia.com|A government-owned company that explores for and produces oil and natural gas.
Indian Oil|1959|iocl.com|A government-owned company that refines oil and sells petrol, diesel and Indane cooking gas.
Suzlon|1995|suzlon.com|Makes, installs and looks after wind turbines.
Sun TV Network|1993||Runs television channels in Tamil and other languages, and FM radio stations.
Zee Entertainment|1992||Runs television channels and makes films, shows and digital content.
Network18|||Runs news channels, news sites and entertainment media.
PVR INOX||pvrcinemas.com|Runs cinema halls across India. It was formed when PVR and INOX merged.
Hindustan Aeronautics|1940|hal-india.co.in|A government-owned company that builds and repairs aircraft and helicopters, including the Tejas fighter.
IndiGo|2006|goindigo.in|Runs low-cost passenger flights within India and to other countries.
Air India|1932|airindia.com|Runs passenger flights within India and to other countries. It returned to the Tata group in 2022.
Airports Authority of India|1995|aai.aero|A government body that runs many airports and guides air traffic over India.
Akasa Air|2021|akasaair.com|A passenger airline that started flying in 2022.
Tata Steel|1907|tatasteel.com|Mines iron ore and makes steel. Its first plant is in Jamshedpur.
JSW Steel||jsw.in|Makes steel for construction, vehicles and appliances.
Coal India|1975|coalindia.in|A government-owned company that mines most of India's coal.
Hindalco|1958|hindalco.com|Makes aluminium and copper products. It is part of the Aditya Birla group.
NMDC|1958|nmdc.co.in|A government-owned company that mines iron ore.
Vedanta||vedantalimited.com|Produces zinc, aluminium, iron ore, oil and gas.
Bharti Airtel|1995|airtel.in|Provides mobile, broadband and business networks in India and Africa.
Jio Platforms||jio.com|Provides mobile and home internet services and digital apps. It is part of the Reliance group.
Vodafone Idea|2018|myvi.in|Provides mobile services under the Vi name. It was formed when Vodafone India and Idea merged.
BSNL|2000|bsnl.co.in|A government-owned company that provides telephone, mobile and broadband services.
Maruti Suzuki|1981|marutisuzuki.com|Makes passenger cars such as the Swift, Baleno and WagonR.
Mahindra and Mahindra|1945|mahindra.com|Makes SUVs, tractors, electric vehicles and commercial vehicles.
Hero MotoCorp|1984|heromotocorp.com|Makes motorcycles and scooters such as the Splendor.
TVS Motor|1978|tvsmotor.com|Makes motorcycles, scooters and three wheelers. Its main plant is in Hosur.
Bajaj Auto|1945|bajajauto.com|Makes motorcycles such as the Pulsar and three wheelers, and sells them in many countries.
Royal Enfield|1901|royalenfield.com|Makes motorcycles such as the Bullet and Classic at plants near Chennai. It is part of Eicher Motors.
Dr. Reddy's Laboratories|1984|drreddys.com|Makes generic medicines and the ingredients used in medicines.
Cipla|1935|cipla.com|Makes medicines and is well known for inhalers and low-cost HIV treatment.
Lupin|1968|lupin.com|Makes medicines, including treatments for tuberculosis, heart disease and breathing problems.
Zydus Lifesciences|1952|zyduslife.com|Makes medicines, vaccines and health products. It was earlier called Cadila Healthcare.
Aurobindo Pharma|1986|aurobindo.com|Makes generic medicines and their ingredients, mostly for export.
Hindustan Unilever|1933|hul.co.in|Makes everyday goods such as Surf Excel, Lux and Bru.
ITC|1910|itcportal.com|Makes packaged foods, paper, stationery and cigarettes. Its brands include Aashirvaad and Sunfeast.
Nestle India||nestle.in|Makes packaged foods and drinks such as Maggi and Nescafe.
Dabur|1884|dabur.com|Makes Ayurvedic and personal care products such as Chyawanprash and Vatika.
Amul|1946|amul.com|A dairy cooperative owned by milk farmers in Gujarat. It makes milk, butter, cheese and ice cream."""

FACTS = {}
for _line in _FACTS.splitlines():
    _name, _year, _site, _text = _line.split("|")
    FACTS[_name] = {"founded": _year, "description": _text,
                    "website": "https://www." + _site if _site and
                    _site not in ("about.google", "aai.aero") else
                    ("https://" + _site if _site else "")}

SHOWN = ("description", "founded", "employees", "website", "locations",
         "hiring")


def for_page(company):
    """What to show: the company's own words first, then the general facts.
    Returns (details, names of the general facts that were used)."""
    general = FACTS.get(company["name"], {})
    details, used = {}, []
    for name in SHOWN:
        details[name] = company[name] or general.get(name, "")
        if not company[name] and general.get(name):
            used.append(name)
    return details, used
