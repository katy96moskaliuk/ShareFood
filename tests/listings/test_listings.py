from datetime import date, timedelta
import pytest
from listings.models import FoodListing
from django.urls import reverse
from django.utils import timezone


@pytest.mark.django_db
def test_create_food_listing():
    listing = FoodListing.objects.create(
        title="Fresh Apples",
        description="Fresh apples from the garden, around 3 kg",
        quantity="3 kg",
        district="centru",
        category="fruits",
        expiration_date=date(2026, 9, 1),
    )
    assert listing.title == "Fresh Apples"
    assert listing.category == "fruits"
    assert FoodListing.objects.count() == 1


@pytest.mark.django_db
def test_listings_list_view(client):
    url = reverse("listings:list")
    response = client.get(url)
    assert response.status_code == 200


@pytest.mark.django_db
def test_guest_cannot_create_listing(client):
    response = client.post(reverse("listings:list"), {"title": "Apples"})
    assert response.status_code == 302
    assert response.url == reverse("login")
    assert FoodListing.objects.count() == 0


@pytest.mark.django_db
def test_guest_cannot_open_my_listings(client):
    response = client.get(reverse("listings:my"))
    assert response.status_code == 302
    assert response.url.startswith(reverse("login"))


@pytest.mark.django_db
def test_my_listings_shows_only_own(client, django_user_model):
    anna = django_user_model.objects.create_user(username="anna", password="StrongPass12345")
    boris = django_user_model.objects.create_user(username="boris", password="StrongPass12345")
    FoodListing.objects.create(
        title="Annas apples", description="d", quantity="1 kg",
        district="centru", category="fruits",
        expiration_date=date(2026, 12, 1), owner=anna,
    )
    FoodListing.objects.create(
        title="Borises bread", description="d", quantity="1 pc",
        district="centru", category="bakery",
        expiration_date=date(2026, 12, 1), owner=boris,
    )
    client.force_login(anna)
    response = client.get(reverse("listings:my"))
    content = response.content.decode()
    assert "Annas apples" in content
    assert "Borises bread" not in content


def make_listing(owner, title="Apples", contact=""):
    return FoodListing.objects.create(
        title=title,
        description="d",
        quantity="1 kg",
        district="centru",
        category="fruits",
        # Always in the future: a fixed date would expire and hide the listing from the list
        expiration_date=timezone.localdate() + timedelta(days=30),
        owner=owner,
        contact=contact,
    )


@pytest.mark.django_db
def test_owner_can_delete_listing(client, django_user_model):
    anna = django_user_model.objects.create_user(username="anna", password="StrongPass12345")
    listing = make_listing(anna)
    client.force_login(anna)
    response = client.post(reverse("listings:delete", args=[listing.pk]))
    assert response.status_code == 302
    assert FoodListing.objects.count() == 0


@pytest.mark.django_db
def test_user_cannot_delete_foreign_listing(client, django_user_model):
    anna = django_user_model.objects.create_user(username="anna", password="StrongPass12345")
    boris = django_user_model.objects.create_user(username="boris", password="StrongPass12345")
    listing = make_listing(anna)
    client.force_login(boris)
    response = client.post(reverse("listings:delete", args=[listing.pk]))
    assert response.status_code == 404
    assert FoodListing.objects.count() == 1


@pytest.mark.django_db
def test_guest_cannot_delete_listing(client, django_user_model):
    anna = django_user_model.objects.create_user(username="anna", password="StrongPass12345")
    listing = make_listing(anna)
    response = client.post(reverse("listings:delete", args=[listing.pk]))
    assert response.status_code == 302
    assert response.url.startswith(reverse("login"))
    assert FoodListing.objects.count() == 1


@pytest.mark.django_db
def test_delete_requires_post(client, django_user_model):
    anna = django_user_model.objects.create_user(username="anna", password="StrongPass12345")
    listing = make_listing(anna)
    client.force_login(anna)
    response = client.get(reverse("listings:delete", args=[listing.pk]))
    assert response.status_code == 405
    assert FoodListing.objects.count() == 1

@pytest.mark.django_db
def test_owner_can_open_edit_page(client, django_user_model):
    anna = django_user_model.objects.create_user(username="anna", password="StrongPass12345")
    listing = make_listing(anna)
    client.force_login(anna)
    response = client.get(reverse("listings:edit", args=[listing.pk]))
    assert response.status_code == 200


@pytest.mark.django_db
def test_user_cannot_open_foreign_edit_page(client, django_user_model):
    anna = django_user_model.objects.create_user(username="anna", password="StrongPass12345")
    boris = django_user_model.objects.create_user(username="boris", password="StrongPass12345")
    listing = make_listing(anna)
    client.force_login(boris)
    response = client.get(reverse("listings:edit", args=[listing.pk]))
    assert response.status_code == 404


@pytest.mark.django_db
def test_guest_cannot_open_edit_page(client, django_user_model):
    anna = django_user_model.objects.create_user(username="anna", password="StrongPass12345")
    listing = make_listing(anna)
    response = client.get(reverse("listings:edit", args=[listing.pk]))
    assert response.status_code == 302
    assert response.url.startswith(reverse("login"))


# ---------- Redirects keep the language prefix (/uk/, /ru/, ...) ----------

# Smallest valid GIF (1x1 px) so the required image field passes validation
TINY_GIF = (
    b"GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff!\xf9\x04"
    b"\x01\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;"
)


