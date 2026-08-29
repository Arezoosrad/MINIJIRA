from django.db.models import Count, Q
from django.utils import timezone

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.projects.models import Project, Task, Comment
from apps.projects.serializers import (
    ProjectSerializer,
    TaskSerializer,
    CommentSerializer,
    ProjectStatSerializer,
)


class ProjectListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        projects = (
            Project.objects
            .filter(organization__members=request.user)
            .select_related("organization", "owner")
            .prefetch_related("members")
            .annotate(tasks_count=Count("tasks", distinct=True))
            .distinct()
        )

        serializer = ProjectSerializer(
            projects,
            many=True,
            context={"request": request},
        )

        return Response(serializer.data)

    def post(self, request):
        serializer = ProjectSerializer(
            data=request.data,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)

        project = serializer.save()

        return Response(
            ProjectSerializer(
                project,
                context={"request": request},
            ).data,
            status=status.HTTP_201_CREATED,
        )


class ProjectDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, request, slug):
        return (
            Project.objects
            .filter(
                slug=slug,
                organization__members=request.user,
            )
            .select_related("organization", "owner")
            .prefetch_related("members")
            .first()
        )

    def get(self, request, slug):
        project = self.get_object(request, slug)

        if not project:
            return Response(
                {"detail": "Project not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(
            ProjectSerializer(
                project,
                context={"request": request},
            ).data
        )

    def patch(self, request, slug):
        project = self.get_object(request, slug)

        if not project:
            return Response(
                {"detail": "Project not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if project.owner != request.user:
            return Response(
                {"detail": "Only the project owner can update the project."},
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = ProjectSerializer(
            project,
            data=request.data,
            partial=True,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        project = serializer.save()

        return Response(
            ProjectSerializer(
                project,
                context={"request": request},
            ).data
        )

    def delete(self, request, slug):
        project = self.get_object(request, slug)

        if not project:
            return Response(
                {"detail": "Project not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if project.owner != request.user:
            return Response(
                {"detail": "Only the project owner can delete the project."},
                status=status.HTTP_403_FORBIDDEN,
            )

        project.delete()

        return Response(status=status.HTTP_204_NO_CONTENT)


class TaskListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        tasks = (
            Task.objects
            .filter(project__organization__members=request.user)
            .select_related("project", "assignee", "reporter","issue_type","sprint","status","status__workflow")
            .prefetch_related("labels")
            .distinct()
        )

        project = request.query_params.get("project")
        priority = request.query_params.get("priority")
        is_done = request.query_params.get("is_done")
        assignee = request.query_params.get("assignee")
        issue_type = request.query_params.get("issue_type")
        sprint = request.query_params.get("sprint")
        status = request.query_params.get("status")

        if issue_type:
            tasks = tasks.filter(
        issue_type_id=issue_type
            )

        if sprint:
            tasks = tasks.filter(
        sprint_id=sprint
            )

        if status:
            tasks = tasks.filter(
        status_id=status
            )

        if project:
            tasks = tasks.filter(project_id=project)

        if priority:
            tasks = tasks.filter(priority=priority)

        if is_done is not None:
            tasks = tasks.filter(
                is_done=is_done.lower() == "true"
            )

        if assignee:
            tasks = tasks.filter(assignee_id=assignee)

        serializer = TaskSerializer(
            tasks,
            many=True,
            context={"request": request},
        )

        return Response(serializer.data)

    def post(self, request):
        serializer = TaskSerializer(
            data=request.data,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)

        task = serializer.save()

        return Response(
            TaskSerializer(
                task,
                context={"request": request},
            ).data,
            status=status.HTTP_201_CREATED,
        )
        


class TaskDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, request, pk):
        return (
            Task.objects
            .filter(
                pk=pk,
                project__organization__members=request.user,
            )
            .select_related("project", "assignee", "reporter","issue_type","sprint","status","status__workflow")
            .prefetch_related("labels")
            .first()
        )

    def get(self, request, pk):
        task = self.get_object(request, pk)

        if not task:
            return Response(
                {"detail": "Task not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(
            TaskSerializer(
                task,
                context={"request": request},
            ).data
        )

    def patch(self, request, pk):
        task = self.get_object(request, pk)

        if not task:
            return Response(
                {"detail": "Task not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = TaskSerializer(
            task,
            data=request.data,
            partial=True,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        task = serializer.save()

        return Response(
            TaskSerializer(
                task,
                context={"request": request},
            ).data
        )

    def delete(self, request, pk):
        task = self.get_object(request, pk)

        if not task:
            return Response(
                {"detail": "Task not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        task.delete()

        return Response(status=status.HTTP_204_NO_CONTENT)


class CommentListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, task_id):
        comments = (
            Comment.objects
            .filter(
                task_id=task_id,
                task__project__organization__members=request.user,
            )
            .select_related("author", "task")
            .order_by("-created_at")
        )

        serializer = CommentSerializer(
            comments,
            many=True,
            context={"request": request},
        )

        return Response(serializer.data)

    def post(self, request, task_id):
        task = (
            Task.objects
            .filter(
                pk=task_id,
                project__organization__members=request.user,
            )
            .first()
        )

        if not task:
            return Response(
                {"detail": "Task not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = CommentSerializer(
            data={
                **request.data,
                "task": task.id,
            },
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        comment = serializer.save()

        return Response(
            CommentSerializer(
                comment,
                context={"request": request},
            ).data,
            status=status.HTTP_201_CREATED,
        )


class CommentDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, request, pk):
        return (
            Comment.objects
            .filter(
                pk=pk,
                task__project__organization__members=request.user,
            )
            .select_related("author", "task")
            .first()
        )

    def patch(self, request, pk):
        comment = self.get_object(request, pk)

        if not comment:
            return Response(
                {"detail": "Comment not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if comment.author != request.user:
            return Response(
                {"detail": "Only the author can edit this comment."},
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = CommentSerializer(
            comment,
            data=request.data,
            partial=True,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        comment = serializer.save()

        return Response(
            CommentSerializer(
                comment,
                context={"request": request},
        ).data
        )
    def delete(self, request, pk):
        comment = self.get_object(request, pk)

        if not comment:
            return Response(
                {"detail": "Comment not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if comment.author != request.user:
            return Response(
                {"detail": "Only the author can delete this comment."},
                status=status.HTTP_403_FORBIDDEN,
            )

        comment.delete()

        return Response(status=status.HTTP_204_NO_CONTENT)


class ProjectStatsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, slug):
        project = (
            Project.objects
            .filter(
                slug=slug,
                organization__members=request.user,
            )
            .first()
        )

        if not project:
            return Response(
                {"detail": "Project not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        total_tasks = project.tasks.count()
        completed_tasks = project.tasks.filter(is_done=True).count()

        overdue_tasks = project.tasks.filter(
            due_date__lt=timezone.now(),
            is_done=False,
        ).count()

        members_count = project.members.count()

        completed_percentage = (
            (completed_tasks / total_tasks) * 100
            if total_tasks
            else 0
        )

        data = {
            "project_id": project.id,
            "project_name": project.name,
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "completed_percentage": round(
                completed_percentage,
                2,
            ),
            "overdue_tasks": overdue_tasks,
            "members_count": members_count,
        }

        return Response(
            ProjectStatSerializer(data).data
        )