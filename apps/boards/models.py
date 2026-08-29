from django.db import models

from apps.core.models import BaseModel
from apps.projects.models import Project


class Board(BaseModel):
    project = models.OneToOneField(
        Project,
        on_delete=models.CASCADE,
        related_name="board",
    )
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    class Meta:
        db_table = "boards"
        ordering = ["name"]

    def __str__(self):
        return self.name


class BoardColumn(BaseModel):
    board = models.ForeignKey(
        Board,
        on_delete=models.CASCADE,
        related_name="columns",
    )

    name = models.CharField(
        max_length=100
    )

    position = models.PositiveIntegerField(
        default=0
    )

    status = models.ForeignKey(
        "workflows.WorkflowStatus",
        on_delete=models.PROTECT,
        related_name="board_columns",
        null=True,
        blank=True,
    )

    class Meta:
        db_table = "board_columns"
        ordering = ["position"]

        constraints = [
            models.UniqueConstraint(
                fields=["board", "name"],
                name="unique_column_name_per_board",
            ),
        ]

    def __str__(self):
        return f"{self.board.name} - {self.name}"