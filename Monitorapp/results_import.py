import re
import pandas as pd
from .models import Result

HEADER_ALIASES = {
    "student_name": [
        "name",
        "student",
        "studentname",
    ],

    "index_number": [
        "index",
        "indexnumber",
        "indexno",
        "indexnum",
        "studentindex",
    ],

    "assignment": [
        "assign",
        "assignment",
        "assignments",
        "assignmentscore",
    ],

    "attendance": [
        "attend",
        "attendance",
        "att",
        "attendancescore",
    ],

     "quiz": [
        "quiz",
        "quizscore",
    ],

    "quiz_1": [
        "quiz1",
        "quiz01",
        "quizone",
    ],

    "quiz_2": [
        "quiz2",
        "quiz02",
        "quiztwo",
    ],

    "group_work": [
        "group",
        "groupwork",
        "groupassignment",
        "groupworkscore",
    ],
}

COLUMN_DISPLAY_NAMES = {
    "student_name": "Student Name",
    "index_number": "Index Number",
    "assignment": "Assignment",
    "attendance": "Attendance",
    'quiz':'Quiz',
    "quiz_1": "Quiz 1",
    "quiz_2": "Quiz 2",
    "group_work": "Group Work",
}

REQUIRED_COLUMNS = [
    "student_name",
    "assignment",
    "attendance",
]

def normalize_header(header):
    return re.sub(r"[^a-z0-9]", "", str(header).lower())


def identify_columns(headers):
    columns = {}

    for header in headers:
        normalized_header = normalize_header(header)

        for field, aliases in HEADER_ALIASES.items():
            normalized_aliases = [
                normalize_header(alias)
                for alias in aliases
            ]

            if normalized_header in normalized_aliases:
                columns[field] = header
                break

    return columns

def read_result_file(uploaded_file):
    filename = uploaded_file.name.lower()

    if filename.endswith(".csv"):
        dataframe = pd.read_csv(uploaded_file)

    elif filename.endswith(".xlsx"):
        dataframe = pd.read_excel(uploaded_file)

    else:
        raise ValueError(
            "Invalid file type. Please upload a CSV or Excel (.xlsx) file."
        )

    return dataframe





def format_missing_columns(missing_columns):
    return [
        COLUMN_DISPLAY_NAMES[column]
        for column in missing_columns
    ]

def validate_result_columns(columns):
    missing_columns = []

    for required_column in REQUIRED_COLUMNS:
        if required_column not in columns:
            missing_columns.append(required_column)

    return missing_columns

def get_result_columns(uploaded_file):
    dataframe = read_result_file(uploaded_file)

    columns = identify_columns(dataframe.columns)

    missing_columns = validate_result_columns(columns)

    quiz_error = validate_quiz_columns(columns)

    return dataframe, columns, missing_columns, quiz_error


def normalize_student_name(name):
    return " ".join(str(name).strip().lower().split())

def normalize_index_number(index_number):
    return str(index_number).strip().upper()

def find_student_by_index(students, index_number):
    normalized_index = normalize_index_number(index_number)

    for student in students:
        if normalize_index_number(student.index_num) == normalized_index:
            return student

    return None

def find_students_by_name(students, name):
    normalized_name = normalize_student_name(name)

    matches = []

    for student in students:
        if normalize_student_name(student.name) == normalized_name:
            matches.append(student)

    return matches

def identify_student(students, name=None, index_number=None):
    if index_number:
        student = find_student_by_index(
            students,
            index_number
        )

        if student is None:
            return None, "Index number not found."

        return student, None

    if not name:
        return None, "Student name is missing."

    matches = find_students_by_name(
        students,
        name
    )

    if len(matches) == 0:
        return None, "Student name not found."

    if len(matches) > 1:
        return None, (
            f"Multiple students found with the name "
            f"'{name}'. Please provide the index number."
        )

    return matches[0], None

def get_score(row, column):
    value = row.get(column)

    if pd.isna(value):
        return None

    try:
        return float(value)
    except (ValueError, TypeError):
        return None

def validate_score(value, maximum, field_name):
    if value is None:
        return f"{field_name} is missing."

    if value < 0:
        return f"{field_name} cannot be negative."

    if value > maximum:
        return f"{field_name} cannot be greater than {maximum}."

    return None

