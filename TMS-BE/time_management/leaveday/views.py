from rest_framework.viewsets import ModelViewSet
from ..models import LeaveDay, Employee, Hierarchy, User

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from datetime import datetime
from time_management.hierarchy.serializers import get_emp_under_manager
from time_management.leaveday.serializers import LeaveDaySerializer


@api_view(["GET", "POST", "PUT", "PATCH", "DELETE"])
def leave_day_api(request, id=None, employee_id=None):
    if request.method == "GET":
        if id:
            try:
                obj = LeaveDay.objects.get(id=id)
                serializer = LeaveDaySerializer(obj)
                return Response(serializer.data, status=status.HTTP_200_OK)
            except LeaveDay.DoesNotExist:
                return Response(
                    {"error": "Leave record not found"},
                    status=status.HTTP_404_NOT_FOUND,
                )
        elif employee_id:
            try:
                obj = LeaveDay.objects.filter(employee=employee_id)
                serializer = LeaveDaySerializer(obj, many=True)
                return Response(serializer.data, status=status.HTTP_200_OK)
            except LeaveDay.DoesNotExist:
                return Response(
                    {"error": "Employee Leave record not found"},
                    status=status.HTTP_404_NOT_FOUND,
                )
        else:
            objs = LeaveDay.objects.all()
            serializer = LeaveDaySerializer(objs, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

    if request.method == "POST":
        serializer = LeaveDaySerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {"message": "Leave request submitted", "data": serializer.data},
                status=status.HTTP_201_CREATED,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method in ["PUT", "PATCH"]:
        if not id:
            return Response(
                {"error": "Leave record ID is required for update"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            obj = LeaveDay.objects.get(id=id)
        except LeaveDay.DoesNotExist:
            return Response(
                {"error": "Leave record not found"}, status=status.HTTP_404_NOT_FOUND
            )

        status_update = request.data.get("status")
        if status_update and status_update not in ["pending", "approved", "rejected"]:
            return Response(
                {"error": "Invalid status value"}, status=status.HTTP_400_BAD_REQUEST
            )

        serializer = LeaveDaySerializer(
            obj, data=request.data, partial=(request.method == "PATCH")
        )
        if serializer.is_valid():
            serializer.save()
            return Response(
                {"message": "Leave request updated", "data": serializer.data},
                status=status.HTTP_200_OK,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method == "DELETE":
        if not id:
            return Response(
                {"error": "Leave record ID is required for DELETE"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            obj = LeaveDay.objects.get(id=id)
            obj.delete()
            return Response(
                {"message": "Leave request deleted"}, status=status.HTTP_204_NO_CONTENT
            )
        except LeaveDay.DoesNotExist:
            return Response(
                {"error": "Leave record not found"}, status=status.HTTP_404_NOT_FOUND
            )
