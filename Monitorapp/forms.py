from django import forms
from .models import *
from django.contrib.auth.forms import PasswordChangeForm


# ============================================================
# SHARED FORM STYLES
# ============================================================

INPUT_CLASSES = (
    'w-full bg-white '
    'border border-slate-300 '
    'rounded-xl '
    'px-4 py-3 '
    'text-slate-900 '
    'placeholder-slate-400 '
    'focus:outline-none '
    'focus:ring-2 '
    'focus:ring-green-600 '
    'focus:border-green-600 '
    'transition'
)

SELECT_CLASSES = (
    'w-full bg-white '
    'border border-slate-300 '
    'rounded-xl '
    'px-4 py-3 '
    'text-slate-900 '
    'focus:outline-none '
    'focus:ring-2 '
    'focus:ring-green-600 '
    'focus:border-green-600 '
    'transition'
)

NUMBER_CLASSES = INPUT_CLASSES




class Courseform(forms.ModelForm):

    programme = forms.ModelChoiceField(
        queryset=Programme.objects.all(),
        empty_label="Select Programme",
        widget=forms.Select(attrs={
            'class': SELECT_CLASSES,
        })
    )

    class Meta:
        model = Course

        exclude = [
            'students',
            'lecturers',
            'semester',
            'level'
        ]

        widgets = {
            'course_code': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': 'e.g. CE131',
            }),

            'name': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': 'Enter course name',
            }),

            'credit_hours': forms.NumberInput(attrs={
                'class': NUMBER_CLASSES,
                'placeholder': 'e.g. 3',
                'min': 1,
            }),
        }

    def clean(self):
        cleaned_data = super().clean()

        code = cleaned_data.get('course_code')
        programme = cleaned_data.get('programme')

        if code:
            code = code.strip().upper()
            cleaned_data['course_code'] = code

        # Check course code structure
        if code:
            if len(code) != 5:
                self.add_error(
                    'course_code',
                    'Course code must contain exactly 5 characters.'
                )

            elif not code[-1].isdigit():
                self.add_error(
                    'course_code',
                    'The last character of the course code must be a number.'
                )

            elif not code[-3].isdigit():
                self.add_error(
                    'course_code',
                    'The level digit in the course code must be a number.'
                )

        # Check programme prefix
        if code and programme:
            if not code.startswith(programme.code_prefix):
                self.add_error(
                    'course_code',
                    f"This course code must start with "
                    f"{programme.code_prefix} for {programme.name}."
                )

        # Check duplicate course code
        if code:
            existing_course = Course.objects.filter(
                course_code=code
            ).first()

            if existing_course:
                self.add_error(
                    'course_code',
                    'A course with this course code already exists.'
                )

        return cleaned_data




class Studentform(forms.ModelForm):

    class Meta:
        model = Student

        exclude = ['user']

        widgets = {
            'index_num': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': 'Enter index number',
            }),

            'name': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': 'Enter full name',
            }),

            'programme': forms.Select(attrs={
                'class': SELECT_CLASSES,
            }),

            'department': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': 'Enter department',
            }),

            'level': forms.NumberInput(attrs={
                'class': NUMBER_CLASSES,
                'placeholder': 'e.g. 100',
                'min': 100,
                'max': 400,
                'step': 100,
            }),
        }

    def clean_index_num(self):
        index_num = self.cleaned_data['index_num'].strip()

        if Student.objects.filter(index_num=index_num).exists():
            raise forms.ValidationError(
                "A student with this index number already exists."
            )

        return index_num

    def clean_level(self):
        level = self.cleaned_data['level']

        if level not in [100, 200, 300, 400]:
            raise forms.ValidationError(
                "Level must be 100, 200, 300, or 400."
            )

        return level



class StudentImportForm(forms.Form):

    file = forms.FileField(
        label="CSV file",
        widget=forms.ClearableFileInput(attrs={
            'class': (
                'block w-full '
                'text-sm text-slate-600 '
                'file:mr-4 '
                'file:py-2.5 '
                'file:px-4 '
                'file:rounded-lg '
                'file:border-0 '
                'file:bg-green-100 '
                'file:text-green-700 '
                'file:font-semibold '
                'hover:file:bg-green-200 '
                'transition'
            ),
            'accept': '.csv',
        })
    )




class StudentUpdate(forms.ModelForm):

    class Meta:
        model = Student

        exclude = ['user']

        widgets = {
            'index_num': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': 'Enter index number',
            }),

            'name': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': 'Enter full name',
            }),

            'programme': forms.Select(attrs={
                'class': SELECT_CLASSES,
            }),

            'department': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': 'Enter department',
            }),

            'level': forms.NumberInput(attrs={
                'class': NUMBER_CLASSES,
                'placeholder': 'e.g. 100',
                'min': 100,
                'max': 400,
                'step': 100,
            }),
        }




