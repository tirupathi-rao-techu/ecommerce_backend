from rest_framework import serializers
from .models import Hub, Manifest, Shipment, TrackingEvent


class HubSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hub
        fields = ("id", "name", "code", "city", "state", "hub_type")


class TrackingEventSerializer(serializers.ModelSerializer):
    hub_code = serializers.CharField(source="hub.code", read_only=True, default="")

    class Meta:
        model = TrackingEvent
        fields = ("id", "status", "description", "hub_code", "timestamp")


class ShipmentSerializer(serializers.ModelSerializer):
    sub_order_number = serializers.CharField(source="sub_order.sub_order_number", read_only=True)
    events = TrackingEventSerializer(many=True, read_only=True)

    class Meta:
        model = Shipment
        fields = ("id", "tracking_id", "sub_order_number", "status", "origin_hub", "destination_hub", "current_hub", "events", "created_at")


class ManifestSerializer(serializers.ModelSerializer):
    class Meta:
        model = Manifest
        fields = ("id", "manifest_code", "source_hub", "destination_hub", "shipments", "vehicle_number", "status", "dispatched_at", "received_at")
