from django.db import models

# Create your models here.
from django.db import models

from apps.core.models import BaseModel
from apps.organizations.models import Organization


class Label(BaseModel):
    name = models.CharField(max_length=50)
    color = models.CharField(max_length=7, default="#6366F1")
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="labels",
    )

    class Meta:
        db_table = "labels"
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "name"],
                name="unique_label_per_organization",
            ),
        ]

    def __str__(self):
        return self.name