class LecturerForm(forms.ModelForm):

    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': INPUT_CLASSES,
            'placeholder': 'Enter username',
            'autocomplete': 'username',
        })
    )

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': INPUT_CLASSES,
            'placeholder': 'Enter password',
            'autocomplete': 'new-password',
        })
    )

    class Meta:
        model = Lecturer
        exclude = ['user']

        widgets = {
            'staff_id': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': 'Enter staff ID',
            }),

            'name': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': 'Enter lecturer name',
            }),

            'department': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': 'Enter department',
            }),
        }

    def clean_username(self):
        username = self.cleaned_data['username'].strip()

        if User.objects.filter(username=username).exists():
            raise forms.ValidationError(
                "This username is already taken."
            )

        return username

    def clean_staff_id(self):
        staff_id = self.cleaned_data['staff_id'].strip()

        if Lecturer.objects.filter(staff_id=staff_id).exists():
            raise forms.ValidationError(
                "A lecturer with this staff ID already exists."
            )

        return staff_id





class LecturerImportForm(forms.Form):
    file = forms.FileField(
        label="CSV file",
        widget=forms.ClearableFileInput(attrs={
            'class': (
                'block w-full text-sm text-slate-600 '
                'file:mr-4 file:py-2.5 file:px-4 '
                'file:rounded-lg file:border-0 '
                'file:bg-green-100 file:text-green-700 '
                'file:font-semibold hover:file:bg-green-200 transition'
            ),
            'accept': '.csv',
        })
    )




class LecturerUpdateForm(forms.ModelForm):

    class Meta:
        model = Lecturer

        exclude = ['user']

        widgets = {
            'staff_id': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': 'Enter staff ID',
            }),

            'name': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': 'Enter lecturer name',
            }),

            'department': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': 'Enter department',
            }),
        }




class Assignform(forms.Form):

    programme = forms.ModelChoiceField(
        queryset=Programme.objects.all(),
        empty_label="Select Programme",
        widget=forms.Select(attrs={
            'class': SELECT_CLASSES,
        })
    )

    level = forms.ChoiceField(
        choices=[
            (100, '100'),
            (200, '200'),
            (300, '300'),
            (400, '400'),
        ],
        label="Level",
        widget=forms.Select(attrs={
            'class': SELECT_CLASSES,
        })
    )

    courses = forms.ModelMultipleChoiceField(
        queryset=Course.objects.none(),
        widget=forms.CheckboxSelectMultiple(attrs={
            'class': 'space-y-3',
        }),
        required=False
    )

    def __init__(self, *args, lecturer=None, **kwargs):
        super().__init__(*args, **kwargs)

        period = AcademicPeriod.objects.filter(
            is_current=True
        ).first()

        courses = Course.objects.none()

        if period:
            courses = Course.objects.filter(
                semester=period.semester,
                lecturers__isnull=True
            )

        if self.is_bound:
            programme_id = self.data.get('programme')
            level = self.data.get('level')

            if programme_id:
                courses = courses.filter(
                    programme_id=programme_id
                )

            if level:
                courses = courses.filter(
                    level=level
                )

        self.fields['courses'].queryset = courses.distinct()

        self.fields['courses'].label_from_instance = (
            lambda obj: f"{obj.course_code} — {obj.name}"
        )





class Resutlform(forms.ModelForm):

    class Meta:
        model = Result

        fields = (
            'quiz',
            'attendance',
            'group_work',
            'assignment'
        )

        widgets = {
            'quiz': forms.NumberInput(attrs={
                'class': NUMBER_CLASSES,
                'min': 0,
                'max': 10,
                'step': 1,
                'placeholder': 'Quiz score',
            }),

            'assignment': forms.NumberInput(attrs={
                'class': NUMBER_CLASSES,
                'min': 0,
                'max': 10,
                'step': 1,
                'placeholder': 'Assignment score',
            }),

            'attendance': forms.NumberInput(attrs={
                'class': NUMBER_CLASSES,
                'min': 0,
                'max': 10,
                'step': 1,
                'placeholder': 'Attendance score',
            }),

            'group_work': forms.NumberInput(attrs={
                'class': NUMBER_CLASSES,
                'min': 0,
                'max': 10,
                'step': 1,
                'placeholder': 'Group work score',
            }),
        }

    def clean_quiz(self):
        score = self.cleaned_data['quiz']

        if score < 0 or score > 10:
            raise forms.ValidationError(
                "Quiz score must be between 0 and 10."
            )

        return score

    def clean_assignment(self):
        score = self.cleaned_data['assignment']

        if score < 0 or score > 10:
            raise forms.ValidationError(
                "Assignment score must be between 0 and 10."
            )

        return score

    def clean_attendance(self):
        score = self.cleaned_data['attendance']

        if score < 0 or score > 10:
            raise forms.ValidationError(
                "Attendance score must be between 0 and 10."
            )

        return score

    def clean_group_work(self):
        score = self.cleaned_data['group_work']

        if score < 0 or score > 10:
            raise forms.ValidationError(
                "Group work score must be between 0 and 10."
            )

        return score


class CustomPasswordChangeForm(PasswordChangeForm):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs.update({
                'class': INPUT_CLASSES,
            })

        self.fields['old_password'].widget.attrs.update({
            'placeholder': 'Enter your current password',
        })

        self.fields['new_password1'].widget.attrs.update({
            'placeholder': 'Enter your new password',
        })

        self.fields['new_password2'].widget.attrs.update({
            'placeholder': 'Confirm your new password',
        })