from rest_framework import serializers

class UserSignupSerializer(serializers.Serializer):
    name = serializers.CharField()
    email = serializers.EmailField()
    password = serializers.CharField()
    role = serializers.ChoiceField(choices=['farmer', 'supplier'])
    location = serializers.CharField(required=False, allow_blank=True)
    phone = serializers.CharField(required=False, allow_blank=True)

class UserLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()

class ResourceSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    user_id = serializers.CharField(read_only=True)
    name = serializers.CharField()
    resource_type = serializers.CharField()
    quantity = serializers.FloatField()
    unit = serializers.CharField()
    location = serializers.CharField()
    price = serializers.FloatField(default=0.0)
    description = serializers.CharField(required=False, allow_blank=True)
    available = serializers.BooleanField(default=True, read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    seller_name = serializers.CharField(read_only=True)
    seller_role = serializers.CharField(read_only=True)
    seller_rating = serializers.FloatField(read_only=True)

class TransactionSerializer(serializers.Serializer):
    seller_id = serializers.CharField()
    resource_id = serializers.CharField()
    quantity = serializers.FloatField()
    total_price = serializers.FloatField()
    payment_method = serializers.CharField()

class RatingSerializer(serializers.Serializer):
    rated_user_id = serializers.CharField()
    transaction_id = serializers.CharField()
    rating = serializers.IntegerField(min_value=1, max_value=5)
    feedback = serializers.CharField(required=False, allow_blank=True)