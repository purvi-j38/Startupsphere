"""
Curated seed domain taxonomy and labeled training datasets for StartupSphere's
local NLP classifiers (scikit-learn, Gensim LSI archetype matching, Sentence Transformers).

IMPORTANT: This module contains NO canned report templates (no fake TAM/SAM/SOM,
competitors, SWOT bullets, unit economics, revenue projections, taglines, or roadmaps).
It is used ONLY for domain classification, business-intent classification,
and low-quality/spam submission detection.
"""

# 15-category seed taxonomy covering digital, hardware, industrial, and physical ventures.
STARTUP_ARCHETYPES = [
    {
        "key": "saas",
        "label": "B2B SaaS & Enterprise Software",
        "description": (
            "Cloud-based software as a service platform automating workflows, project management, "
            "CRM, analytics, developer tools, team collaboration, dashboards, subscriptions, API integrations, "
            "and enterprise productivity for businesses and remote teams."
        ),
    },
    {
        "key": "fintech",
        "label": "FinTech & Financial Services",
        "description": (
            "Digital payments, banking, lending, budgeting, personal finance, investing, crypto, "
            "insurance, invoicing, expense tracking, payroll, credit scoring, remittances, "
            "and micro-finance platforms for consumers, freelancers, and merchants."
        ),
    },
    {
        "key": "healthtech",
        "label": "HealthTech & Digital Wellness",
        "description": (
            "Telemedicine, mental health, fitness tracking, nutrition, diagnostics, hospital "
            "management, patient engagement, electronic health records, preventive care, "
            "wearable health analytics, and chronic disease management."
        ),
    },
    {
        "key": "edtech",
        "label": "EdTech & Learning Platforms",
        "description": (
            "Online courses, tutoring, skill development, exam preparation, adaptive learning, "
            "coding bootcamps, language learning, corporate training, LMS platforms, "
            "student productivity, career coaching, and educational AI tutors."
        ),
    },
    {
        "key": "ai_automation",
        "label": "AI, Data & Automation",
        "description": (
            "Artificial intelligence, machine learning, NLP, computer vision, chatbots, copilots, "
            "predictive analytics, document processing, voice assistants, recommendation engines, "
            "and autonomous agent workflows."
        ),
    },
    {
        "key": "ecommerce",
        "label": "E-Commerce, Retail & D2C",
        "description": (
            "Online store, direct-to-consumer brand, fashion, beauty, electronics, retail "
            "marketplace, subscription box, personalized shopping, social commerce, inventory "
            "optimization, and omnichannel retail."
        ),
    },
    {
        "key": "cleantech",
        "label": "CleanTech & Sustainability",
        "description": (
            "Renewable energy, solar, electric vehicles, carbon tracking, recycling, waste "
            "management, circular economy, ESG reporting, water conservation, green buildings, "
            "and climate sustainability solutions."
        ),
    },
    {
        "key": "logistics",
        "label": "Logistics, Supply Chain & Mobility",
        "description": (
            "Delivery, fleet management, last-mile routing, ride-sharing, warehousing, "
            "freight forwarding, cold chain, supply chain visibility, package tracking, "
            "and urban mobility platforms."
        ),
    },
    {
        "key": "foodtech",
        "label": "FoodTech & AgriTech",
        "description": (
            "Food delivery, meal prep, cloud kitchens, restaurant software, farm-to-table, "
            "precision agriculture, crop monitoring, food waste reduction, grocery delivery, "
            "and sustainable nutrition."
        ),
    },
    {
        "key": "marketplace",
        "label": "Marketplace & On-Demand Services",
        "description": (
            "Two-sided marketplace connecting buyers and sellers, freelancers, home services, "
            "tutoring, rentals, event booking, local contractors, peer-to-peer sharing, "
            "and hyperlocal service discovery."
        ),
    },
    {
        "key": "social_community",
        "label": "Social, Creator & Community",
        "description": (
            "Social networks, creator economy platforms, fan memberships, newsletters, podcasts, "
            "events, gaming communities, dating apps, alumni networks, and peer forums."
        ),
    },
    {
        "key": "proptech",
        "label": "PropTech & Real Estate",
        "description": (
            "Rental listings, co-living, tenant and landlord management, commercial leasing, "
            "construction tracking, property valuation, fractional real estate investing, "
            "and mortgage workflows."
        ),
    },
    {
        "key": "hardware_iot",
        "label": "Hardware, IoT & Robotics",
        "description": (
            "Connected sensors, ESP32 or embedded edge devices, smart electronics, wearables, "
            "robotics, drones, prototyping, PCB manufacturing, consumer devices, firmware, "
            "hardware gateways, and physical telemetry products."
        ),
    },
    {
        "key": "manufacturing_industrial",
        "label": "Manufacturing & Industrial Tech",
        "description": (
            "Industry 4.0, smart factories, predictive maintenance, machine downtime reduction, "
            "industrial energy optimization, PLC/SCADA integration, CNC monitoring, plant floor "
            "operations, quality inspection, and B2B manufacturing systems."
        ),
    },
    {
        "key": "local_physical",
        "label": "Local Retail, Hospitality & Physical Services",
        "description": (
            "Neighborhood cafe, specialty coffee shop, bakery, restaurant, salon, spa, fitness "
            "studio, gym, outpatient clinic, boutique store, coworking hub, laundry, repair shop, "
            "and brick-and-mortar foot-traffic businesses."
        ),
    },
]


