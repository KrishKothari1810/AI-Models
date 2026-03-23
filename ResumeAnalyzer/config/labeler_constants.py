"""
Constants for the Resume Auto-Labeler
======================================

All static data — dictionaries, regex patterns, keyword lists, and
message strings — used by scripts/auto_labeler.py.
"""

import re

# ============================================================================
#  LOG / UI MESSAGES
# ============================================================================
MSG_SPACY_LOADED   = "[INFO] spaCy loaded – Company detection will use NER + regex."
MSG_SPACY_UNAVAIL  = "[WARN] spaCy unavailable – Company detection will use regex only."
MSG_READING_TASKS  = "Reading tasks from: {path}"
MSG_FOUND_TASKS    = "Found {count} tasks. Processing..."
MSG_PROGRESS       = "  Processed {done}/{total} resumes..."
MSG_COMPLETE_TITLE = "  AUTO-LABELING COMPLETE"
MSG_SUMMARY_TOTAL  = "  Total resumes processed : {count}"
MSG_SUMMARY_PREDS  = "  Resumes with predictions: {count}"
MSG_SUMMARY_ANNS   = "  Total annotations       : {count}"
MSG_SUMMARY_HDR    = "\n  Annotations by label:"
MSG_SUMMARY_LABEL  = "    {label:15s}: {count:>5}"
MSG_OUTPUT_SAVED   = "\n  Output saved to: {path}"
MSG_IMPORT_HINT    = "\n  Import this file into Label Studio to review pre-annotations."

# Label Studio prediction metadata
MODEL_VERSION = "auto_labeler_v1"
LS_FROM_NAME  = "label"
LS_TO_NAME    = "text"
LS_TYPE       = "labels"

# All label names in display order
ALL_LABELS = [
    "NAME", "CONTACT", "SKILL", "ROLE", "Company",
    "EXPERIENCE", "EDUCATION", "CERTIFICATION", "LOCATION",
]


# ============================================================================
#  OVERLAP RESOLUTION — label priority (higher = wins)
# ============================================================================
LABEL_PRIORITY = {
    "EXPERIENCE":    1,
    "EDUCATION":     2,
    "LOCATION":      3,
    "SKILL":         4,
    "Company":       5,
    "CONTACT":       6,
    "CERTIFICATION": 7,
    "ROLE":          8,
    "NAME":          9,
}


