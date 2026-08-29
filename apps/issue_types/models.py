from django.db import models

from apps.core.models import BaseModel
from apps.organizations.models import Organization


class IssueType(BaseModel):
    class TypeChoices(models.TextChoices):
        TASK = "task", "Task"
        BUG = "bug", "Bug"
        STORY = "story", "Story"
        EPIC = "epic", "Epic"
        IMPROVEMENT = "improvement", "Improvement"

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="issue_types",
    )

    name = models.CharField(
        max_length=50,
    )

    description = models.TextField(
        blank=True,
    )

    type = models.CharField(
        max_length=20,
        choices=TypeChoices.choices,
        default=TypeChoices.TASK,
    )

    icon = models.CharField(
        max_length=50,
        blank=True,
    )

    color = models.CharField(
        max_length=7,
        default="#6366F1",
    )

    is_active = models.BooleanField(
        default=True,
    )

    class Meta:
        db_table = "issue_types"
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "name"],
                name="unique_issue_type_per_organization",
            ),
        ]

    def __str__(self):
        return f"{self.organization.name} - {self.name}"