# Seed taxonomy training data for scikit-learn industry classifier (10 samples x 15 classes = 150)
CATEGORY_TRAINING_DATA = [
    ("cloud saas workflow automation project management team dashboard", "saas"),
    ("b2b software crm subscription analytics integration api enterprise", "saas"),
    ("developer tool ci cd monitoring bug tracking collaboration platform", "saas"),
    ("hr payroll attendance onboarding software for small businesses", "saas"),
    ("accounting invoicing expense management dashboard for startups", "saas"),
    ("no code website builder form automation business software", "saas"),
    ("internal wiki documentation knowledge management portal for engineering teams", "saas"),
    ("customer success helpdesk ticketing platform for growing b2b companies", "saas"),
    ("procurement approval workflow vendor contract renewal tracking software", "saas"),
    ("employee performance review okr goal setting management suite", "saas"),

    ("digital wallet payments instant transfer remittance low fee", "fintech"),
    ("personal finance budgeting savings investment app for gen z", "fintech"),
    ("micro lending credit scoring invoice financing for small merchants", "fintech"),
    ("crypto portfolio tax reporting trading platform blockchain", "fintech"),
    ("insurance comparison claims automation digital insurtech", "fintech"),
    ("expense tracking corporate card fintech banking for freelancers", "fintech"),
    ("wealth management robo advisor retirement portfolio planning app", "fintech"),
    ("estimated tax saving account withholding calculator for self employed workers", "fintech"),
    ("buy now pay later checkout installment financing for retail shoppers", "fintech"),
    ("cross border treasury fx hedging payments for exporters", "fintech"),

    ("telemedicine online doctor consultation video clinic appointment", "healthtech"),
    ("mental health therapy meditation stress tracker wellness app", "healthtech"),
    ("hospital management electronic health record patient portal", "healthtech"),
    ("fitness coaching nutrition meal tracking wearable health analytics", "healthtech"),
    ("diagnostic lab booking medicine delivery chronic care monitoring", "healthtech"),
    ("physiotherapy rehabilitation recovery tracking for patients", "healthtech"),
    ("remote specialist triage medical imaging second opinion clinic platform", "healthtech"),
    ("sleep apnea monitoring blood pressure tracking elder care sensor app", "healthtech"),
    ("dental clinic scheduling treatment plan billing software for dentists", "healthtech"),
    ("fertility tracking prenatal guidance telehealth for expecting mothers", "healthtech"),

    ("online course platform interactive learning exam preparation students", "edtech"),
    ("coding bootcamp career mentorship skill development certification", "edtech"),
    ("language learning gamified vocabulary speaking tutor app", "edtech"),
    ("school lms homework grading attendance parent communication", "edtech"),
    ("corporate training upskilling microlearning employees", "edtech"),
    ("ai study assistant flashcards notes summarization university", "edtech"),
    ("standardized test prep mock exams adaptive practice questions", "edtech"),
    ("vocational trade skills simulator virtual lab training platform", "edtech"),
    ("music instrument tutoring live video lessons for beginners", "edtech"),
    ("k12 math reading comprehension interactive worksheets for kids", "edtech"),

    ("artificial intelligence nlp chatbot automated customer support agent", "ai_automation"),
    ("machine learning predictive analytics demand forecasting model", "ai_automation"),
    ("document ocr extraction contract review summarization automation", "ai_automation"),
    ("computer vision quality inspection defect detection model", "ai_automation"),
    ("voice ai assistant meeting transcription action items", "ai_automation"),
    ("recommendation engine semantic search knowledge base ai copilot", "ai_automation"),
    ("automated legal document parsing clause risk flagging software", "ai_automation"),
    ("autonomous workflow agent email triage data entry automation", "ai_automation"),
    ("deep learning speech synthesis dubbing translation engine", "ai_automation"),
    ("llm rag pipeline internal enterprise search assistant", "ai_automation"),

    ("direct to consumer online store fashion apparel accessories brand", "ecommerce"),
    ("personalized skincare beauty subscription box ecommerce", "ecommerce"),
    ("handcrafted artisan products retail shop shopping cart", "ecommerce"),
    ("social commerce live shopping influencer product storefront", "ecommerce"),
    ("electronics refurbished gadgets online retail warranty", "ecommerce"),
    ("pet supplies eco friendly toys treats ecommerce store", "ecommerce"),
    ("organic cotton clothing online apparel brand direct shipping", "ecommerce"),
    ("specialty coffee beans subscription ecommerce storefront", "ecommerce"),
    ("home decor furniture direct to consumer online retail brand", "ecommerce"),
    ("sports nutrition supplements protein powders online shop", "ecommerce"),

    ("solar rooftop renewable energy monitoring battery storage", "cleantech"),
    ("carbon footprint tracker esg reporting sustainability compliance", "cleantech"),
    ("plastic recycling circular economy waste management platform", "cleantech"),
    ("electric vehicle charging station finder fleet electrification", "cleantech"),
    ("water conservation smart irrigation leak detection sustainability", "cleantech"),
    ("green building energy efficiency audit sensors", "cleantech"),
    ("ev charging load balancing grid tariff battery optimization", "cleantech"),
    ("industrial emissions monitoring net zero offset verification", "cleantech"),
    ("municipal composting organic waste diversion pickup service", "cleantech"),
    ("wind turbine maintenance clean energy analytics", "cleantech"),

    ("last mile delivery route optimization courier fleet tracking", "logistics"),
    ("freight forwarding shipping container supply chain visibility", "logistics"),
    ("warehouse inventory fulfillment automation 3pl logistics", "logistics"),
    ("cold chain temperature monitoring pharmaceutical transport", "logistics"),
    ("ride sharing carpool urban commute mobility platform", "logistics"),
    ("package tracking returns management ecommerce shipping", "logistics"),
    ("truckload broker dispatch automation electronic proof of delivery", "logistics"),
    ("autonomous drone parcel delivery rural cargo routing", "logistics"),
    ("port customs clearance trade logistics documentation platform", "logistics"),
    ("bicycle courier same day hyperlocal parcel delivery network", "logistics"),

    ("cloud kitchen healthy meal prep subscription lunch delivery", "foodtech"),
    ("farm to table organic grocery fresh produce marketplace", "foodtech"),
    ("precision agriculture crop disease detection drone soil sensors", "foodtech"),
    ("surplus food rescue discount bakery restaurant waste app", "foodtech"),
    ("restaurant pos table reservation kitchen display ordering", "foodtech"),
    ("dairy supply chain traceability cold milk delivery", "foodtech"),
    ("plant based alternative protein snack food brand production", "foodtech"),
    ("hydroponic indoor vertical farming automated nutrient control", "foodtech"),
    ("livestock health monitoring smart collar dairy farm software", "foodtech"),
    ("grocery meal kit recipes portioned ingredients weekly box", "foodtech"),

    ("two sided marketplace booking home services plumbers electricians", "marketplace"),
    ("freelance talent platform hiring local designers contractors", "marketplace"),
    ("peer to peer equipment camera tool rental marketplace", "marketplace"),
    ("event venue photographer catering booking marketplace", "marketplace"),
    ("tutoring babysitting neighborhood on demand service app", "marketplace"),
    ("hyperlocal repair laundry cleaning service aggregator", "marketplace"),
    ("marketplace connecting pet owners with vetted local dog walkers", "marketplace"),
    ("booking platform for independent mechanics car wash detailing", "marketplace"),
    ("vintage watch sneaker consignment authentication marketplace", "marketplace"),
    ("b2b wholesale marketplace connecting manufacturers and retailers", "marketplace"),

    ("creator membership fan community newsletter monetization", "social_community"),
    ("niche social network hobby groups events discussion forum", "social_community"),
    ("podcast discovery audio rooms live streaming creators", "social_community"),
    ("gaming guild tournament matchmaking social chat", "social_community"),
    ("dating app verified profiles interest based matching", "social_community"),
    ("alumni association club networking community portal", "social_community"),
    ("professional peer group mastermind forum mentorship club", "social_community"),
    ("book club reading community discussions author live chats", "social_community"),
    ("neighborhood parent group local meetup events social app", "social_community"),
    ("sports fan club watch party ticketing community platform", "social_community"),

    ("verified rental apartment finder zero brokerage real estate", "proptech"),
    ("co living flexible housing roommate matching young professionals", "proptech"),
    ("tenant landlord rent payment maintenance ticket management", "proptech"),
    ("commercial office coworking space booking leasing platform", "proptech"),
    ("construction site project tracking material procurement", "proptech"),
    ("smart home energy security property valuation ai", "proptech"),
    ("fractional real estate investing residential home ownership", "proptech"),
    ("mortgage comparison loan underwriting digital closing platform", "proptech"),
    ("hoa condo association fee billing board communication portal", "proptech"),
    ("short term vacation rental pricing automation guest messaging", "proptech"),

    ("esp32 iot sensor gateway retrofit hardware telemetry streaming", "hardware_iot"),
    ("wearable smart ring biometric hardware device firmware prototype", "hardware_iot"),
    ("autonomous agricultural robot hardware pcb enclosure actuators", "hardware_iot"),
    ("smart home thermostat connected controller zigbee bluetooth device", "hardware_iot"),
    ("industrial vibration temperature wireless sensor node battery powered", "hardware_iot"),
    ("consumer drone camera hardware gimbal flight controller", "hardware_iot"),
    ("medical diagnostic handheld hardware cartridge reader device", "hardware_iot"),
    ("smart waste bin ultrasonic fill level iot hardware node", "hardware_iot"),
    ("edge computing gateway box embedded linux rugged enclosure", "hardware_iot"),
    ("electronic lock access control rfid nfc hardware product", "hardware_iot"),

    ("industry 4.0 smart factory predictive maintenance downtime reduction", "manufacturing_industrial"),
    ("manufacturing plant energy optimization machine telemetry dashboard", "manufacturing_industrial"),
    ("plc scada retrofit legacy cnc machine monitoring industrial operating system", "manufacturing_industrial"),
    ("automotive component factory production scheduling oee analytics", "manufacturing_industrial"),
    ("pharmaceutical chemical plant batch quality control automation", "manufacturing_industrial"),
    ("textile food processing factory electricity cost monitoring", "manufacturing_industrial"),
    ("factory floor equipment failure prediction sensor alerts", "manufacturing_industrial"),
    ("industrial maintenance cmms spare parts inventory reliability engineering", "manufacturing_industrial"),
    ("metal fabrication welding line defect tracking throughput software", "manufacturing_industrial"),
    ("mid sized manufacturing unit unified operational visibility platform", "manufacturing_industrial"),

    ("neighborhood specialty coffee cafe walk in seating morning commuters", "local_physical"),
    ("artisan bakery pastry shop storefront fresh daily bread", "local_physical"),
    ("boutique pilates yoga fitness studio monthly memberships local", "local_physical"),
    ("family casual dining restaurant table service local neighborhood", "local_physical"),
    ("hair salon grooming barbershop spa appointments foot traffic", "local_physical"),
    ("dental clinic physiotherapy center walk in patient care neighborhood", "local_physical"),
    ("independent bookstore stationery gift shop high street retail", "local_physical"),
    ("dry cleaning tailoring shoe repair storefront neighborhood service", "local_physical"),
    ("local coworking study lounge hourly desk passes near university", "local_physical"),
    ("car wash auto detailing garage bay service local customers", "local_physical"),
]