def validate_quiz_columns(columns):
    has_quiz = "quiz" in columns
    has_quiz_1 = "quiz_1" in columns
    has_quiz_2 = "quiz_2" in columns

    if has_quiz:
        return None

    if has_quiz_1 and has_quiz_2:
        return None

    return (
        "Please provide either a Quiz column "
        "or both Quiz 1 and Quiz 2 columns."
    )

def calculate_quiz(quiz_1, quiz_2, has_group_work):
    if has_group_work:
        quiz = (quiz_1 + quiz_2) / 2
        quiz_max = 10
    else:
        quiz = quiz_1 + quiz_2
        quiz_max = 20

    return quiz, quiz_max

def process_result_row(
    row,
    columns,
    students
):
    errors = []

    # -------------------------
    # Student information
    # -------------------------

    name = None
    index_number = None

    if "student_name" in columns:
        name = row.get(columns["student_name"])

        if pd.isna(name):
            name = None

    if "index_number" in columns:
        index_number = row.get(columns["index_number"])

        if pd.isna(index_number):
            index_number = None

    student, student_error = identify_student(
        students,
        name=name,
        index_number=index_number
    )

    if student_error:
        errors.append(student_error)

    # -------------------------
    # Scores
    # -------------------------

    assignment = get_score(
        row,
        columns["assignment"]
    )

    attendance = get_score(
        row,
        columns["attendance"]
    )

    quiz = None
    quiz_1 = None
    quiz_2 = None

    if "quiz" in columns:
        quiz = get_score(
            row,
            columns["quiz"]
        )

    else:
        quiz_1 = get_score(row,columns["quiz_1"])

        quiz_2 = get_score(row,columns["quiz_2"])

    # -------------------------
    # Validate scores
    # -------------------------

    score_checks = [
    (assignment, 10, "Assignment"),
    (attendance, 10, "Attendance"),
]

    if "quiz" in columns:
        score_checks.append(
            (quiz, 20, "Quiz")
        )

    else:
        score_checks.extend([
            (quiz_1, 10, "Quiz 1"),
            (quiz_2, 10, "Quiz 2"),
        ])

        for value, maximum, field_name in score_checks:
            error = validate_score(
                value,
                maximum,
                field_name
            )

            if error:
                errors.append(error)

    # -------------------------
    # Group Work
    # -------------------------

    has_group_work = "group_work" in columns
    group_work = None

    if has_group_work:
        group_work = get_score(
            row,
            columns["group_work"]
        )

        error = validate_score(
            group_work,
            10,
            "Group Work"
        )

        if error:
            errors.append(error)

    # -------------------------
    # Stop if errors exist
    # -------------------------

    if errors:
        return None, errors

    # -------------------------
    # Calculate Quiz
    # -------------------------

   
    if "quiz" in columns:
        quiz_max = 10 if has_group_work else 20

    else:
        quiz, quiz_max = calculate_quiz(
            quiz_1,
            quiz_2,
            has_group_work
        )

    return {
        "student": student,
        "assignment": assignment,
        "attendance": attendance,
        "group_work": group_work,
        "quiz": quiz,
        "quiz_max": quiz_max,
        "quiz_1": quiz_1,
        "quiz_2": quiz_2,
    }, []

def import_results(dataframe, columns, students):
    successful_results = []
    failed_rows = []

    for row_number, (_, row) in enumerate(dataframe.iterrows(), start=2):

        result_data, errors = process_result_row(
            row,
            columns,
            students
        )

        if errors:
            failed_rows.append({
                "row": row_number,
                "errors": errors,
            })
            continue

        successful_results.append(result_data)

    return successful_results, failed_rows

def save_imported_results(successful_results, course):
    saved_results = []

    for result_data in successful_results:
        result, created = Result.objects.update_or_create(
            student=result_data["student"],
            course=course,
            defaults={
                "quiz": result_data["quiz"],
                "quiz_max": result_data["quiz_max"],
                "attendance": result_data["attendance"],
                "group_work": result_data["group_work"],
                "assignment": result_data["assignment"],
            }
        )

        saved_results.append({
            "result": result,
            "created": created,
        })

    return saved_results