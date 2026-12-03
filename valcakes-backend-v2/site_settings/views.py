from rest_framework import status
from django.db import transaction
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.shortcuts import get_object_or_404

from core.permissions import IsAdmin
from .models import FeatureSettings, NotificationSettings, StoreSettings, TeamMember
from .serializers import (
    FeatureSettingsSerializer,
    NotificationSettingsSerializer,
    StoreSettingsSerializer,
    TeamMemberSerializer,
)


def settings_bundle():
    """Return every editable settings section in one payload."""
    return {
        'store': StoreSettingsSerializer(StoreSettings.load()).data,
        'notifications': NotificationSettingsSerializer(NotificationSettings.load()).data,
        'features': FeatureSettingsSerializer(FeatureSettings.load()).data,
    }


class SettingsView(APIView):
    """Admin-only entry point for reading and updating dashboard settings."""

    permission_classes = [IsAdmin]

    def get(self, request):
        return Response(settings_bundle())

    def patch(self, request):
        if not isinstance(request.data, dict):
            return Response(
                {'detail': 'Expected an object containing settings sections.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        allowed_sections = {'store', 'notifications', 'features'}
        unknown = set(request.data.keys()) - allowed_sections
        if unknown:
            return Response(
                {'detail': f'Unknown settings section(s): {", ".join(sorted(unknown))}.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not request.data:
            return Response(
                {'detail': 'No settings were provided.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        section_config = {
            'store': (StoreSettings, StoreSettingsSerializer),
            'notifications': (NotificationSettings, NotificationSettingsSerializer),
            'features': (FeatureSettings, FeatureSettingsSerializer),
        }

        serializers = []
        for section, data in request.data.items():
            model, serializer_class = section_config[section]
            if not isinstance(data, dict):
                return Response(
                    {section: ['Expected an object.']},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            serializer = serializer_class(model.load(), data=data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializers.append(serializer)
        with transaction.atomic():
            for serializer in serializers:
                serializer.save()

        return Response(settings_bundle())


class PublicSettingsView(APIView):
    """Read-only settings the public storefront is allowed to know about."""

    permission_classes = []

    def get(self, request):
        store = StoreSettings.load()
        features = FeatureSettings.load()
        return Response({
            'store': {
                'store_name': store.store_name,
                'contact_email': store.contact_email,
                'contact_phone': store.contact_phone,
                'address': store.address,
                'currency': store.currency,
                'about_text': store.about_text,
            },
            'features': {
                'cake_orders_enabled': features.cake_orders_enabled,
                'quotes_enabled': features.quotes_enabled,
                'wholesale_shop_enabled': features.wholesale_shop_enabled,
                'allow_customer_registration': features.allow_customer_registration,
                'maintenance_mode': features.maintenance_mode,
            },
        })


class PublicTeamView(APIView):
    """Public profiles shown on About Us; no user information beyond these cards."""
    permission_classes = []

    def get(self, request):
        profiles = TeamMember.objects.filter(is_visible=True)
        return Response(TeamMemberSerializer(profiles, many=True, context={'request': request}).data)


class AdminTeamView(APIView):
    """Manage team profiles without giving unauthenticated users write access."""
    permission_classes = [IsAdmin]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get(self, request):
        profiles = TeamMember.objects.all()
        return Response(TeamMemberSerializer(profiles, many=True, context={'request': request}).data)

    def post(self, request):
        serializer = TeamMemberSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        profile = serializer.save()
        return Response(TeamMemberSerializer(profile, context={'request': request}).data, status=status.HTTP_201_CREATED)


class AdminTeamDetailView(APIView):
    permission_classes = [IsAdmin]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def patch(self, request, pk):
        profile = get_object_or_404(TeamMember, pk=pk)
        serializer = TeamMemberSerializer(profile, data=request.data, partial=True, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, pk):
        profile = get_object_or_404(TeamMember, pk=pk)
        profile.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
