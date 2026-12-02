from django.urls import path
from .import views

urlpatterns = [
    path('index',views.index,name='index'),
    path('',views.signin,name='signin'),
    path('logout/',views.logout_user,name='logout'),
    path('academic-period/',views.academic_period,name='academic_period'),
    path('academic-period/advance/',views.advance_semester,name='advance_semester'),
    path('profile/',views.profile,name='profile'),
    path('profile/password-change/',views.password_change,name='password_change'),

    #Courses
    path('courses/',views.course_list,name='courses'),
    path('course/<int:id>',views.course_detail,name='course_detail'),
    path('create/',views.course_create,name='course_create'),
    path('course/update/<int:id>/',views.course_update,name='course_update'),
    path('course/delete/<int:id>/',views.course_delete,name='course_delete'),
    #Students
    path('students/',views.student_list,name='student_list'),
    path('student/<int:id>/',views.student_detail,name='student_detail'),
    path('students/createstudent/',views.student_create,name='student_create'),
    path('students/update/<int:id>/',views.student_update,name='student_update'),
    path('students/delete/<int:id>/',views.student_delete,name='student_delete'),
    path('student/dashboard/',views.student_dashboard,name='student_dashboard'),
    path('course/<int:course_id>/results/',views.student_results,name='student_results'),
    path('student/courses/',views.student_courses,name='student_courses'),
    path('students/import/',views.student_import,name='student_import'),
    path('students/search/',views.admin_student_search,name='admin_student_search',),

    #Lecturers
    path('lecturers/lecturercreate/',views.lecturer_create,name='lecturer_create'),
    path('lecturers/import/', views.lecturer_import, name='lecturer_import'),
    path('lecturers/search/', views.admin_lecturer_search, name='admin_lecturer_search'),
    path('lecturers/<int:id>/update/',views.lecturer_update,name='lecturer_update'),
    path('lecturers/<int:id>/delete/',views.lecturer_delete,name='lecturer_delete'),
    path('lecturer/<int:id>/detail/',views.lecturer_detail,name='lecturer_detail'),
    path('lecturers/',views.lecturer_list,name='lecturer_list'),
    path('lecturers/<int:id>/assigncourses/',views.assign_courses,name='assign_courses'),
    path('lecturers/<int:lecturer_id>/unassign/course/<int:course_id>/',views.unassign_course,name='unassign_course'),
    path('lecturer/dashboard/',views.lecturer_dashboard,name='lecturer_dashboard'),
    path('lecturercourse/<int:id>/',views.lecturer_course,name='lecturer_course'),
    path('lecturer/courses/',views.lecturer_courses,name='lecturer_courses'),
    path('course/<int:course_id>/student/<int:student_id>/result/create/',views.results_create,name='results_create'),
    path('course/<int:course_id>/student/<int:student_id>/result/view/',views.results_view,name='results_view'),
    path('course/<int:course_id>/student/<int:student_id>/result/update/',views.results_update,name='results_update'),
    path("results/import/<int:course_id>/",views.import_results_view,name="import_results"),
    path('lecturer/course/<int:id>/search/',views.search_course_students,name='search_course_students'),
    ]