# Seed training data for scikit-learn business-intent classifier (5 samples x 14 classes = 70)
INTENT_TRAINING_DATA = [
    ("automate team workflows dashboard analytics subscription b2b software crm api", "B2B SaaS Platform"),
    ("enterprise compliance reporting tool monthly seat pricing integrations", "B2B SaaS Platform"),
    ("management portal for clinics schools restaurants or small businesses", "B2B SaaS Platform"),
    ("monitoring software for commercial buildings alerts analytics audit exports", "B2B SaaS Platform"),
    ("cloud workspace helping teams track renewals tickets approvals okrs", "B2B SaaS Platform"),

    ("connect buyers and sellers two sided booking commission peer to peer", "Two-Sided Marketplace"),
    ("on demand local service providers freelancers verified reviews matching", "Two-Sided Marketplace"),
    ("rental listing platform connecting hosts renters and contractors", "Two-Sided Marketplace"),
    ("marketplace booking home services plumbers electricians repair", "Two-Sided Marketplace"),
    ("peer to peer equipment sharing vetting escrow booking transactions", "Two-Sided Marketplace"),

    ("mobile app for consumers daily habits wellness budgeting fitness tracking", "Consumer Mobile App"),
    ("personal productivity lifestyle social discovery app freemium subscription", "Consumer Mobile App"),
    ("daily habit tracker journaling meditation reminders consumer app", "Consumer Mobile App"),
    ("consumer pocket assistant meal planner sleep alarm habit streaks", "Consumer Mobile App"),
    ("mobile travel itinerary planner expense splitter for vacation groups", "Consumer Mobile App"),

    ("instant payments lending wallet investing credit insurance fintech banking", "Financial Service / FinTech"),
    ("digital payments automated invoicing cross border bank transfers fx fees tax", "Financial Service / FinTech"),
    ("freelancer accounting reconciliation wire fees settlement expense card", "Financial Service / FinTech"),
    ("automated tax withholding savings vault retirement portfolio credit score", "Financial Service / FinTech"),
    ("merchant payout settlement salary advance buy now pay later checkout", "Financial Service / FinTech"),

    ("telemedicine online doctor consultation video clinic patient monitoring", "HealthTech / Digital Care"),
    ("chronic care medication reminders wearable glucose health tracking hospital", "HealthTech / Digital Care"),
    ("mental health therapy licensed physicians hipaa clinical diagnosis", "HealthTech / Digital Care"),
    ("remote specialist triage medical imaging dental clinic scheduling", "HealthTech / Digital Care"),
    ("elder care health sensors fertility guidance physiotherapy recovery", "HealthTech / Digital Care"),

    ("ai machine learning nlp computer vision chatbot copilot automation model", "AI / Automation Product"),
    ("document extraction summarization predictive analytics voice assistant agent", "AI / Automation Product"),
    ("intelligent anomaly detection neural network recommendation engine", "AI / Automation Product"),
    ("automated legal contract clause parsing defect inspection camera", "AI / Automation Product"),
    ("speech transcription translation autonomous email triage workflow agent", "AI / Automation Product"),

    ("online store direct to consumer brand apparel skincare products shipping", "E-Commerce / D2C Brand"),
    ("retail storefront shopping cart subscription box inventory fulfillment", "E-Commerce / D2C Brand"),
    ("handcrafted goods fashion beauty ecommerce marketplace delivery", "E-Commerce / D2C Brand"),
    ("organic clothing brand specialty coffee home decor direct online shop", "E-Commerce / D2C Brand"),
    ("sports nutrition supplements refurbished gadgets online storefront warranty", "E-Commerce / D2C Brand"),

    ("online courses tutoring bootcamp exam prep learning curriculum students", "Education / Learning Platform"),
    ("adaptive quizzes flashcards university certification upskilling platform", "Education / Learning Platform"),
    ("school lms corporate training language learning mentor coaching", "Education / Learning Platform"),
    ("standardized test prep mock exams virtual lab vocational training", "Education / Learning Platform"),
    ("speaking practice roleplay interactive lessons kids reading platform", "Education / Learning Platform"),

    ("solar renewable waste recycling carbon tracking climate sustainability", "Climate / Impact Venture"),
    ("esg reporting scope 2 emissions green building inverter energy efficiency", "Climate / Impact Venture"),
    ("circular economy plastic diversion ev charging water conservation", "Climate / Impact Venture"),
    ("battery storage grid tariff optimization industrial net zero offsets", "Climate / Impact Venture"),
    ("composting organic waste wind turbine clean energy monitoring", "Climate / Impact Venture"),

    ("community network creators events fan memberships social forum", "Community / Creator Platform"),
    ("newsletter podcast audience monetization niche hobby groups", "Community / Creator Platform"),
    ("creator cohort platform live sessions gated membership community", "Community / Creator Platform"),
    ("alumni association networking mentorship club reunions job referrals", "Community / Creator Platform"),
    ("book club parent group fan club watch parties social community", "Community / Creator Platform"),

    ("delivery fleet routing warehouse logistics supply chain tracking", "Logistics / Mobility Network"),
    ("last mile courier freight shipping 3pl cold chain optimization", "Logistics / Mobility Network"),
    ("urban commute ride sharing proof of delivery eta monitoring", "Logistics / Mobility Network"),
    ("truckload dispatch customs clearance port documentation logistics", "Logistics / Mobility Network"),
    ("bicycle courier same day parcel delivery drone rural cargo", "Logistics / Mobility Network"),

    ("esp32 sensor gateway wearable hardware device pcb prototype manufacturing", "Hardware / IoT Product"),
    ("smart connected device firmware robotics enclosure battery telemetry node", "Hardware / IoT Product"),
    ("embedded edge box retrofittable sensor wireless iot hardware product", "Hardware / IoT Product"),
    ("consumer electronics gadget smart home hardware thermostat controller", "Hardware / IoT Product"),
    ("drone gimbal actuator sensor hardware cartridge diagnostic device", "Hardware / IoT Product"),

    ("smart factory predictive maintenance industrial operating system machine downtime", "Industrial / Manufacturing Tech"),
    ("manufacturing plant energy optimization plc scada oee production scheduling", "Industrial / Manufacturing Tech"),
    ("automotive pharma factory floor equipment failure anomaly detection", "Industrial / Manufacturing Tech"),
    ("mid sized manufacturing units unified industrial telemetry retrofit sensors", "Industrial / Manufacturing Tech"),
    ("chemical textile factory quality control maintenance throughput optimization", "Industrial / Manufacturing Tech"),

    ("neighborhood coffee shop cafe bakery restaurant walk in foot traffic rent", "Local / Physical Business"),
    ("boutique gym yoga pilates studio local clinic salon barbershop spa", "Local / Physical Business"),
    ("brick and mortar retail store high street boutique local customers", "Local / Physical Business"),
    ("laundry repair shop auto detailing garage local coworking study lounge", "Local / Physical Business"),
    ("dine in bistro street food counter local neighborhood service storefront", "Local / Physical Business"),
]


