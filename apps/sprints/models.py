from django.core.exceptions import ValidationError
from django.db import models

from apps.core.models import BaseModel
from apps.projects.models import Project


class Sprint(BaseModel):
    class StatusChoices(models.TextChoices):
        PLANNED = "planned", "Planned"
        ACTIVE = "active", "Active"
        COMPLETED = "completed", "Completed"

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="sprints",
    )

    name = models.CharField(
        max_length=100,
    )

    goal = models.TextField(
        blank=True,
    )

    start_date = models.DateTimeField(
        null=True,
        blank=True,
    )

    end_date = models.DateTimeField(
        null=True,
        blank=True,
    )

    status = models.CharField(
        max_length=20,
        choices=StatusChoices.choices,
        default=StatusChoices.PLANNED,
    )

    class Meta:
        db_table = "sprints"
        ordering = ["-start_date"]
        constraints = [
            models.UniqueConstraint(
                fields=["project", "name"],
                name="unique_sprint_name_per_project",
            ),
        ]

    def clean(self):
        if (
            self.start_date is not None
            and self.end_date is not None
            and self.end_date <= self.start_date
        ):
            raise ValidationError(
                "تاریخ پایان Sprint باید بعد از تاریخ شروع باشد."
            )

    def __str__(self):
        return f"{self.project.name} - {self.name}"