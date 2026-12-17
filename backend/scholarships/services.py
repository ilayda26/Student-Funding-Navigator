from datetime import date, datetime


LANGUAGE_LEVELS = {
    "NONE": 0, "A1": 1, "A2": 2, "B1": 3,
    "B2": 4, "C1": 5, "C2": 6,
}


def parse_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value)
        except ValueError:
            pass
    return None


def subtract_years(original_date, years):
    try:
        return original_date.replace(year=original_date.year - years)
    except ValueError:
        return original_date.replace(year=original_date.year - years, day=28)


def evaluate_eligibility(student, scholarship):
    requirements = scholarship.eligibility or {}
    application = scholarship.application or {}
    checks = []
    review_reasons = []

    def value(field):
        return getattr(student, field, None)

    def add(name, result, message):
        checks.append({"name": name, "result": result, "message": message})

    def reason(message):
        if message and message not in review_reasons:
            review_reasons.append(message)

    def boolean_rule(name, field, expected, met, unmet, failure="not_met"):
        answer = value(field)
        if answer is not True and answer is not False:
            add(name, "unknown", f"{name} information has not been provided.")
        elif answer is expected:
            add(name, "met", met)
        else:
            add(name, failure, unmet)

    def minimum_rule(name, field, minimum, funding_start=False):
        answer = value(field)
        if answer is None or answer < 0:
            add(name, "unknown", f"{name} has not been provided.")
        elif answer < minimum:
            add(name, "not_met", f"At least {minimum} semesters are required.")
        elif funding_start:
            add(name, "review", f"Currently {answer} semesters remain. Confirm at least {minimum} will remain when funding begins.")
        else:
            add(name, "met", f"The indicated duration meets the {minimum}-semester requirement.")

    today = date.today()
    deadline = parse_date(application.get("deadline"))
    funding_start = parse_date(application.get("usual_funding_start"))
    degree_date = parse_date(value("first_degree_date"))
    master_started = value("master_started_in_germany")
    semester = value("current_master_semester")
    university_status = value("university_status")

    # First degree: funding start and completed degree are separate rules.
    if requirements.get("first_degree_required_by_funding_start"):
        if not funding_start or not degree_date:
            add("First degree", "unknown", "Degree completion date or funding start date is missing.")
        elif degree_date > funding_start:
            add("First degree", "not_met", "The indicated degree date is after the usual funding start.")
        elif degree_date > today:
            add("First degree", "action_required", "The expected degree date is before funding starts; confirm successful completion.")
        else:
            add("First degree", "met", "The indicated degree date is no later than the funding start.")

    if requirements.get("completed_first_degree_required"):
        if not degree_date:
            add("Completed first degree", "unknown", "Provide the first degree completion date.")
        elif degree_date > today:
            add("Completed first degree", "action_required", "The first degree must be completed before applying.")
        else:
            add("Completed first degree", "met", "A completed first degree is indicated by the profile date.")

    # DAAD: the latest degree, not necessarily the first, at the deadline.
    maximum_years = requirements.get("usual_maximum_years_since_degree")
    if maximum_years is not None:
        latest_degree = parse_date(value("latest_degree_date"))
        if not deadline:
            add("Degree age", "unknown", "The application deadline is needed to assess the usual degree-age limit.")
        elif not latest_degree:
            add("Degree age", "review", "Confirm the most recent university degree date; the profile records only the first degree.")
        elif latest_degree > deadline:
            add("Degree age", "review", "Confirm which completed degree applies at the deadline.")
        elif latest_degree < subtract_years(deadline, maximum_years):
            add("Degree age", "review", f"The latest degree exceeds the usual {maximum_years}-year limit; check exceptions.")
        else:
            add("Degree age", "met", "The most recent degree is within the usual limit at the deadline.")

    # Current residence duration is not a duration at a future deadline.
    residence_limit = requirements.get("maximum_residence_in_germany_months")
    if residence_limit is not None:
        months = value("months_in_germany")
        reference = requirements.get("residence_reference", "deadline")
        reference_labels = {"deadline": "the application deadline", "application": "the time of application", "funding_start": "the funding start"}
        label = reference_labels.get(reference, "the relevant reference date")
        if months is None:
            add("Residence in Germany", "unknown", "Residence duration has not been provided.")
        elif reference == "deadline" and not deadline:
            add("Residence in Germany", "unknown", f"Current residence: {months} months. The application deadline is needed for the {residence_limit}-month limit.")
        else:
            message = f"Current residence: {months} months. Confirm the {residence_limit}-month limit at {label}."
            if requirements.get("residence_exceptions_possible"):
                message += " Study-related or other published exceptions require manual review."
            add("Residence in Germany", "review", message)

    if requirements.get("already_started_master_in_germany_allowed") is False:
        boolean_rule("Master studies", "master_started_in_germany", False,
                     "The target Master's programme has not started in Germany.",
                     "Funding is not available for the target Master's programme already started in Germany.")

    maximum_semester = requirements.get("maximum_current_master_semester")
    if maximum_semester is not None:
        if master_started is False:
            add("Master application timing", "met", "The Master's programme has not yet started; confirm the application window.")
        elif master_started is not True or semester is None or semester < 1:
            add("Master application timing", "unknown", "Provide the current Master's semester and study status.")
        elif semester > maximum_semester:
            add("Master application timing", "not_met", f"Semester {semester} is later than the allowed application stage (semester {maximum_semester}).")
        else:
            add("Master application timing", "review", "The semester may be suitable; confirm the first-semester application deadline.")

    if requirements.get("recognised_university_required"):
        boolean_rule("University recognition", "university_recognized", True,
                     "The university is marked as recognised in the profile.",
                     "A state or state-recognised university is required.")

    if requirements.get("language_proof_required"):
        boolean_rule("Language certificate", "has_language_certificate", True,
                     "A certificate is indicated; confirm the required language, level and validity.",
                     "The required language proof is not indicated.", "action_required")
        reason("Confirm language of instruction, accepted certificate type, level and validity with the provider.")

    minimum_german = requirements.get("minimum_german_level")
    if minimum_german:
        required_level = LANGUAGE_LEVELS.get(str(minimum_german).strip().upper())
        student_level = LANGUAGE_LEVELS.get(str(value("german_language_level") or "").strip().upper())
        if required_level is None:
            add("German language level", "review", "The required language level needs verification.")
        elif student_level is None:
            add("German language level", "unknown", "German language level has not been provided.")
        elif student_level < required_level:
            add("German language level", "action_required", f"At least {minimum_german} German is required.")
        else:
            add("German language level", "met", "The self-reported German level meets the stated minimum.")

    if requirements.get("german_language_proof_required"):
        boolean_rule("German language proof", "has_german_language_proof", True,
                     "German language proof is indicated; confirm the accepted document.",
                     "Proof of German language proficiency is required.", "action_required")

    if requirements.get("non_eu_citizenship_required"):
        boolean_rule("Non-EU citizenship", "has_eu_citizenship", False,
                     "The profile indicates no EU citizenship.",
                     "This funding route requires non-EU citizenship.")

    if requirements.get("first_degree_completed_abroad_required"):
        boolean_rule("First degree location", "first_degree_completed_abroad", True,
                     "The first degree is reported as completed outside Germany.",
                     "The first degree must be completed outside Germany.")

    if requirements.get("university_enrollment_required"):
        if university_status == "enrolled":
            add("University enrolment", "met", "Enrolment at a German university is indicated.")
        elif university_status in ("admitted", "not_admitted"):
            add("University enrolment", "action_required", "Actual enrolment is required; admission alone is insufficient.")
        else:
            add("University enrolment", "unknown", "Provide your enrolment status.")
    elif requirements.get("university_admission_or_enrollment_required"):
        if university_status in ("admitted", "enrolled"):
            add("University admission", "met", "Admission or enrolment at a German university is indicated.")
        elif university_status == "not_admitted":
            add("University admission", "action_required", "Admission to a German university is still required.")
        else:
            add("University admission", "unknown", "Admission or enrolment status has not been provided.")

    if requirements.get("full_time_study_required"):
        boolean_rule("Full-time studies", "full_time_study", True,
                     "Full-time study is indicated.", "Full-time study is required.")

    if requirements.get("minimum_remaining_semesters") is not None:
        minimum_rule("Remaining Master semesters", "remaining_semesters",
                     requirements["minimum_remaining_semesters"],
                     funding_start=requirements.get("remaining_semesters_at_funding_start", False))

    if requirements.get("minimum_master_duration_semesters") is not None:
        minimum_rule("Master programme duration", "master_duration_semesters",
                     requirements["minimum_master_duration_semesters"])

    if requirements.get("social_engagement_important"):
        boolean_rule("Social engagement", "social_engagement", True,
                     "Social or voluntary engagement is indicated.",
                     "Social engagement is a selection criterion requiring manual assessment.", "review")

    if requirements.get("academic_performance_review_required"):
        add("Academic performance", "review", "Academic records require manual assessment.")

    if requirements.get("additional_selection_review_required"):
        add("Additional selection criteria", "review", "Other published selection criteria require manual assessment.")

    if scholarship.verification_status != "verified":
        reason("Scholarship information is not fully verified; this is a preliminary assessment.")

    notes = scholarship.notes or []
    if isinstance(notes, str):
        notes = [notes]
    for note in notes:
        reason(note)

    if not deadline and not any("deadline" in str(note).lower() for note in review_reasons):
        reason("The exact application deadline has not been verified.")
    elif deadline and deadline < today:
        reason("The recorded application deadline has passed; confirm the relevant funding cycle.")

    if not checks:
        reason("No supported eligibility rules have been evaluated.")

    failed_checks = [c["name"] for c in checks if c["result"] == "not_met"]
    unknown_checks = [c["name"] for c in checks if c["result"] == "unknown"]
    action_required_checks = [c["name"] for c in checks if c["result"] == "action_required"]
    review_checks = [c["name"] for c in checks if c["result"] == "review"]

    if failed_checks:
        status = "not_eligible"
    elif unknown_checks or action_required_checks or review_checks or review_reasons:
        status = "needs_review"
    else:
        status = "potentially_eligible"

    return {
        "status": status,
        "checks": checks,
        "failed_checks": failed_checks,
        "unknown_checks": unknown_checks,
        "action_required_checks": action_required_checks,
        "review_checks": review_checks,
        "review_reasons": review_reasons,
    }
