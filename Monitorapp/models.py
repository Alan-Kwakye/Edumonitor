from django.db import models,transaction
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator,MaxValueValidator 
# Create your models here.
class Programme(models.Model):
    name = models.CharField(max_length=100)
    code_prefix = models.CharField(max_length=3, unique=True)

    def __str__(self):
        return f"{self.name} ({self.code_prefix})"


class Student(models.Model):
    user = models.OneToOneField(User,on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    index_num = models.CharField(max_length=17)
    programme = models.ForeignKey(Programme, on_delete=models.PROTECT,related_name='students')
    department = models.CharField(max_length=100)
    level  = models.IntegerField()


    def __str__(self):
        return self.name


class Lecturer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    staff_id = models.CharField(max_length=20)


    def __str__(self):
        return self.name

class Course(models.Model):
    course_code = models.CharField(unique=True,max_length=5)
    name = models.CharField(max_length=50)
    level = models.IntegerField()
    semester = models.IntegerField()
    credit_hours = models.IntegerField(default=1)
    programme = models.ForeignKey(Programme,on_delete=models.PROTECT,related_name='courses')
    students = models.ManyToManyField(Student,related_name='courses')
    lecturers = models.ManyToManyField(Lecturer,related_name='courses')


    def save(self, *args, **kwargs):
        is_new = self.pk is None
        code = self.course_code.upper()

        self.course_code = code

        self.level = int(code[-3]) * 100

        last_digit = int(code[-1])

        if last_digit % 2 == 0:
            self.semester = 2
        else:
            self.semester = 1

        super().save(*args, **kwargs)

        if is_new:
            current_period = AcademicPeriod.objects.filter(is_current=True).first()

        # Assign only when the course belongs to the current semester.
        if current_period and current_period.semester == self.semester:
            eligible_students = Student.objects.filter(
                programme=self.programme,
                level=self.level
            )

            self.students.add(*eligible_students)


    def __str__(self):
        return self.name


class Result(models.Model):
    quiz = models.DecimalField(decimal_places=1,max_digits=4,validators=[MinValueValidator(0),MaxValueValidator(20)])
    attendance = models.PositiveIntegerField(validators=[MinValueValidator(0),MaxValueValidator(10)])
    group_work = models.PositiveIntegerField(null=True,blank=True,validators=[MinValueValidator(0),MaxValueValidator(10)])
    assignment = models.PositiveIntegerField(validators=[MinValueValidator(0),MaxValueValidator(10)])
    quiz_max = models.PositiveIntegerField(choices=[(10, "10"),(20, "20"),],default=10)
    quiz_1 = models.DecimalField(max_digits=4,decimal_places=1,null=True,blank=True,validators=[ MinValueValidator(0),MaxValueValidator(10)])
    quiz_2 = models.DecimalField(max_digits=4,decimal_places=1,null=True,blank=True,validators=[MinValueValidator(0),MaxValueValidator(10)])
    student = models.ForeignKey(Student,on_delete=models.CASCADE,related_name='results')
    course = models.ForeignKey(Course,on_delete=models.CASCADE, related_name='results')


    class Meta:
        constraints = [models.UniqueConstraint( fields=['student', 'course'],name='unique_student_course_result')]

    def __str__(self):
        return f"{self.student.name} - {self.course.name}" 

    @property
    def total(self):
        if self.group_work is not None:
            return self.attendance + self.quiz + self.group_work + self.assignment

        else:
            return self.attendance + self.quiz + self.assignment
    
        






class AcademicPeriod(models.Model):
    academic_year = models.CharField(max_length=20)
    semester = models.IntegerField()
    is_current = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['is_current'],
                condition=models.Q(is_current=True),
                name='only_one_current_academic_period'
            )
        ]

    def __str__(self):
        return f"{self.academic_year} - Semester {self.semester}"

    def save(self, *args, **kwargs):
        if self.is_current:
            AcademicPeriod.objects.filter(
                is_current=True
            ).exclude(
                pk=self.pk
            ).update(
                is_current=False
            )

        super().save(*args, **kwargs)

    def advance(self):
        """
        Advance to the next semester.
        Promote students when entering a new academic year.
        Preserve historical course assignments and results.
        """

        if self.semester == 1:
            next_semester = 2
            next_academic_year = self.academic_year

        elif self.semester == 2:
            next_semester = 1

            start_year, end_year = self.academic_year.split('/')

            next_start_year = int(start_year) + 1
            next_end_year = int(end_year) + 1

            next_academic_year = (
                f"{next_start_year}/{next_end_year}"
            )

        else:
            raise ValueError(
                "Semester must be either 1 or 2."
            )

        with transaction.atomic():

            # Promote students only when entering a new academic year.
            if self.semester == 2:
                students_to_promote = list(
                    Student.objects.filter(
                        level__in=[100, 200, 300]
                    )
                )

                for student in students_to_promote:
                    student.level += 100

                Student.objects.bulk_update(
                    students_to_promote,
                    ['level']
                )

            # Activate the next academic period.
            next_period = AcademicPeriod.objects.create(
                academic_year=next_academic_year,
                semester=next_semester,
                is_current=True
            )

            # Assign courses matching each student's current level,
            # programme and the new semester.
            # add() preserves existing course assignments.
            students = Student.objects.select_related(
                'programme'
            ).all()

            for student in students:
                courses = Course.objects.filter(
                    programme=student.programme,
                    level=student.level,
                    semester=next_semester
                )

                student.courses.add(*courses)

        return next_period