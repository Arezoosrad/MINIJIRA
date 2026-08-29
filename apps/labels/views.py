from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.labels.models import Label
from apps.labels.serializers import LabelSerializer


class LabelListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        labels = Label.objects.filter(
            organization__members=request.user
        ).distinct()

        serializer = LabelSerializer(labels, many=True)

        return Response(serializer.data)

    def post(self, request):
        serializer = LabelSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        organization = serializer.validated_data["organization"]

        if not organization.members.filter(
            id=request.user.id
        ).exists():
            return Response(
                {
                    "detail": "You are not a member of this organization."
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        if organization.owner != request.user:
            return Response(
                {
                    "detail": "Only the organization owner can create labels."
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        label = serializer.save()

        return Response(
            LabelSerializer(label).data,
            status=status.HTTP_201_CREATED,
        )


class LabelDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, request, pk):
        return Label.objects.filter(
            pk=pk,
            organization__members=request.user,
        ).first()

    def get(self, request, pk):
        label = self.get_object(request, pk)

        if not label:
            return Response(
                {"detail": "Label not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(LabelSerializer(label).data)

    def patch(self, request, pk):
        label = self.get_object(request, pk)

        if not label:
            return Response(
                {"detail": "Label not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if label.organization.owner != request.user:
            return Response(
                {
                    "detail": "Only the organization owner can update labels."
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = LabelSerializer(
            label,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(serializer.data)

    def delete(self, request, pk):
        label = self.get_object(request, pk)

        if not label:
            return Response(
                {"detail": "Label not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if label.organization.owner != request.user:
            return Response(
                {
                    "detail": "Only the organization owner can delete labels."
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        label.delete()

        return Response(status=status.HTTP_204_NO_CONTENT)