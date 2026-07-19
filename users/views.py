from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import StudentRegistrationForm

def login_page(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('admin_dashboard')
        else:
            return redirect('student_dashboard')

    if request.method == 'POST':
        # Get the data from the form
        username = request.POST.get('username')
        password = request.POST.get('password')
        role = request.POST.get('role')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            if role == 'admin' and user.is_staff:
                login(request, user)
                return redirect('admin_dashboard')
            elif role == 'student' and not user.is_staff:
                login(request, user)
                return redirect('student_dashboard')
            else:
                # Role mismatch
                messages.error(request, 'Invalid role for this user.')
                return redirect('login_page')
        else:
            messages.error(request, 'Invalid username or password.')
            return redirect('login_page')

    return render(request, 'login.html')

@login_required
def logout_page(request):
    logout(request)
    return redirect('login_page')



def student_register(request):
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, f'Your account has been created! You can now log in.')
            return redirect('login_page') # Redirect to your existing login page
        else:
            # Display form errors
            pass 
    else:
        form = StudentRegistrationForm()
    
    context = {
        'form': form,
    }
    return render(request, 'register.html', context)
