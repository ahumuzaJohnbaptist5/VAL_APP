from rest_framework import serializers

from .models import FeatureSettings, NotificationSettings, StoreSettings, TeamMember


class StoreSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = StoreSettings
        fields = [
            'store_name',
            'contact_email',
            'contact_phone',
            'address',
            'currency',
            'about_text',
            'updated_at',
        ]
        read_only_fields = ['updated_at']

    def validate_store_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError('Store name is required.')
        return value

    def validate_currency(self, value):
        value = value.strip().upper()
        if not value:
            raise serializers.ValidationError('Currency is required.')
        return value


class NotificationSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationSettings
        fields = [
            'staff_email',
            'send_new_order_emails',
            'send_quote_emails',
            'default_quote_message',
            'updated_at',
        ]
        read_only_fields = ['updated_at']


class FeatureSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = FeatureSettings
        fields = [
            'cake_orders_enabled',
            'quotes_enabled',
            'wholesale_shop_enabled',
            'allow_customer_registration',
            'maintenance_mode',
            'updated_at',
        ]
        read_only_fields = ['updated_at']


class TeamMemberSerializer(serializers.ModelSerializer):
    image = serializers.ImageField(required=False, allow_null=True)

    class Meta:
        model = TeamMember
        fields = ['id', 'name', 'role', 'description', 'image', 'display_order', 'is_visible', 'updated_at']
        read_only_fields = ['id', 'updated_at']

    def validate_image(self, value):
        if value is not None:
            if value.size > 8 * 1024 * 1024:
                raise serializers.ValidationError('Image must be 8 MB or smaller.')
            if value.content_type not in ('image/jpeg', 'image/png', 'image/webp'):
                raise serializers.ValidationError('Use a JPG, PNG or WebP image.')
        return value

    def validate_role(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError('Role is required.')
        return value

    def validate_description(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError('Description is required.')
        return value
