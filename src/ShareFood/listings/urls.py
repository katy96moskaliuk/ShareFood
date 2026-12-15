from django.urls import path
from . import views

app_name = 'listings'

urlpatterns = [
    path("", views.listings_list, name="list"),
    path("my/", views.my_listings, name="my"),
    path("<int:pk>/delete/", views.listing_delete, name="delete"),
    path("<int:pk>/edit/", views.listing_edit, name="edit"),
    path("<int:pk>/given/", views.listing_mark_given, name="given"),
    path("<int:pk>/given/undo/", views.listing_unmark_given, name="given_undo"),
]
