from django.shortcuts import render,redirect,get_object_or_404
from .models import *
from .import forms
from django.contrib.auth.models import User,Group
from django.contrib.auth import authenticate,login,logout
from django.contrib import messages
from django.db.models import Prefetch,Q
from .decorators import admin_required,lecturer_required,student_required
from django.contrib.auth.decorators import login_required
from .utils import get_role
import csv
from io import TextIOWrapper
from django.db import transaction, IntegrityError
from .forms import CustomPasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from .results_import import *
from django.template.loader import render_to_string
from django.http import JsonResponse
import logging
import time
from django.db import connection
from django.test.utils import CaptureQueriesContext







def signin(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(username=username, password=password)
       

        

        if user is not None:
           
            login(request, user)
            role = get_role(user)

            if role == 'Admin':
                return redirect('index')
            elif role == 'Student':
                return redirect('student_dashboard')
            elif role == 'Lecturer':
                return redirect('lecturer_dashboard')
            else:
                messages.info(request,'Your account has not been assigned a role')
                return redirect('signin')

        
        messages.info(request, 'Invalid Username or Password')
        return redirect('signin')

    return render(request, 'login.html')


def logout_user(request):
    logout(request)
    return redirect('signin')

@login_required
def profile(request):
    role = get_role(request.user)

    if role == 'Student':
        student = get_object_or_404(Student,user=request.user)

        return render(request,'profile/student_profile.html',{'student': student})

    elif role == 'Lecturer':
        lecturer = get_object_or_404(Lecturer,user=request.user)
        return render(request,'profile/lecturer_profile.html',{'lecturer': lecturer})

    return redirect('signin')


@login_required
def password_change(request):

    if request.method == 'POST':
        form = CustomPasswordChangeForm(
            request.user,
            request.POST
        )

        if form.is_valid():
            user = form.save()

            update_session_auth_hash(
                request,
                user
            )

            messages.success(
                request,
                'Your password has been changed successfully.'
            )

            return redirect('profile')

    else:
        form = CustomPasswordChangeForm(request.user)

    return render(
        request,
        'profile/password_change.html',
        {'form': form}
    )

@admin_required
def advance_semester(request):
    period = get_object_or_404(AcademicPeriod,is_current=True)

    if request.method == 'POST':
        next_period = period.advance()
        messages.success(request,f"Advanced to {next_period.academic_year}, "f"Semester {next_period.semester} successfully.")
        return redirect('academic_period')

    return render(request,'academic_period/advance_semester.html',{'period': period})


@admin_required
def academic_period(request):
    current_period = get_object_or_404(AcademicPeriod,is_current=True)

    periods = AcademicPeriod.objects.all().order_by('-id')

    return render(request,'academic_period/academic_period.html',{'current_period': current_period,'periods': periods,})


@admin_required
def index(request):
    student_count = Student.objects.count()
    Lecturer_count = Lecturer.objects.count()
    course_count = Course.objects.count()
    period = AcademicPeriod.objects.get(is_current=True) 
    return render(request,'index.html',{'student_count':student_count,
                                        'lecturer_count':Lecturer_count,
                                        'course_count':course_count,'period':period})


#Courses
@admin_required
def course_list(request):
    courses  = Course.objects.all()
    return render(request,'courses/courseslist.html',{'courses':courses})

@admin_required
def course_detail(request,id):
    detail = get_object_or_404(Course,id=id)
    return render(request, 'courses/course_detail.html',{'details':detail})

@admin_required
def course_create(request):
    form = forms.Courseform()
    if request.method == 'POST':
        form = forms.Courseform(request.POST)
        if form.is_valid():
            course=form.save()
            messages.success(request,f"Course '{course.name}' created successfully.")
            return redirect('courses')
        else:
            messages.error(request,"Please correct the errors below.")
    return render(request,'courses/course_create.html',{'form':form})

@admin_required
def course_update(request,id):
    course_id = get_object_or_404(Course,id=id)
    form = forms.Courseform(instance=course)
    if request.method == 'POST':
        form = forms.Courseform(request.POST, instance=course_id)
        if form.is_valid():
            course = form.save()
            messages.success(request,f"Course '{course.name}' updated successfully.")
            return redirect('courses')

        else:
             messages.error(request,"Please correct the errors below.")


    else:
         form = forms.Courseform(instance=course_id)
        
    return render(request,'courses/course_update.html',{'form':form , 'course':course_id})

@admin_required
def course_delete(request,id):
    course = get_object_or_404(Course,id=id)
    if request.method == 'POST':
        course_name = course.name
        course.delete()
        messages.success(request,f"Course '{course_name}' deleted successfully.")
        return redirect('courses')
    return render(request,'courses/course_confirm_delete.html',{'course':course}) 


#Students
@student_required
def student_dashboard(request):
    student = get_object_or_404(Student, user=request.user)
    period = AcademicPeriod.objects.get(is_current = True)
    courses = student.courses.filter(semester=period.semester).prefetch_related(Prefetch('results',queryset=Result.objects.filter(student=student),to_attr='student_results'))

    results = Result.objects.filter(student=student,course__semester=period.semester)

    scores = []
    underperforming_courses = []

    for result in results:
      total = result.total
      scores.append(total)

    results_available = len(scores)

    if scores:
        average_score = sum(scores) / len(scores)
        highest_score = max(scores)
        lowest_score = min(scores)
    else:
        average_score = None
        highest_score = None
        lowest_score = None

        

    for result in results:
        total = result.total

        if total < 20:
                underperforming_courses.append({
                    'course': result.course,
                    'score': total,
                })

    return render(
        request,
        'students/student_dashboard.html',
        {
            'student': student,
            'courses': courses,
            'registered_courses': courses.count(),
            'results_available': results_available,
            'average_score': average_score,
            'highest_score': highest_score,
            'lowest_score': lowest_score,
            'underperforming_courses': underperforming_courses,
        }
    )

@admin_required
def student_list(request):
    students = Student.objects.all() 
    return render(request,'students/student_list.html',{'students':students})

@admin_required
def admin_student_search(request):
    query = request.GET.get('q', '').strip()

    students = Student.objects.select_related(
        'programme',
        'user'
    ).order_by('name')

    if query:
        students = students.filter(
            Q(name__icontains=query) |
            Q(index_num__icontains=query)
        )

    html = render_to_string(
        'students/partials/student_table.html',
        {
            'students': students,
            'query': query,
        },
        request=request
    )

    return JsonResponse({'html': html})

@admin_required
def student_import(request):
    errors = []
    imported_count = 0
    if request.method == 'POST':
        form = forms.StudentImportForm(request.POST,request.FILES)

        if form.is_valid():

            csv_file = form.cleaned_data['file']

            reader = csv.DictReader(TextIOWrapper(csv_file.file,encoding='utf-8'))

            reader.fieldnames = [
            field.strip().lstrip('\ufeff')
            for field in reader.fieldnames
        ] if reader.fieldnames else []
            
            valid_rows = []

            for row_number, row in enumerate(reader, start=2):

                index_num = row.get('index_num', '').strip()
                name = row.get('name', '').strip()
                programme_code = row.get('programme', '').strip().upper()
                department = row.get('department', '').strip()
                level = row.get('level', '').strip()
               

                # Required fields
                required_fields = {
                    'index_num': index_num,
                    'name': name,
                    'programme': programme_code,
                    'department': department,
                    'level': level,
                }

                missing_fields = [
                    field
                    for field, value in required_fields.items()
                    if not value
                ]

                if missing_fields:
                    errors.append(
                        f"Row {row_number}: Missing "
                        f"{', '.join(missing_fields)}"
                    )
                    continue

                # Validate level
                if level not in ['100', '200', '300', '400']:
                    errors.append(
                        f"Row {row_number}: Invalid level '{level}'"
                    )
                    continue

                # Validate programme
                programme = Programme.objects.filter(code_prefix=programme_code).first()

                if not programme:
                    errors.append(
                        f"Row {row_number}: "
                        f"Programme '{programme_code}' does not exist"
                    )
                    continue

                # Check duplicate username
                if User.objects.filter(username=index_num).exists():
                    errors.append(
                        f"Row {row_number}: "
                        f"Student with index number '{index_num}' already exists"
                    )
                    continue

                # Check duplicate index number
                if Student.objects.filter(
                    index_num=index_num
                ).exists():
                    errors.append(
                        f"Row {row_number}: "
                        f"Index number '{index_num}' already exists"
                    )
                    continue

                valid_rows.append({
                    'row_number':row_number,
                    'index_num': index_num,
                    'name': name,
                    'programme': programme,
                    'department': department,
                    'level': int(level),
                })

            print("VALID ROWS:", len(valid_rows))
            print("ERRORS:", errors)

            

            period = AcademicPeriod.objects.get(is_current=True)

            
            import_errors = []

            for row in valid_rows:
                    try:

                        
                        with transaction.atomic():

                            user = User.objects.create_user(username=row['index_num'],password=row['index_num'])
                            student_group = Group.objects.get(name='Student')
                            user.groups.add(student_group)

                        # Create student
                            student = Student.objects.create(
                                user=user,
                                index_num=row['index_num'],
                                name=row['name'],
                                programme=row['programme'],
                                department=row['department'],
                                level=row['level'],
                            )

                            # Assign current semester courses
                            courses = Course.objects.filter(
                                programme=student.programme,
                                level=student.level,
                                semester=period.semester
                            )

                            student.courses.set(courses)

                        imported_count += 1

                    except Exception:
                        import_errors.append(
                            f"Row {row['row_number']}: "
                            f"Could not create student."
                        )

            errors.extend(import_errors)


            if not errors:
                if imported_count > 0:
                    messages.success(request,f"Successfully imported {imported_count} student(s).")
                else:
                    messages.warning(request,"No students were imported.")

                return redirect('student_list')

            if imported_count > 0:
                messages.warning(request,
        f"Imported {imported_count} student(s), "
        f"but some rows could not be imported. "
        f"Review the errors below."
    )

    else:
        form = forms.StudentImportForm()

    return render(request,'students/student_import.html',{'form': form,'errors': errors,'imported_count':imported_count})

@admin_required
def student_detail(request,id):
    detail = get_object_or_404(Student,id=id)
    period = AcademicPeriod.objects.get(is_current = True)
    courses = detail.courses.filter(semester = period.semester)
    return render(request,'students/student_detail.html',{'detail':detail,'courses':courses})

@admin_required
def student_create(request):
    form = forms.Studentform()
    if request.method == 'POST':
        form = forms.Studentform(request.POST)
        if form.is_valid():
            index_num = form.cleaned_data['index_num']
            user = User.objects.create_user(username = index_num,password = index_num)
            student_group = Group.objects.get(name='Student')
            user.groups.add(student_group)

            student = form.save(commit=False)
            student.user = user            
            student.save()

            period = AcademicPeriod.objects.get(is_current = True)
            courses = Course.objects.filter( programme=student.programme,level = student.level, semester = period.semester)
            student.courses.set(courses)
           
            messages.success(request,f"Student '{student.name}' created successfully.")
            return redirect('student_list')
    return render(request,'students/student_create.html',{'form':form})

@admin_required
def student_update(request,id):
    student = get_object_or_404(Student,id=id)
    form = forms.StudentUpdate(instance=student)
    if request.method == 'POST':
        form = forms.StudentUpdate(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request,f"Student '{student.name}' updated successfully.")
            return redirect('student_list')
        

        else:
            messages.error(request,'Please correct the errors below')

    else:
        form = forms.StudentUpdate(instance=student)
       
    return render(request,'students/student_update.html',{'student':student, 'form':form})

@admin_required
def student_delete(request,id):
    student = get_object_or_404(Student, id=id)
    if request.method == 'POST':
        student_name = student.name
        user = student.user
        student.delete()
        user.delete()
        messages.success(request,f"Student '{student_name}' deleted successfully.")
        return redirect('student_list')
    return render(request,'students/student_confirm_delete.html',{'student':student})

def student_courses(request):
    student = get_object_or_404(Student,user=request.user)
    courses = student.courses.all()
    return render(request,'students/student_courses.html',{'student':student,'courses':courses})

@student_required
def student_results(request,course_id):
    student = get_object_or_404(Student,user=request.user)
    period = AcademicPeriod.objects.get(is_current = True)
    course = get_object_or_404(Course,id=course_id,students=student,semester=period.semester) 
    result = Result.objects.filter(student=student,course=course).first()
    return render(request,'students/student_result.html',{'course':course,'result':result,'period':period})

#Lecturer
@admin_required
def lecturer_create(request):
    form = forms.LecturerForm()

    if request.method == 'POST':
        form = forms.LecturerForm(request.POST)

        if form.is_valid():
            user = User.objects.create_user(username=form.cleaned_data['username'],password=form.cleaned_data['password']
            )

            lecturer = form.save(commit=False)
            lecturer.user = user
            lecturer.save()

            lecturer_group = Group.objects.get(name='Lecturer')
            user.groups.add(lecturer_group)

            messages.success(request, "Lecturer created successfully.")

            return redirect('lecturer_list')

    return render(request,'lecturers/lecturer_create.html',{'form': form})

@admin_required
def lecturer_update(request, id):
    lecturer = get_object_or_404(Lecturer, id=id)
    form = forms.LecturerUpdateForm(instance=lecturer)
    if request.method == 'POST':
        form = forms.LecturerUpdateForm(request.POST,instance=lecturer)

        if form.is_valid():
            form.save()
            messages.success(request, "Lecturer updated successfully.")
            return redirect('lecturer_list')

        else:
             messages.error(request,'Please corrcct the errors below')

    else:
        form = forms.LecturerUpdateForm(instance=lecturer)

    return render(request,'lecturers/lecturer_update.html',{'form': form,'lecturer': lecturer,})


@admin_required
def lecturer_detail(request, id):
    lecturer = get_object_or_404(Lecturer, id=id)
    courses = lecturer.courses.all()

    return render(
        request,'lecturers/lecturer_detail.html',{'lecturer': lecturer,'courses': courses,})

@admin_required
def lecturer_delete(request, id):
    lecturer = get_object_or_404(Lecturer, id=id)

    if request.method == 'POST':
        user = lecturer.user

        lecturer.delete()
        user.delete()
        messages.success(request, "Lecturer deleted successfully.")
        return redirect('lecturer_list')

    return render( request,'lecturers/lecturer_delete.html',{'lecturer': lecturer})


@admin_required
def lecturer_list(request):
    lecturers = Lecturer.objects.select_related('user').order_by('name')
    return render(request, 'lecturers/lecturer_list.html', {'lecturers': lecturers})


@admin_required
def admin_lecturer_search(request):
    query = request.GET.get('q', '').strip()
    lecturers = Lecturer.objects.select_related('user').order_by('name')

    if query:
        lecturers = lecturers.filter(
            Q(name__icontains=query) |
            Q(staff_id__icontains=query) |
            Q(department__icontains=query) |
            Q(user__username__icontains=query)
        ).distinct()

    html = render_to_string(
        'lecturers/partials/lecturer_table.html',
        {'lecturers': lecturers},
        request=request
    )
    return JsonResponse({'html': html})


@admin_required
def lecturer_import(request):
    errors = []
    imported_count = 0

    if request.method == 'POST':
        form = forms.LecturerImportForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_file = form.cleaned_data['file']

            try:
                reader = csv.DictReader(TextIOWrapper(uploaded_file.file, encoding='utf-8-sig'))
                if not reader.fieldnames:
                    errors.append('The CSV file is empty or has no header row.')
                else:
                    # Accept headers such as "Staff ID" as well as "staff_id".
                    reader.fieldnames = [
                        (header or '').strip().lower().replace(' ', '_')
                        for header in reader.fieldnames
                    ]
                    required = {'staff_id', 'name', 'department', 'username', 'password'}
                    missing_headers = sorted(required - set(reader.fieldnames))

                    if missing_headers:
                        errors.append(
                            'Missing required CSV columns: ' + ', '.join(missing_headers)
                        )
                    else:
                        lecturer_group, _ = Group.objects.get_or_create(name='Lecturer')

                        for row_number, row in enumerate(reader, start=2):
                            values = {
                                key: (row.get(key) or '').strip()
                                for key in required
                            }
                            missing_values = [key for key, value in values.items() if not value]
                            if missing_values:
                                errors.append(
                                    f"Row {row_number}: Missing " + ', '.join(sorted(missing_values))
                                )
                                continue

                            if Lecturer.objects.filter(staff_id=values['staff_id']).exists():
                                errors.append(
                                    f"Row {row_number}: Staff ID '{values['staff_id']}' already exists."
                                )
                                continue

                            if User.objects.filter(username=values['username']).exists():
                                errors.append(
                                    f"Row {row_number}: Username '{values['username']}' already exists."
                                )
                                continue

                            try:
                                with transaction.atomic():
                                    user = User.objects.create_user(
                                        username=values['username'],
                                        password=values['password']
                                    )
                                    user.groups.add(lecturer_group)
                                    Lecturer.objects.create(
                                        user=user,
                                        staff_id=values['staff_id'],
                                        name=values['name'],
                                        department=values['department']
                                    )
                                imported_count += 1
                            except IntegrityError:
                                errors.append(
                                    f"Row {row_number}: Could not create lecturer because a staff ID or username already exists."
                                )
            except (UnicodeDecodeError, csv.Error) as error:
                errors.append(f'Could not read the CSV file: {error}')
    else:
        form = forms.LecturerImportForm()

    if imported_count:
        messages.success(request, f'{imported_count} lecturer(s) imported successfully.')
        return redirect('lecturer_list')
    if errors:
        messages.warning(request, f'{len(errors)} row/file issue(s) found during lecturer import.')

    return render(
        request,
        'lecturers/lecturer_import.html',
        {'form': form, 'errors': errors, 'imported_count': imported_count}
    )



@admin_required
def assign_courses(request, id):
    lecturer = get_object_or_404(Lecturer, id=id)

    if request.method == 'POST':
        form = forms.Assignform(request.POST, lecturer=lecturer)

        if form.is_valid():
            selected_courses = form.cleaned_data['courses']

            # Recheck availability when the form is submitted.
            available_ids = set(
                Course.objects.filter(
                    lecturers__isnull=True,
                    id__in=selected_courses.values_list('id', flat=True)
                ).values_list('id', flat=True)
            )

            if selected_courses:
                if len(available_ids) != selected_courses.count():
                    messages.error(
                        request,
                        'One or more selected courses have already been '
                        'assigned to another lecturer. Please refresh and try again.'
                    )
                    return redirect('assign_courses', id=lecturer.id)

                lecturer.courses.add(
                    *selected_courses.filter(id__in=available_ids)
                )

                messages.success(
                    request,
                    f'{len(available_ids)} course(s) assigned to {lecturer.name}.'
                )
            else:
                messages.info(request, 'No courses were selected.')

            return redirect('lecturer_list')

    else:
        form = forms.Assignform(request.GET or None, lecturer=lecturer)

    filters_selected = bool(
        (
            request.POST.get('programme')
            if request.method == 'POST'
            else request.GET.get('programme')
        )
        and (
            request.POST.get('level')
            if request.method == 'POST'
            else request.GET.get('level')
        )
    )

    if (
        request.method == 'GET'
        and request.headers.get('x-requested-with') == 'XMLHttpRequest'
    ):
        html = render_to_string(
            'lecturers/partials/available_courses.html',
            {
                'form': form,
                'filters_selected': filters_selected
            },
            request=request
        )
        return JsonResponse({'html': html})

    return render(
        request,
        'lecturers/assign_courses.html',
        {
            'form': form,
            'lecturer': lecturer,
            'filters_selected': filters_selected
        }
    )

@admin_required
def unassign_course(request,lecturer_id,course_id):
    lecturer = get_object_or_404(Lecturer,id=lecturer_id)
    course = get_object_or_404(Course,id=course_id)
    if request.method == 'POST':
        lecturer.courses.remove(course) 
        messages.success(request, f"Course '{course.name}' unassigned successfully.")
        return redirect('lecturer_detail',id=lecturer.id)

    return render(request,'lecturers/unassign_course.html',{'lecturer':lecturer,'course':course})



@lecturer_required
def lecturer_dashboard(request):
    lecturer = get_object_or_404(Lecturer, user=request.user)
    period = get_object_or_404(AcademicPeriod, is_current=True)

    
    courses = lecturer.courses.filter(semester=period.semester)

    # Keep only students whose current level matches each course's level
    course_students = {}
    student_ids = set()

    for course in courses:
        matching_students = course.students.filter(level=course.level).distinct()

        course_students[course.id] = matching_students
        student_ids.update(matching_students.values_list('id', flat=True))

    students = Student.objects.filter(id__in=student_ids).distinct()

    # Results only for matching students and current-semester courses
    results = Result.objects.filter(
        student__in=students,
        course__in=courses
    ).select_related('student', 'course')

    # Keep only results where the student matches that specific course's level
    matching_results = [
        result for result in results
        if result.student.level == result.course.level
    ]

    scores = [result.total for result in matching_results]

    courses_taught = courses.count()
    total_students = len(student_ids)

    average_score = (
        sum(scores) / len(scores)
        if scores else None
    )

    # Students who need attention
    students_at_risk = []

    for result in matching_results:
        if result.total < 20:
            students_at_risk.append({
                'student': result.student,
                'course': result.course,
                'score': result.total,
            })

    return render(
        request,
        'lecturers/dashboard.html',
        {
            'courses': courses,
            'lecturer': lecturer,
            'total_students': total_students,
            'courses_taught': courses_taught,
            'students_at_risk': students_at_risk,
            'average_score': average_score,
        }
    )


@lecturer_required
def lecturer_course(request, id):
    lecturer = get_object_or_404(Lecturer,user=request.user)

    course = get_object_or_404(Course,id=id,lecturers=lecturer)

    # Get the search query
    query = request.GET.get('q', '').strip()

    # Get students enrolled in this course
    students = course.students.filter(level=course.level)

    # Filter by name or index number
    if query:
        students = students.filter(
            Q(name__icontains=query) |
            Q(index_num__icontains=query)
        )

    # Preserve the existing result prefetching
    students = students.prefetch_related(Prefetch('results',queryset=Result.objects.filter(course=course),to_attr='course_result'))

    return render(request,'lecturers/lecturer_course.html',{'course': course,'students': students,'query': query,})

def lecturer_courses(request):
    lecturer = get_object_or_404(Lecturer,user=request.user)
    period = AcademicPeriod.objects.get(is_current = True)
    courses = lecturer.courses.filter(semester=period.semester)
    return render(request,'lecturers/lecturer_courses.html',{'lecturer':lecturer,'courses':courses})

@lecturer_required
def results_create(request ,course_id,student_id):
    form = forms.Resutlform()

    lecturer = get_object_or_404(Lecturer,user=request.user)
    course = get_object_or_404(Course,id=course_id,lecturers = lecturer)
    student = get_object_or_404(Student,id=student_id,courses = course)

    if request.method == 'POST':
        form = forms.Resutlform(request.POST)
        if form.is_valid():
            result = form.save(commit=False)
            result.student = student
            result.course = course
            result.save()
            messages.success(request,f"Results for {student.name} in {course.name} saved successfully.")
            return redirect('lecturer_course', id=course.id )
        
    return render(request,'lecturers/results_create.html',{'form':form, 'student':student,'course':course})

@lecturer_required
def results_view(request,course_id,student_id):
    lecturer = get_object_or_404(Lecturer,user=request.user)
    course = get_object_or_404(Course,id=course_id,lecturers = lecturer)
    student = get_object_or_404(Student,id=student_id,courses = course)
    result = get_object_or_404(Result,course=course,student=student)
    return render(request,'lecturers/results_view.html',{'lecturer':lecturer,'course':course,'student':student,'result':result})

@lecturer_required
def results_update(request,course_id,student_id):
    lecturer  = get_object_or_404(Lecturer,user=request.user)
    course = get_object_or_404(Course,id=course_id,lecturers = lecturer)
    student = get_object_or_404(Student,id=student_id,courses = course)
    results = get_object_or_404(Result,student = student,course = course)

    form = forms.Resutlform(instance = results)

    if request.method == 'POST':
        form = forms.Resutlform(request.POST,instance=results)
        if form.is_valid():
            form.save()
            messages.success(request,f"Results for {student.name} in {course.name} updated successfully.")
            return redirect('results_view', course_id=course.id, student_id=student.id)

        else:
            form = forms.Resutlform(instance=results)
            
    return render(request,'lecturers/results_update.html',{'lecturer':lecturer,'course':course,'student':student,'results':results,'form':form,})

@lecturer_required
def import_results_view(request, course_id):
    lecturer = request.user.lecturer

    try:
        course = lecturer.courses.get(id=course_id)
    except Course.DoesNotExist:
        messages.error(request,"You are not assigned to this course.")
        return redirect("lecturer_dashboard")

    if request.method == "POST":

        uploaded_file = request.FILES.get("result_file")

        if not uploaded_file:
            messages.error(request,"Please select a CSV or Excel file.")

            return render(request,"lecturers/result_import.html",{"course": course})

        try:
            dataframe, columns, missing_columns,quiz_error = (
                get_result_columns(uploaded_file)
            )

        except ValueError as error:
            messages.error(request, str(error))

            return render(
                request,
                "lecturers/result_import.html",{"course": course})

        if missing_columns:
            missing = format_missing_columns(missing_columns)

            messages.error(request, "Missing required columns: "+ ", ".join(missing))

            return render(request,"lecturers/result_import.html",{"course": course})

        if quiz_error:
            messages.error(request, quiz_error)

            return render(request,"lecturers/result_import.html",{"course": course})

        students = course.students.all()

        successful_results, failed_rows = import_results(
            dataframe,
            columns,
            students
        )

        saved_results = save_imported_results(
            successful_results,
            course
        )

        created_count = sum(
            1
            for item in saved_results
            if item["created"]
        )

        updated_count = len(saved_results) - created_count

        if created_count or updated_count:
            messages.success(request,f"Import completed: {created_count} result(s) created "f"and {updated_count} updated.")

        if failed_rows:
            messages.warning(request,f"{len(failed_rows)} row(s) could not be imported. "f"Review the errors below.")

        return render(
            request,
            "lecturers/result_import.html",
            {
                "course": course,
                "created_count": created_count,
                "updated_count": updated_count,
                "failed_rows": failed_rows,
            }
        )

    return render(request,"lecturers/result_import.html",{"course": course,})


@lecturer_required
def search_course_students(request, id):
    lecturer = get_object_or_404(
        Lecturer,
        user=request.user
    )

    course = get_object_or_404(
        Course,
        id=id,
        lecturers=lecturer
    )

    query = request.GET.get('q', '').strip()

    students = course.students.all()

    if query:
        students = students.filter(
            Q(name__icontains=query) |
            Q(index_num__icontains=query)
        )

    students = students.prefetch_related(
        Prefetch(
            'results',
            queryset=Result.objects.filter(course=course),
            to_attr='course_result'
        )
    )

    html = render_to_string(
        'lecturers/partials/student_table.html',
        {
            'course': course,
            'students': students,
            'query': query,
        },
        request=request
    )

    return JsonResponse({'html': html})