# ============================================================================
#  1.  SKILL DICTIONARY
# ============================================================================
SKILLS = {
    # Programming Languages
    "python", "java", "javascript", "typescript", "c++", "c#", "go",
    "golang", "ruby", "perl", "php", "r", "scala", "kotlin", "swift",
    "objective-c", "rust", "lua", "haskell", "matlab", "dart", "groovy",
    "bash", "shell", "powershell", "vb.net", "visual basic",

    # Web / Frontend
    "html", "html5", "css", "css3", "sass", "less", "react", "reactjs",
    "react.js", "angular", "angularjs", "vue", "vue.js", "vuejs",
    "next.js", "nextjs", "nuxt.js", "svelte", "jquery", "bootstrap",
    "tailwind", "webpack", "babel",

    # Backend Frameworks
    "django", "flask", "fastapi", "spring", "spring boot", "express",
    "express.js", "node.js", "nodejs", "rails", "ruby on rails", "laravel",
    "symfony", "asp.net", "asp.net core", ".net", ".net core", "gin",
    "sinatra",

    # Data / ML / AI
    "tensorflow", "pytorch", "keras", "scikit-learn", "pandas", "numpy",
    "scipy", "matplotlib", "seaborn", "opencv", "nltk", "spacy",
    "hugging face", "transformers", "xgboost", "lightgbm", "catboost",
    "spark", "pyspark", "hadoop", "hive", "airflow", "mlflow", "kubeflow",
    "machine learning", "deep learning", "nlp",
    "natural language processing", "computer vision", "data science",
    "data analysis", "data engineering", "data mining",
    "artificial intelligence", "neural network", "neural networks",

    # Cloud Platforms
    "aws", "amazon web services", "azure", "microsoft azure",
    "gcp", "google cloud", "google cloud platform",
    "ec2", "s3", "lambda", "rds", "dynamodb", "cloudformation",
    "cloudwatch", "cloudfront", "route 53", "route53", "iam", "vpc",
    "ecs", "eks", "ecr", "fargate", "sagemaker", "sns", "sqs",
    "elastic beanstalk", "ebs", "elb", "auto scaling",
    "azure devops", "azure pipelines", "azure functions", "aks",
    "azure ad", "azure storage",

    # DevOps / CI-CD
    "docker", "kubernetes", "k8s", "jenkins", "terraform", "ansible",
    "chef", "puppet", "vagrant", "packer", "helm", "istio",
    "ci/cd", "ci cd", "continuous integration", "continuous deployment",
    "continuous delivery", "github actions", "gitlab ci", "circleci",
    "bamboo", "argo cd", "spinnaker", "openshift",

    # Databases
    "mysql", "postgresql", "postgres", "mongodb", "redis", "cassandra",
    "oracle", "sql server", "mssql", "sqlite", "mariadb", "couchdb",
    "couchbase", "neo4j", "elasticsearch", "dynamodb", "cosmos db",
    "cosmosdb", "db2", "memcached", "influxdb",

    # Tools / Platforms
    "git", "github", "gitlab", "bitbucket", "svn", "subversion",
    "jira", "confluence", "slack", "trello",
    "maven", "gradle", "ant", "npm", "yarn", "pip",
    "sonarqube", "nexus", "artifactory", "jfrog",
    "splunk", "grafana", "prometheus", "nagios", "datadog", "new relic",
    "elk", "elastic search", "logstash", "kibana",
    "nginx", "apache", "tomcat", "weblogic", "jboss", "iis",

    # Networking / Security
    "tcp/ip", "dns", "dhcp", "vpn", "ssl", "tls", "http", "https",
    "rest", "rest api", "restful", "graphql", "soap", "grpc",
    "oauth", "saml", "ldap", "active directory",
    "firewall", "load balancer", "reverse proxy",

    # Methodologies / Concepts
    "agile", "scrum", "kanban", "waterfall", "devops", "sre",
    "site reliability engineering", "microservices", "serverless",
    "infrastructure as code", "iac",
    "tdd", "bdd", "unit testing", "integration testing",

    # Misc Tools
    "linux", "unix", "windows server", "red hat", "centos", "ubuntu",
    "vmware", "virtualbox", "selenium", "postman", "swagger",
    "kafka", "rabbitmq", "celery", "gunicorn",
    "tableau", "power bi", "excel", "minitab", "spss",
    "sap", "salesforce", "servicenow",
    "six sigma",
}


# ============================================================================
#  2.  ROLE (Job Title) KEYWORDS
# ============================================================================
ROLE_KEYWORDS = [
    # Engineering & Tech
    r"(?:Senior |Sr\.? |Junior |Jr\.? |Lead |Principal |Staff |Chief )?"
    r"(?:Software |Full[- ]?Stack |Front[- ]?End |Back[- ]?End |Cloud |Platform |Site Reliability |ML |AI |Data |"
    r"DevOps |QA |Quality |Automation |Release |Build |Infrastructure |Network |Systems? |Linux |Security |"
    r"Database |Solutions? |Application |Mobile |Web |Embedded |Hardware |Firmware |Machine Learning )?"
    r"(?:Engineer(?:ing)?|Developer|Architect|Administrator|Analyst|Scientist|Consultant|Specialist|Technician"
    r"|Manager|Director|Lead|Intern|Co-?op|Associate)",

    # Management / Executive
    r"(?:Senior |Sr\.? |Junior |Jr\.? |Lead |Principal |Chief )?"
    r"(?:Project |Product |Program |Technical |Engineering )?"
    r"(?:Manager|Director|VP|Vice President|CTO|CIO|CEO)",

    r"(?:IT |Technical )?(?:Support|Help[- ]?Desk)(?: Specialist| Analyst| Technician)?",
    r"Scrum Master",
    r"(?:Certified )?(?:AWS |Azure |Cloud )?Solutions? Architect",
    r"Accountant",
    r"Correctional Officer",
    r"Sales Manager",
]


