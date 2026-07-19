# users/forms.py

from django import forms
from django.contrib.auth.models import User
from .models import StudentGroup # Import the Group model
from .models import Profile # Assuming Profile model is here or import correctly

class StudentRegistrationForm(forms.ModelForm):
    # User Model Fields
    username = forms.CharField(max_length=150, required=True, widget=forms.TextInput(attrs={'placeholder': 'Username'}))
    first_name = forms.CharField(max_length=30, required=True, widget=forms.TextInput(attrs={'placeholder': 'First Name'}))
    last_name = forms.CharField(max_length=150, required=True, widget=forms.TextInput(attrs={'placeholder': 'Last Name'}))
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'placeholder': 'Email'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Password'}))
    password2 = forms.CharField(label='Confirm password', widget=forms.PasswordInput(attrs={'placeholder': 'Confirm Password'}))
    
    # Profile Model Fields
    phone_no = forms.CharField(max_length=15, required=False, widget=forms.TextInput(attrs={'placeholder': 'Phone Number'}))
    group = forms.ModelChoiceField(
        queryset=StudentGroup.objects.all(),
        required=True,
        empty_label="Select Group",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    profile_image = forms.ImageField(required=False, label='Profile Image (Optional)')


    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError('This username is already taken.')
        return username

    def clean(self):
        # Validation for password matching
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password2 = cleaned_data.get("password2")

        if password and password2 and password != password2:
            self.add_error('password2', "Passwords do not match.")
        return cleaned_data
        
    def save(self, commit=True):
        # 1. Create User object
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            email=self.cleaned_data['email'],
            password=self.cleaned_data['password'],
            first_name=self.cleaned_data['first_name'],
            last_name=self.cleaned_data['last_name']
        )
        
        # 2. Create Profile object and link it
        profile = Profile.objects.create(
            user=user,
            group=self.cleaned_data['group'],
            phone_no=self.cleaned_data['phone_no'],
        )
        
        # 3. Handle Profile Image upload
        if self.cleaned_data['profile_image']:
            profile.image = self.cleaned_data['profile_image']
            profile.save()
            
        return user