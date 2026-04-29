def current_user_role(request):
    user = request.user
    if not user.is_authenticated:
        return {'user_role': 'guest'}
    if user.is_superuser:
        return {'user_role': 'admin'}
    if user.groups.filter(name='managers').exists():
        return {'user_role': 'manager'}
    return {'user_role': 'client'}
