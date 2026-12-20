from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import ProfileForm, RegisterForm
from .models import Profile, SavedVacancy, Vacancy


def _profile_skills(user):
    if user.is_authenticated:
        profile, _ = Profile.objects.get_or_create(user=user)
        return profile.skills
    return ""


def vacancy_list(request):
    qs = Vacancy.objects.all()
    q = request.GET.get("q", "").strip()
    kind = request.GET.get("kind", "")
    skill = request.GET.get("skill", "").strip()
    only_novices = request.GET.get("novices") == "1"
    only_verified = request.GET.get("verified") == "1"

    if q:
        qs = qs.filter(
            Q(title__icontains=q) | Q(company__icontains=q) | Q(description__icontains=q)
        )
    if kind in (Vacancy.INTERNSHIP, Vacancy.ENTRY):
        qs = qs.filter(kind=kind)
    if skill:
        qs = qs.filter(skills__icontains=skill)
    if only_novices:
        qs = qs.filter(open_to_novices=True)
    if only_verified:
        qs = qs.filter(verified=True)

    my_skills = _profile_skills(request.user)
    saved_ids = set()
    if request.user.is_authenticated:
        saved_ids = set(
            SavedVacancy.objects.filter(user=request.user).values_list("vacancy_id", flat=True)
        )
    items = [
        {"v": v, "match": v.match_for(my_skills) if my_skills else None, "saved": v.id in saved_ids}
        for v in qs
    ]
    return render(
        request,
        "jobs/vacancy_list.html",
        {
            "items": items,
            "q": q,
            "kind": kind,
            "skill": skill,
            "novices": only_novices,
            "verified": only_verified,
            "kinds": Vacancy.KIND_CHOICES,
        },
    )


def vacancy_detail(request, pk):
    vacancy = get_object_or_404(Vacancy, pk=pk)
    my_skills = _profile_skills(request.user)
    saved = (
        request.user.is_authenticated
        and SavedVacancy.objects.filter(user=request.user, vacancy=vacancy).exists()
    )
    return render(
        request,
        "jobs/vacancy_detail.html",
        {"v": vacancy, "match": vacancy.match_for(my_skills) if my_skills else None, "saved": saved},
    )


@login_required
@require_POST
def toggle_save(request, pk):
    vacancy = get_object_or_404(Vacancy, pk=pk)
    obj, created = SavedVacancy.objects.get_or_create(user=request.user, vacancy=vacancy)
    if not created:
        obj.delete()
        messages.info(request, "Removed from saved vacancies.")
    else:
        messages.success(request, "Vacancy saved.")
    nxt = request.POST.get("next", "")
    if nxt and url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}):
        return redirect(nxt)
    return redirect("vacancy_detail", pk=pk)


@login_required
def saved_list(request):
    saved = SavedVacancy.objects.filter(user=request.user).select_related("vacancy")
    return render(request, "jobs/saved_list.html", {"saved": saved})


@login_required
def profile_edit(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile saved.")
            return redirect("profile")
    else:
        form = ProfileForm(instance=profile)
    return render(request, "jobs/profile.html", {"form": form})


def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.get_or_create(user=user)
            login(request, user)
            messages.success(request, "Welcome! Add your skills to see how well vacancies match.")
            return redirect("profile")
    else:
        form = RegisterForm()
    return render(request, "registration/register.html", {"form": form})
