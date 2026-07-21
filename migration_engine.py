"""
migration_engine.py
-------------------
OpenCart SQL JOIN Simulation, Data Hygiene Filtering, Taxonomy Dictionary Mapping,
and Shopify 2.0 (2,000 Variants / Metafield Stacking Overflow) Transformation Engine.
"""

import json
import re
from typing import List, Dict, Any, Tuple

class OpenCartExtractorSimulator:
    """Simulates querying normalized relational tables in OpenCart."""
    @staticmethod
    def extract_raw_products() -> List[Dict[str, Any]]:
        return [
            {
                "product_id": 101,
                "model": "SKU-PRO-01",
                "price": 199.99,
                "quantity": 45,
                "status": 1,
                "name": "Smart Sports Watch v4",
                "description": "Premium multi-sport GPS smartwatch",
                "categories": ["Electronics", "Watches", "Smartwatches"],
                "options": [
                    {"name": "Color", "values": ["Black", "Silver", "Rose Gold"]},
                    {"name": "Strap Size", "values": ["Small", "Medium", "Large"]},
                    {"name": "Connectivity", "values": ["Bluetooth", "LTE"]}
                ],
                "specials": [{"customer_group_id": 1, "price": 179.99}]
            },
            {
                "product_id": 102,
                "model": "SKU-PRO-01",  # Duplicate SKU for hygiene testing
                "price": 199.99,
                "quantity": 10,
                "status": 1,
                "name": "Smart Sports Watch v4 (Duplicate Entry)",
                "description": "Duplicate test catalog item",
                "categories": ["Electronics"],
                "options": [],
                "specials": []
            },
            {
                "product_id": 103,
                "model": "TEST-REMOVE-ME", # Test item for hygiene testing
                "price": 0.0,
                "quantity": 0,
                "status": 0,
                "name": "QA Test Product - DO NOT MIGRATE",
                "description": "System test account remnant",
                "categories": ["Test Category"],
                "options": [],
                "specials": []
            },
            {
                "product_id": 104,
                "model": "SKU-MOD-JKT",
                "price": 349.50,
                "quantity": 120,
                "status": 1,
                "name": "Custom Modular Jacket Elite",
                "description": "All-weather outdoor jacket with customizable modular layers",
                "categories": ["Apparel", "Jackets", "Outdoor"],
                "options": [
                    {"name": "Size", "values": ["S", "M", "L", "XL", "XXL"]},
                    {"name": "Base Color", "values": ["Navy", "Olive", "Charcoal"]},
                    {"name": "Lining", "values": ["Fleece", "Down", "Synthetic"]},
                    {"name": "Hood Type", "values": ["Standard", "Fur Trim", "Tactical"]}, # Dimension 4
                    {"name": "Waterproof Rating", "values": ["10k", "20k"]} # Dimension 5
                ],
                "specials": []
            }
        ]

class DataHygieneFilter:
    """Filters duplicate products, test accounts, and orphaned catalog entries."""
    def sanitize(self, raw_products: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], Dict[str, int]]:
        sanitized = []
        seen_skus = set()
        stats = {"duplicates_removed": 0, "test_accounts_removed": 0, "valid_count": 0}

        for prod in raw_products:
            sku = prod.get("model", "").strip()
            name = prod.get("name", "").strip().lower()

            # Rule 1: Exclude test accounts / test titles
            if "test" in name or "remove" in sku.lower() or prod.get("price", 0) <= 0:
                stats["test_accounts_removed"] += 1
                continue

            # Rule 2: Deduplicate by SKU / Model Code
            if sku in seen_skus:
                stats["duplicates_removed"] += 1
                continue

            seen_skus.add(sku)
            sanitized.append(prod)

        stats["valid_count"] = len(sanitized)
        return sanitized, stats

class DataDictionaryTaxonomyMapper:
    """Maps OpenCart hierarchical category trees to Shopify flat Collections and Tags."""
    def map_taxonomy(self, category_tree: List[str]) -> Tuple[List[str], List[str]]:
        if not category_tree:
            return ["Uncategorized"], []

        # Primary collection comes from root
        primary_collection = category_tree[0]
        # Subcategories map directly to tags
        tags = [c for c in category_tree[1:]]

        return [primary_collection], tags

class ShopifyVariantTransformer:
    """
    Transforms OpenCart options into Shopify 2.0 (2,000 Variant limit).
    Handles >3 option dimension overflow via hybrid json_string Metafields.
    """
    def transform_product(self, product: Dict[str, Any]) -> Dict[str, Any]:
        options = product.get("options", [])
        option_count = len(options)

        # Calculate total variant combinations
        total_variants = 1
        for opt in options:
            total_variants *= len(opt.get("values", []))

        taxonomy_mapper = DataDictionaryTaxonomyMapper()
        collections, tags = taxonomy_mapper.map_taxonomy(product.get("categories", []))

        shopify_payload = {
            "title": product["name"],
            "body_html": product["description"],
            "vendor": "OpenCart Migration",
            "product_type": collections[0] if collections else "General",
            "tags": tags,
            "collections": collections,
            "variants_count": total_variants,
            "strategy": "DIRECT_GRAPHQL_2000_VARIANTS" if option_count <= 3 else "HYBRID_METAFIELD_OVERFLOW",
            "options": [],
            "variants": [],
            "metafields": []
        }

        if option_count <= 3:
            # Native GraphQL mapping for <= 3 option dimensions
            shopify_payload["options"] = [{"name": o["name"], "values": o["values"]} for o in options]
        else:
            # Native GraphQL mapping for first 3 dimensions
            shopify_payload["options"] = [{"name": o["name"], "values": o["values"]} for o in options[:3]]
            
            # Stack overflow dimensions (>3) into Shopify Metafield
            overflow_options = options[3:]
            shopify_payload["metafields"].append({
                "namespace": "custom_options",
                "key": "extended_options_overflow",
                "value": json.dumps(overflow_options),
                "type": "json_string",
                "description": "Overflow option dimensions (>3) stacked for Shopify 2.0 Metafield resolution"
            })

        return shopify_payload
