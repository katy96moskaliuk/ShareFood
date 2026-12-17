from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.utils import timezone

from .forms import FoodListingForm
from .models import FoodListing


def get_last_contact(user):
    """Contact from the user's most recent listing that has one, or ''."""
    last = (
        FoodListing.objects  # pylint: disable=no-member
        .filter(owner=user)
        .exclude(contact="")
        .order_by("-created_at")
        .first()
    )
    return last.contact if last else ""


def listings_list(request):
    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect("login")

        form = FoodListingForm(request.POST, request.FILES)
        if form.is_valid():
            listing = form.save(commit=False)
            listing.owner = request.user
            listing.save()
            return redirect("home")
    else:
        # Prefill the contact from the user's previous listing, so they only need to check it
        initial = {}
        if request.user.is_authenticated:
            initial["contact"] = get_last_contact(request.user)
        form = FoodListingForm(initial=initial)

    # Read filters from the query string and ignore unknown values
    district = request.GET.get("district", "")
    category = request.GET.get("category", "")
    show_expired = bool(request.GET.get("show_expired"))

    # select_related("owner"): load each listing's owner in the same query (the card shows the owner's name)
    listings = FoodListing.objects.select_related("owner").order_by("-created_at")  # pylint: disable=no-member

    # Food that was already given away is not shown to anyone (only in the owner's "My listings")
    listings = listings.filter(given_at__isnull=True)

    if district in dict(FoodListing.DISTRICT_CHOICES):
        listings = listings.filter(district=district)
    else:
        district = ""

    if category in dict(FoodListing.CATEGORY_CHOICES):
        listings = listings.filter(category=category)
    else:
        category = ""

    # Hide expired listings unless explicitly requested
    if not show_expired:
        listings = listings.filter(expiration_date__gte=timezone.localdate())

    return render(request, "listings/index.html", {
        "listings": listings,
        "form": form,
        "districts": FoodListing.DISTRICT_CHOICES,
        "categories": FoodListing.CATEGORY_CHOICES,
        "current_district": district,
        "current_category": category,
        "show_expired": show_expired,
        "has_filters": bool(district or category or show_expired),
        "contact_prefilled": bool(form.initial.get("contact")),
    })


@login_required
def my_listings(request):
    all_listings = FoodListing.objects.filter(owner=request.user).order_by("-created_at")
    total_count = all_listings.count()
    given_count = all_listings.filter(given_at__isnull=False).count()

    # Tab chosen by the owner: ?status=active or ?status=given (anything else = all)
    status = request.GET.get("status", "")
    if status == "active":
        listings = all_listings.filter(given_at__isnull=True)
    elif status == "given":
        listings = all_listings.filter(given_at__isnull=False)
    else:
        status = ""
        listings = all_listings

    return render(request, "listings/my_listings.html", {
        "listings": listings,
        "status": status,
        # Counters always show totals, whatever tab is selected
        "total_count": total_count,
        "given_count": given_count,
        "active_count": total_count - given_count,
    })


@login_required
@require_POST
def listing_delete(request, pk):
    listing = get_object_or_404(FoodListing, pk=pk, owner=request.user)
    listing.delete()
    return redirect("listings:my")


@login_required
def listing_edit(request, pk):
    listing = get_object_or_404(FoodListing, pk=pk, owner=request.user)
    if request.method == "POST":
        form = FoodListingForm(request.POST, request.FILES, instance=listing)
        if form.is_valid():
            form.save()
            return redirect("listings:my")
    else:
        form = FoodListingForm(instance=listing)
    return render(
        request, "listings/listing_edit.html", {"form": form, "listing": listing}
    )


def redirect_to_my_listings(request):
    """Back to "My listings" on the tab the owner was on (sent by the form as `status`)."""
    url = reverse("listings:my")
    status = request.POST.get("status", "")
    if status in ("active", "given"):  # only known values; anything else = "All"
        url += f"?status={status}"
    return redirect(url)


@login_required
@require_POST
def listing_mark_given(request, pk):
    """Owner marks the food as given away: save the date, hide the listing from others."""
    listing = get_object_or_404(FoodListing, pk=pk, owner=request.user)
    if listing.given_at is None:  # pressing twice keeps the first date
        listing.given_at = timezone.now()
        listing.save(update_fields=["given_at"])
    return redirect_to_my_listings(request)


@login_required
@require_POST
def listing_unmark_given(request, pk):
    """Undo: the owner pressed "Given away" by mistake."""
    listing = get_object_or_404(FoodListing, pk=pk, owner=request.user)
    listing.given_at = None
    listing.save(update_fields=["given_at"])
    return redirect_to_my_listings(request)
