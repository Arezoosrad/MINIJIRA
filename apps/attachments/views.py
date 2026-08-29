from django.shortcuts import render

# Create your views here.
from django.shortcuts import get_object_or_404

from rest_framework import status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.attachments.models import Attachment
from apps.attachments.serializers import AttachmentSerializer
from apps.projects.models import Task


class AttachmentListCreateView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def get_task(self, request, task_id):
        return (
            Task.objects
            .filter(
                pk=task_id,
                project__organization__members=request.user,
            )
            .first()
        )

    def get(self, request, task_id):
        task = self.get_task(request, task_id)

        if not task:
            return Response(
                {"detail": "Task not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        attachments = (
            Attachment.objects
            .filter(task=task)
            .select_related("uploaded_by", "task")
        )

        serializer = AttachmentSerializer(
            attachments,
            many=True,
            context={"request": request},
        )

        return Response(serializer.data)

    def post(self, request, task_id):
        task = self.get_task(request, task_id)

        if not task:
            return Response(
                {"detail": "Task not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = AttachmentSerializer(
            data={
                "task": task.id,
                "file": request.FILES.get("file"),
            },
            context={"request": request},
        )

        serializer.is_valid(raise_exception=True)

        attachment = serializer.save()

        return Response(
            AttachmentSerializer(
                attachment,
                context={"request": request},
            ).data,
            status=status.HTTP_201_CREATED,
        )


class AttachmentDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, request, pk):
        return (
            Attachment.objects
            .filter(
                pk=pk,
                task__project__organization__members=request.user,
            )
            .select_related("uploaded_by", "task")
            .first()
        )

    def get(self, request, pk):
        attachment = self.get_object(request, pk)

        if not attachment:
            return Response(
                {"detail": "Attachment not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = AttachmentSerializer(
            attachment,
            context={"request": request},
        )

        return Response(serializer.data)

    def delete(self, request, pk):
        attachment = self.get_object(request, pk)

        if not attachment:
            return Response(
                {"detail": "Attachment not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if attachment.uploaded_by != request.user:
            return Response(
                {
                    "detail": (
                        "Only the uploader can delete this attachment."
                    )
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        attachment.file.delete(save=False)
        attachment.delete()

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )