from django.shortcuts import render, redirect, get_object_or_404
from .models import User, Admin, Project, Task


def login_view(request):
    if request.method == 'POST':
        login = request.POST.get('login')
        password = request.POST.get('password')

        # Сначала проверяем, не админ ли это
        try:
            admin = Admin.objects.get(login=login, password=password)
            request.session['admin_id'] = admin.id
            request.session['is_admin'] = True
            return redirect('admin_index')
        except Admin.DoesNotExist:
            pass

        # Если не админ, проверяем обычного пользователя
        try:
            user = User.objects.get(login=login, password=password)
            request.session['user_id'] = user.id
            request.session['user_role'] = user.role
            request.session['user_name'] = user.name
            request.session['is_admin'] = False
            return redirect('user_index')
        except User.DoesNotExist:
            return redirect('login')

    return render(request, 'login.html')


def logout_view(request):
    request.session.flush()
    return redirect('login')


# Администраторская страница (для модели Admin)
def admin_index(request):
    if not request.session.get('is_admin'):
        return redirect('login')

    users = User.objects.all()
    projects = Project.objects.all()
    tasks = Task.objects.all()

    # Словари для перевода статусов
    project_status_map = {
        'planning': 'Планирование',
        'in_progress': 'В процессе',
        'completed': 'Завершён',
        'on_hold': 'Приостановлен',
    }

    task_status_map = {
        'new': 'Новая',
        'in_progress': 'В процессе',
        'completed': 'Завершена',
        'cancelled': 'Отменена',
    }

    # Добавляем русские статусы к каждому объекту
    for project in projects:
        project.status_ru = project_status_map.get(project.status, project.status)

    for task in tasks:
        task.status_ru = task_status_map.get(task.status, task.status)

    return render(request, 'admin_index.html', {
        'users': users,
        'projects': projects,
        'tasks': tasks,
    })


# Пользовательская страница (для модели User)
def user_index(request):
    if not request.session.get('user_id'):
        return redirect('login')

    projects = Project.objects.all()
    tasks = Task.objects.all()

    # Словари для перевода статусов
    project_status_map = {
        'planning': 'Планирование',
        'in_progress': 'В процессе',
        'completed': 'Завершён',
        'on_hold': 'Приостановлен',
    }

    task_status_map = {
        'new': 'Новая',
        'in_progress': 'В процессе',
        'completed': 'Завершена',
        'cancelled': 'Отменена',
    }

    # Добавляем русские статусы к каждому объекту
    for project in projects:
        project.status_ru = project_status_map.get(project.status, project.status)

    for task in tasks:
        task.status_ru = task_status_map.get(task.status, task.status)

    return render(request, 'user_index.html', {
        'projects': projects,
        'tasks': tasks,
        'user_name': request.session.get('user_name')
    })


# Управление пользователями (только для админов)
def add_user(request):
    if not request.session.get('is_admin'):
        return redirect('login')

    if request.method == 'POST':
        User.objects.create(
            name=request.POST.get('name'),
            email=request.POST.get('email'),
            role=request.POST.get('role'),
            login=request.POST.get('login'),
            password=request.POST.get('password')
        )
        return redirect('admin_index')
    return render(request, 'add_user.html')


def delete_user(request, user_id):
    if not request.session.get('is_admin'):
        return redirect('login')

    get_object_or_404(User, id=user_id).delete()
    return redirect('admin_index')


# Управление проектами (только для админов)
def add_project(request):
    if not request.session.get('is_admin'):
        return redirect('login')

    if request.method == 'POST':
        Project.objects.create(
            name=request.POST['name'],
            description=request.POST['description'],
            start_date=request.POST['start_date'],
            status=request.POST['status']
        )
        return redirect('admin_index')
    return render(request, 'add_project.html')


def delete_project(request, project_id):
    if not request.session.get('is_admin'):
        return redirect('login')

    get_object_or_404(Project, id=project_id).delete()
    return redirect('admin_index')


# Управление задачами (только для админов)
def add_task(request):
    if not request.session.get('is_admin'):
        return redirect('login')

    if request.method == 'POST':
        Task.objects.create(
            name=request.POST['name'],
            description=request.POST['description'],
            start_date=request.POST['start_date'],
            status=request.POST['status'],
            id_project_id=request.POST['project_id'],
            id_user_id=request.POST['user_id']
        )
        return redirect('admin_index')

    return render(request, 'add_task.html', {
        'users': User.objects.all(),
        'projects': Project.objects.all(),
    })


def delete_task(request, task_id):
    if not request.session.get('is_admin'):
        return redirect('login')

    get_object_or_404(Task, id=task_id).delete()
    return redirect('admin_index')