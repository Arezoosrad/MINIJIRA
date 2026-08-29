from django.db import models

from apps.core.models import BaseModel
from apps.projects.models import Project


class Workflow(BaseModel):
    project = models.OneToOneField(
        Project,
        on_delete=models.CASCADE,
        related_name="workflow",
    )
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "workflows"
        ordering = ["name"]

    def __str__(self):
        return self.name


class WorkflowStatus(BaseModel):
    workflow = models.ForeignKey(
        Workflow,
        on_delete=models.CASCADE,
        related_name="statuses",
    )
    name = models.CharField(max_length=100)
    key = models.SlugField(max_length=50)
    position = models.PositiveIntegerField(default=0)
    color = models.CharField(
        max_length=7,
        default="#6366F1",
    )
    is_initial = models.BooleanField(default=False)
    is_final = models.BooleanField(default=False)

    class Meta:
        db_table = "workflow_statuses"
        ordering = ["position"]
        constraints = [
            models.UniqueConstraint(
                fields=["workflow", "key"],
                name="unique_workflow_status_key",
            ),
            models.UniqueConstraint(
                fields=["workflow", "position"],
                name="unique_workflow_status_position",
            ),
        ]

    def __str__(self):
        return f"{self.workflow.name} - {self.name}"


class WorkflowTransition(BaseModel):
    workflow = models.ForeignKey(
        Workflow,
        on_delete=models.CASCADE,
        related_name="transitions",
    )
    name = models.CharField(max_length=100)
    from_status = models.ForeignKey(
        WorkflowStatus,
        on_delete=models.CASCADE,
        related_name="outgoing_transitions",
    )
    to_status = models.ForeignKey(
        WorkflowStatus,
        on_delete=models.CASCADE,
        related_name="incoming_transitions",
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "workflow_transitions"
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "workflow",
                    "from_status",
                    "to_status",
                ],
                name="unique_workflow_transition",
            ),
        ]

    def __str__(self):
        return self.name