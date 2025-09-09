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
<<<<<<< HEAD
        self.fields.pop('username', None)
class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ["first_name", "last_name", "avatar", "preferences"]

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


=======
        self.fields.pop('username', None)
>>>>>>> e517095f9806275ffa5014f1ed63846dfa76cfee
