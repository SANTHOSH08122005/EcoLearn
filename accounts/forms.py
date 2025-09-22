from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True, label='Email Address')
    
    class Meta:
        model = CustomUser  # ← MUST be CustomUser, not default User
        fields = ('email', 'password1', 'password2')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Remove username field completely
        self.fields.pop('username', None)
from django import forms
from django.contrib.auth.models import User
from .models import UserProfile

class ProfileUpdateForm(forms.ModelForm):
    first_name = forms.CharField(required=False)
    last_name = forms.CharField(required=False)
    email = forms.EmailField(required=False)

    class Meta:
        model = UserProfile
        fields = ["profile_pic", "bio"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user:
            self.fields["first_name"].initial = self.instance.user.first_name
            self.fields["last_name"].initial = self.instance.user.last_name
            self.fields["email"].initial = self.instance.user.email

    def save(self, commit=True):
        profile = super().save(commit=False)
        user = profile.user
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
            profile.save()
        return profile

# accounts/forms.py (append)
from django import forms
from .models import Category, SubCategory



class QuizStartForm(forms.Form):
    category = forms.ModelChoiceField(queryset=Category.objects.all(), required=True)
    subcategory = forms.ModelChoiceField(queryset=SubCategory.objects.all(), required=False)
    num_questions = forms.IntegerField(min_value=1, max_value=50, initial=10)
    difficulty = forms.ChoiceField(
        choices=[("easy","Easy"), ("medium","Medium"), ("hard","Hard")],
        initial="medium",
        required=True
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # If POST provides category id, filter subcategories
        if "category" in self.data:
            try:
                cat_id = int(self.data.get("category"))
                self.fields["subcategory"].queryset = SubCategory.objects.filter(category_id=cat_id)
            except (TypeError, ValueError):
                pass


