from django import forms
from django.utils.translation import gettext_lazy as _

from .models import FoodListing


class FoodListingForm(forms.ModelForm):
    class Meta:
        model = FoodListing
        fields = [
            "title",
            "description",
            "quantity",
            "district",
            "category",
            "expiration_date",
            "image",
            "contact",
        ]
        widgets = {
            "expiration_date": forms.DateInput(attrs={"type": "date"}),
            "contact": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": _("For example: Viber +373…, email, Telegram — whatever suits you"),
            }),
        }
        help_texts = {
            "contact": _("Only registered users will see it, after pressing “Pick up”."),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Empty is allowed in the database (old listings),
        # but every new or edited listing must have a contact.
        self.fields["contact"].required = True
