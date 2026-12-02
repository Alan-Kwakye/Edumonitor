from .utils import get_role

def user_role(request):
     return {
        'role': get_role(request.user)
        }