# ============================================================================
#  3.  KNOWN COMPANIES
# ============================================================================
KNOWN_COMPANIES = {
    # FAANG & Big Tech
    "google", "microsoft", "amazon", "apple", "meta", "facebook", "netflix",
    "ibm", "oracle", "salesforce", "adobe", "intel", "nvidia", "cisco",
    "vmware", "dell", "hp", "samsung", "tesla", "uber", "lyft", "airbnb",
    "twitter", "linkedin", "snap", "shopify", "stripe", "square", "paypal",
    # Consulting / Services
    "accenture", "deloitte", "cognizant", "infosys", "wipro", "tcs",
    "capgemini", "pwc", "kpmg", "mckinsey", "bain",
    # From the user's actual resume data
    "computer services, inc.", "cambridge associates",
    "shapeways", "feedonomics", "foundation capital", "saic",
    "radius ai", "jpmorgan chase", "booz allen hamilton",
    "lockheed martin", "paycom software", "paysafe group",
    "alleare consulting", "bigbear.ai", "northstar financial",
    "dish network", "a10 networks", "bechtel",
    "compulink management", "ocado group", "american express",
    "icon", "baxter", "eurofins",
    "cognizant technology solutions", "best buy", "abc corporation",
    "alvarez & marsal", "applied information sciences",
    "highpoint global", "advent software", "big nerd ranch",
    "staxa technologies", "veridic solutions",
    "empyrean benefit solutions", "kantar", "radancy",
    "criterion systems", "l3harris technologies",
    "trek bicycle corp", "cook county sheriff",
    "fidelity national information services",
    "nes associates", "addx corporation",
    "management decisions, inc.", "avantus", "tek leaders",
    "two95 international",
}


# ============================================================================
#  4.  SECTION HEADERS  (used by name detection to filter false positives)
# ============================================================================
SECTION_HEADERS = {
    "summary", "professional summary", "objective", "skills", "experience",
    "work history", "work experience", "education", "certifications",
    "projects", "contact", "contact details", "personal profile",
    "professional experience", "core competencies", "technical skills",
    "education and training", "links", "websites", "languages",
    "accomplishments", "strengths", "expertise", "additional activities",
}


# ============================================================================
#  5.  CERTIFICATION KEYWORDS
# ============================================================================
CERTIFICATION_KEYWORDS = [
    # AWS
    r"AWS Certified [A-Za-z\s-]+(?:Associate|Professional)?",
    r"AWS (?:Solutions? Architect|DevOps Engineer|Cloud Practitioner|SysOps Administrator)"
    r"(?:\s*-\s*(?:Associate|Professional))?",
    # Azure
    r"Microsoft Certified:?\s*Azure [A-Za-z\s]+",
    r"Azure Fundamentals",
    # Google Cloud
    r"Google Cloud Certified [A-Za-z\s-]+",
    r"Google (?:Professional|Associate) [A-Za-z\s]+",
    # Red Hat
    r"Red Hat Certified [A-Za-z\s]+(?:RHCSA|RHCE|RHCA)?",
    r"RHCSA|RHCE|RHCA",
    # Kubernetes
    r"Certified Kubernetes (?:Administrator|Application Developer|Security Specialist)",
    r"CKA|CKAD|CKS",
    # General
    r"Certified DevOps Engineering?",
    r"Certified (?:AWS|Azure|Cloud|ScrumMaster|Scrum Master)",
    r"CompTIA [A-Za-z+]+",
    r"PMP",
    r"CISSP",
    r"CCNA|CCNP|CCIE",
    r"Six Sigma \(?[A-Za-z\s]+\)?",
    r"ITIL [A-Za-z\s]*",
    r"First Aid/CPR Certified",
    r"Microsoft Professional Program [A-Za-z\s]+",
]


# ============================================================================
#  6.  US STATES  (used by location detection)
# ============================================================================
US_STATES = {
    "Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado",
    "Connecticut", "Delaware", "Florida", "Georgia", "Hawaii", "Idaho",
    "Illinois", "Indiana", "Iowa", "Kansas", "Kentucky", "Louisiana",
    "Maine", "Maryland", "Massachusetts", "Michigan", "Minnesota",
    "Mississippi", "Missouri", "Montana", "Nebraska", "Nevada",
    "New Hampshire", "New Jersey", "New Mexico", "New York",
    "North Carolina", "North Dakota", "Ohio", "Oklahoma", "Oregon",
    "Pennsylvania", "Rhode Island", "South Carolina", "South Dakota",
    "Tennessee", "Texas", "Utah", "Vermont", "Virginia", "Washington",
    "West Virginia", "Wisconsin", "Wyoming",
}

US_STATE_ABBREVS = {
    "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA",
    "HI", "ID", "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD",
    "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ",
    "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA", "RI", "SC",
    "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY",
}


# ============================================================================
#  COMPILED REGEX PATTERNS  (built from the data above)
# ============================================================================

# -- Skills --
_skills_sorted = sorted(SKILLS, key=len, reverse=True)
_escaped_skills = [re.escape(s) for s in _skills_sorted]
SKILL_PATTERN = re.compile(
    r"(?<![a-zA-Z])(" + "|".join(_escaped_skills) + r")(?![a-zA-Z])",
    re.IGNORECASE,
)

