"""Pydantic models for inbound support tickets."""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel


class ItemCategory(str, Enum):
    perishable = "perishable"
    apparel = "apparel"
    electronics = "electronics"
    hygiene = "hygiene"
    final_sale = "final_sale"
    general = "general"


class FulfillmentType(str, Enum):
    first_party = "first_party"
    marketplace = "marketplace"


class OrderStatus(str, Enum):
    placed = "placed"
    shipped = "shipped"
    delivered = "delivered"
    returned = "returned"


class OrderContext(BaseModel):
    order_id: str
    order_date: str  # ISO date string
    delivery_date: str | None = None
    item_category: ItemCategory
    fulfillment_type: FulfillmentType
    shipping_region: str  # e.g. "US-CA", "EU-DE"
    order_status: OrderStatus
    payment_method: str | None = None
    item_marked_final_sale: bool = False
    item_opened: bool = False


class SupportTicket(BaseModel):
    ticket_id: str
    ticket_text: str
    order_context: OrderContext
