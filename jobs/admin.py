from django.contrib import admin

from .models import Profile, SavedVacancy, Vacancy


@admin.register(Vacancy)
class VacancyAdmin(admin.ModelAdmin):
    list_display = ("title", "company", "kind", "posted_date", "deadline", "verified", "is_demo")
    list_filter = ("kind", "verified", "open_to_novices", "is_demo")
    search_fields = ("title", "company", "skills")
    actions = ["mark_verified"]

    @admin.action(description="Mark selected vacancies as verified")
    def mark_verified(self, request, queryset):
        queryset.update(verified=True)


admin.site.register(Profile)
admin.site.register(SavedVacancy)