# -- Roles --
ROLE_PATTERN = re.compile(
    r"(?<![a-zA-Z/])(" + "|".join(ROLE_KEYWORDS) + r")(?![a-zA-Z])",
    re.IGNORECASE,
)

# -- Companies (known-name dictionary) --
_companies_sorted = sorted(KNOWN_COMPANIES, key=len, reverse=True)
_escaped_companies = [re.escape(c) for c in _companies_sorted]
COMPANY_REGEX = re.compile(
    r"(?<![a-zA-Z])(" + "|".join(_escaped_companies) + r")(?![a-zA-Z])",
    re.IGNORECASE,
)

# -- Companies (org-suffix heuristic) --
ORG_SUFFIX_PATTERN = re.compile(
    r"[A-Z][A-Za-z\s&'.,-]+"
    r"(?:Inc\.?|LLC|Ltd\.?|Corp(?:oration)?\.?|Co\.?|Group|Partners|Solutions"
    r"|Technologies|Consulting|Services|Systems|Labs|Software|Networks"
    r"|International|Enterprises|Associates|Holdings)\b",
    re.IGNORECASE,
)

# -- Companies / Locations (institution filter) --
INSTITUTION_FILTER_PATTERN = re.compile(
    r"University|College|Institute|School|Academy",
    re.IGNORECASE,
)

# -- Company / Location (org-name filter) --
ORG_LOCATION_FILTER_PATTERN = re.compile(
    r"Inc\.|LLC|Ltd\.|Corp|University|College",
    re.IGNORECASE,
)

# -- Education: degrees --
DEGREE_PATTERN = re.compile(
    r"(?:Bachelor|Master|Doctor|Ph\.?D\.?|M\.?S\.?|B\.?S\.?|B\.?A\.?|M\.?A\.?|M\.?B\.?A\.?|"
    r"Associate|Diploma|Certificate|Certification|Certified)"
    r"(?:\s+(?:of|in|'s))?"
    r"(?:\s+(?:Science|Arts|Engineering|Technology|Business|Computer|Applied|Information"
    r"|Management|Education|Mathematics|Statistics|Economics|Data|Networking|Telecommunications))*",
    re.IGNORECASE,
)

# -- Education: institutions --
INSTITUTION_PATTERN = re.compile(
    r"[A-Z][A-Za-z\s&'.,-]+"
    r"(?:University|College|Institute|School|Academy|Polytechnic)"
    r"[A-Za-z\s&'.,-]*",
    re.IGNORECASE,
)

# -- Experience: date ranges --
DATE_RANGE_PATTERN = re.compile(
    r"(?:\d{1,2}/)?(?:\d{4})"
    r"\s*(?:-|–|to)\s*"
    r"(?:(?:\d{1,2}/)?(?:\d{4})|Current|Present|Ongoing|Now)",
    re.IGNORECASE,
)

# -- Name: validation patterns --
NAME_DIGIT_PATTERN       = re.compile(r"\d")
NAME_CONTACT_PATTERN     = re.compile(r"@|http|www\.|linkedin|phone|email", re.IGNORECASE)
NAME_TITLE_CASE_PATTERN  = re.compile(r"^[A-Z][a-zA-Z.\s'-]+$")

# -- Contact: email, phone, LinkedIn --
EMAIL_PATTERN = re.compile(
    r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
)

PHONE_PATTERN = re.compile(
    r"(?:\+?\d{1,3}[-.\s]?)?"
    r"(?:\(?\d{2,4}\)?[-.\s]?)?"
    r"\d{3}[-.\s]?\d{4}",
)

LINKEDIN_PATTERN = re.compile(
    r"(?:https?://)?(?:www\.)?linkedin\.com/in/[a-zA-Z0-9_-]+/?",
    re.IGNORECASE,
)

# -- Certifications --
CERTIFICATION_PATTERN = re.compile(
    r"(?:" + "|".join(CERTIFICATION_KEYWORDS) + r")",
    re.IGNORECASE,
)

# -- Locations --
LOCATION_PATTERN = re.compile(
    r"[A-Z][a-zA-Z\s.-]+,\s*"
    r"(?:" + "|".join(re.escape(s) for s in US_STATES) + r"|" +
    "|".join(re.escape(a) for a in US_STATE_ABBREVS) + r")"
    r"(?:\s+\d{5}(?:-\d{4})?)?",
)
