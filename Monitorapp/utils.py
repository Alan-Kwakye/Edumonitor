def get_role(user):
    if user.is_superuser or user.groups.filter(name='Admin').exists():
        return "Admin"

    elif user.groups.filter(name='Student').exists():
        return "Student"

    elif user.groups.filter(name='Lecturer').exists():
        return "Lecturer"

    else:
        return None