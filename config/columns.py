# -----------------------------
# Employee Master columns
# -----------------------------

EMP_ID = [
    "Emp ID",
    "Employee ID",
    "Employee Code",
    "Resource ID",
    "Person Number"
]

EMP_NAME = [
    "Emp Name",
    "Employee Name",
    "Resource Name",
    "Name"
]

EMP_LEVEL = [
    "Level",
    "Grade",
    "Band"
]

EMP_DEPARTMENT = [
    "Department",
    "Dept Name",
    "Department Name",
    "Business Unit"
]

EMP_PRIMARY_SKILL = [
    "Primary Skill",
    "Primary Skills"
]

EMP_SECONDARY_SKILL = [
    "Secondary Skill",
    "Secondary Skills"
]

EMP_SKILL_CATEGORY = [
    "Skill Category",
    "Skill Family",
    "Skill Group"
]

EMP_EXPERIENCE = [
    "Experience",
    "Experience (Yrs)",
    "Experience Years",
    "Total Experience",
    "Total Experience (Years)"
]


# -----------------------------
# Open Position Tracker columns
# -----------------------------

OPEN_POSITION_ID = [
    "Position ID",
    "Position Id",
    "PositionID"
]

OPEN_REQUISITION_ID = [
    "Job Requisition ID",
    "Requisition ID",
    "Req ID"
]

OPEN_CONTRACT_TYPE = [
    "Contract Type"
]

OPEN_POSITION_CREATION_DATE = [
    "Position Creation Date",
    "Creation Date",
    "Created Date"
]

OPEN_CLOSED_DATE = [
    "Closed Date",
    "Close Date"
]

OPEN_JOB_TITLE = [
    "Job Title",
    "Title"
]

OPEN_LEVEL = [
    "Level",
    "Required Level",
    "Grade",
    "Band"
]

OPEN_LOCATION = [
    "Location"
]

OPEN_COST_CENTRE = [
    "Cost Centre",
    "Cost Center"
]

OPEN_BUSINESS_FUNCTION = [
    "Business Function Name",
    "Business Function"
]

OPEN_DEPARTMENT_NAME = [
    "Department Name",
    "Dept Name",
    "Department"
]

OPEN_HIRING_MANAGER = [
    "Hiring Manager",
    "Hiring manager",
    "Hiring Manager Name"
]

OPEN_HIRING_MANAGER_EMAIL = [
    "Hiring manger mail id",
    "Hiring Manager Mail ID",
    "Hiring Manager Email",
    "Hiring Manager Email ID"
]

OPEN_TA_LEAD = [
    "TA Lead"
]

OPEN_RECRUITER = [
    "Recruiter"
]

OPEN_CEM_COORDINATOR = [
    "CEM Coordinator"
]

OPEN_RECRUITMENT_JUSTIFICATION = [
    "Recruitment Justification"
]

OPEN_PROJECT_TEAM = [
    "Project/Team",
    "Project",
    "Team"
]

OPEN_REPLACEMENT_NAME = [
    "Replacement Name"
]

OPEN_PROCESS_SUMMARY = [
    "Process Summary"
]

OPEN_SKILL_CATEGORY = [
    "Skill Category",
    "Skill Family",
    "Skill Group"
]

OPEN_PRIMARY_SKILL = [
    "Primary Skill",
    "Primary Skills"
]

OPEN_SECONDARY_SKILL = [
    "Secondary Skill",
    "Secondary Skills"
]

OPEN_REQUIRED_EXPERIENCE = [
    "Required Experience",
    "Required Exp",
    "Experience Required"
]

OPEN_AGE = [
    "Age"
]

OPEN_AGEING_BUCKET = [
    "Ageing Bucket",
    "Aging Bucket"
]

OPEN_REQUISITION_STATUS = [
    "Requisition Status",
    "Recruitment Status",
    "Status"
]

OPEN_JD = [
    "JD",
    "Job Description",
    "Description"
]


# -----------------------------
# Utilization columns
# -----------------------------

UTIL_EMP_ID = EMP_ID

UTIL_RESOURCE_TYPE = [
    "Resource Type",
    "ResourceType"
]


# -----------------------------
# Feedback columns
# -----------------------------

FEEDBACK_EMP_ID = EMP_ID

FEEDBACK_TEXT = [
    "Feedback",
    "Manager Feedback",
    "Comments"
]

FEEDBACK_PROFICIENCY = [
    "Proficiency",
    "Skill Proficiency",
    "Rating"
]


# -----------------------------
# Validation column groups
# -----------------------------

REQUIRED_EMPLOYEE_COLUMNS = {
    "Employee ID": EMP_ID,
    "Employee Level": EMP_LEVEL,
    "Employee Experience": EMP_EXPERIENCE,
}

REQUIRED_OPENING_COLUMNS = {
    "Position ID": OPEN_POSITION_ID,
    "Opening Level": OPEN_LEVEL,
}

REQUIRED_UTILIZATION_COLUMNS = {
    "Employee ID": UTIL_EMP_ID,
    "Resource Type": UTIL_RESOURCE_TYPE,
}