@pytest.mark.django_db
def test_create_listing_redirect_keeps_language(client, django_user_model, settings, tmp_path):
    from django.core.files.uploadedfile import SimpleUploadedFile

    settings.MEDIA_ROOT = tmp_path
    anna = django_user_model.objects.create_user(username="anna", password="StrongPass12345")
    client.force_login(anna)
    response = client.post("/uk/listings/", {
        "title": "Apples",
        "description": "d",
        "quantity": "1 kg",
        "district": "centru",
        "category": "fruits",
        "expiration_date": "2026-12-31",
        "image": SimpleUploadedFile("apple.gif", TINY_GIF, content_type="image/gif"),
        "contact": "Viber: +37300000000",
    })
    assert response.status_code == 302
    assert response.url == "/uk/"
    assert FoodListing.objects.count() == 1


@pytest.mark.django_db
def test_guest_post_redirects_to_login_in_same_language(client):
    response = client.post("/ro/listings/", {"title": "Apples"})
    assert response.status_code == 302
    assert response.url == "/ro/accounts/login/"


@pytest.mark.django_db
def test_delete_redirect_keeps_language(client, django_user_model):
    anna = django_user_model.objects.create_user(username="anna", password="StrongPass12345")
    listing = make_listing(anna)
    client.force_login(anna)
    response = client.post(f"/ru/listings/{listing.pk}/delete/")
    assert response.status_code == 302
    assert response.url.startswith("/ru/")


# ---------- Pick up: owner's contact (#12) ----------

CONTACT = "Viber: +37300000000"
LIST_URL = "/en/listings/"  # explicit language: texts below are checked in English


@pytest.mark.django_db
def test_listing_without_contact_is_rejected(client, django_user_model, settings, tmp_path):
    from django.core.files.uploadedfile import SimpleUploadedFile

    settings.MEDIA_ROOT = tmp_path
    anna = django_user_model.objects.create_user(username="anna", password="StrongPass12345")
    client.force_login(anna)
    response = client.post(LIST_URL, {
        "title": "Apples",
        "description": "d",
        "quantity": "1 kg",
        "district": "centru",
        "category": "fruits",
        "expiration_date": "2026-12-31",
        "image": SimpleUploadedFile("apple.gif", TINY_GIF, content_type="image/gif"),
        "contact": "   ",  # only spaces = empty
    })
    assert response.status_code == 200  # form is shown again, no redirect
    assert "contact" in response.context["form"].errors
    assert FoodListing.objects.count() == 0


@pytest.mark.django_db
def test_contact_is_prefilled_from_last_listing(client, django_user_model):
    anna = django_user_model.objects.create_user(username="anna", password="StrongPass12345")
    old = make_listing(anna, title="Old", contact="old contact")
    new = make_listing(anna, title="New", contact=CONTACT)
    empty = make_listing(anna, title="Old without contact")  # newest, but empty -> skipped
    # Make the order of creation explicit (same-second timestamps are possible in tests)
    FoodListing.objects.filter(pk=old.pk).update(created_at=timezone.now() - timedelta(days=3))
    FoodListing.objects.filter(pk=new.pk).update(created_at=timezone.now() - timedelta(days=2))
    FoodListing.objects.filter(pk=empty.pk).update(created_at=timezone.now() - timedelta(days=1))

    client.force_login(anna)
    response = client.get(LIST_URL)
    assert response.context["form"].initial["contact"] == CONTACT
    assert response.context["contact_prefilled"] is True


@pytest.mark.django_db
def test_no_prefill_for_first_listing(client, django_user_model):
    anna = django_user_model.objects.create_user(username="anna", password="StrongPass12345")
    client.force_login(anna)
    response = client.get(LIST_URL)
    assert response.context["form"].initial.get("contact", "") == ""
    assert response.context["contact_prefilled"] is False


@pytest.mark.django_db
def test_guest_does_not_receive_contact(client, django_user_model):
    ion = django_user_model.objects.create_user(username="ion", password="StrongPass12345")
    make_listing(ion, contact=CONTACT)
    content = client.get(LIST_URL).content.decode()
    assert CONTACT not in content  # not even hidden in the HTML
    assert "Log in to pick up" in content


@pytest.mark.django_db
def test_logged_in_user_sees_contact(client, django_user_model):
    ion = django_user_model.objects.create_user(username="ion", password="StrongPass12345")
    anna = django_user_model.objects.create_user(username="anna", password="StrongPass12345")
    make_listing(ion, contact=CONTACT)
    client.force_login(anna)
    content = client.get(LIST_URL).content.decode()
    assert CONTACT in content
    assert "How to contact ion" in content


@pytest.mark.django_db
def test_owner_sees_note_instead_of_pick_up(client, django_user_model):
    ion = django_user_model.objects.create_user(username="ion", password="StrongPass12345")
    make_listing(ion, contact=CONTACT)
    client.force_login(ion)
    content = client.get(LIST_URL).content.decode()
    assert "This is your listing" in content
    assert "How to contact ion" not in content


@pytest.mark.django_db
def test_contact_html_is_escaped(client, django_user_model):
    ion = django_user_model.objects.create_user(username="ion", password="StrongPass12345")
    anna = django_user_model.objects.create_user(username="anna", password="StrongPass12345")
    make_listing(ion, contact="<script>alert(1)</script>\nsecond line")
    client.force_login(anna)
    content = client.get(LIST_URL).content.decode()
    assert "<script>alert(1)</script>" not in content  # shown as text, never executed
    assert "&lt;script&gt;" in content
    assert "<br>second line" in content  # line breaks are kept