# Seed training data for scikit-learn spam / low-quality submission detector (25 valid + 22 spam)
QUALITY_TRAINING_DATA = [
    ("We are building a mobile platform that helps freelance designers track invoices, automate tax estimates, and get paid faster via instant bank transfers.", "valid"),
    ("A B2B SaaS dashboard for small clinics in India to automate patient appointment reminders via WhatsApp, manage digital prescriptions, and reduce no-shows by 35 percent.", "valid"),
    ("Hyperlocal marketplace connecting urban homeowners with background-verified electricians and plumbers featuring transparent upfront pricing and same-day scheduling.", "valid"),
    ("An AI document analyzer using NLP to extract clauses, risk flags, and renewal dates from vendor contracts for mid-market legal teams saving hours of manual review.", "valid"),
    ("Farm-to-kitchen subscription box delivering fresh organic vegetables directly from smallholder farmers to busy families while cutting food spoilage and improving farmer margins.", "valid"),
    ("Adaptive exam preparation platform for university students offering personalized quizzes, spaced repetition flashcards, and peer study groups.", "valid"),
    ("Smart waste sorting and recycling pickup platform helping residential societies track plastic diversion, earn rewards, and connect with certified recyclers.", "valid"),
    ("Online storefront for sustainable handcrafted cotton apparel targeting Gen-Z consumers with transparent supply chain stories and low-waste packaging.", "valid"),
    ("Fleet route optimization software helping regional delivery companies reduce fuel costs, monitor live driver ETAs, and automate proof of delivery.", "valid"),
    ("Mental wellness app providing guided CBT journaling, mood tracking, and affordable video sessions with licensed therapists for working professionals.", "valid"),
    ("Verified zero-brokerage rental housing platform helping students and young professionals discover safe apartments with digital lease agreements and deposit tracking.", "valid"),
    ("A creator community platform where educators host cohort courses, run live Q&A sessions, and manage paid member subscriptions without algorithm clutter.", "valid"),
    ("Cloud inventory and demand forecasting tool for neighborhood pharmacies to prevent stockouts of essential medicines and reduce expired batch losses.", "valid"),
    ("Peer-to-peer camera and film equipment rental platform with ID verification, damage protection insurance, and flexible weekend bookings for indie filmmakers.", "valid"),
    ("Renewable solar analytics platform allowing commercial buildings to monitor rooftop generation, detect inverter faults early, and export ESG reports.", "valid"),
    ("Automated expense approval and corporate card control tool enabling CFOs of growing startups to cap team software spend and close monthly books faster.", "valid"),
    ("Precision irrigation advisory using satellite soil moisture maps and SMS alerts to help small farms reduce water waste and improve seasonal crop yields.", "valid"),
    ("Cold chain telemetry sensor network tracking truck temperatures across highway routes to prevent spoilage of vaccines and dairy shipments.", "valid"),
    ("Subscription skincare box matching sensitive skin buyers with dermatologist-formulated travel cleansers and serums based on a quick diagnostic quiz.", "valid"),
    ("Remote speech coaching platform giving university graduates structured mock interview roleplays and pronunciation feedback before job placements.", "valid"),
    ("Private alumni directory and mentorship portal for business schools enabling graduates to post referrals, host city chapters, and organize annual reunions.", "valid"),
    ("Digital tenant ticketing and automated rent ledger software helping independent landlords collect monthly rent and schedule verified maintenance contractors.", "valid"),
    ("An industrial operating system for mid-sized manufacturing plants combining retrofit vibration sensors with predictive maintenance and energy cost alerts.", "valid"),
    ("A specialty coffee and workspace cafe in Bandra West targeting remote freelancers with quiet seating, reliable fiber internet, and locally roasted beans.", "valid"),
    ("Low-cost ESP32 edge gateway hardware streaming legacy machine telemetry to cloud dashboards for small textile and automotive component factories.", "valid"),

    ("test test test asdfghjkl qwerty 12345 nothing here", "spam"),
    ("asdf jkl zxcv random letters testing form submit hello world", "spam"),
    ("make money fast guaranteed 10000 dollars daily click here free crypto airdrop", "spam"),
    ("buy cheap followers likes discount casino betting free bonus now", "spam"),
    ("aaa bbb ccc ddd eee fff just testing the app", "spam"),
    ("lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor", "spam"),
    ("idk something cool app idea maybe make money later whatever", "spam"),
    ("n/a none nothing blank dummy text example test", "spam"),
    ("my idea is an app that does everything and makes a billion dollars easy", "spam"),
    ("xxxyyyzzz 111222333 test idea demo placeholder", "spam"),
    ("free iphone giveaway winner claim prize urgently limited time offer", "spam"),
    ("hi hello good morning how are you doing today", "spam"),
    ("startup idea startup idea startup idea startup", "spam"),
    ("todo fill this later sample input dummy data", "spam"),
    ("earn passive income overnight zero effort secret method", "spam"),
    ("an amazing revolutionary next gen app like uber for everything in the world", "spam"),
    ("get rich quick double your bitcoin investment risk free join telegram link", "spam"),
    ("just checking if this website works properly ignore this entry", "spam"),
    ("some business selling stuff online to everyone who wants to buy", "spam"),
    ("1234567890 abcdefghij random input form check", "spam"),
    ("double your salary working 10 minutes a day guaranteed secret trick", "spam"),
    ("no idea yet just exploring the platform maybe food or tech", "spam"),
]
