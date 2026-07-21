"""
swagger_contracts.py
--------------------
Generates dynamic OpenAPI 3.0 (Swagger) YAML specifications for Mikro ERP & OpenCart Web Services.
"""

import yaml

def generate_swagger_spec() -> str:
    spec = {
        "openapi": "3.0.3",
        "info": {
            "title": "Enterprise Migration & Integration API Contracts",
            "description": "API contracts for Mikro ERP Mock Services and OpenCart Relational Extractors.",
            "version": "1.0.0"
        },
        "servers": [
            {"url": "https://apidocs.mikro.com.tr/_mock/apis/v1", "description": "Mikro ERP Cloud Mock Endpoint"},
            {"url": "https://localhost:8080/api/v1", "description": "Local Migration Proxy Gateway"}
        ],
        "paths": {
            "/mikro/stok-senkronize": {
                "post": {
                    "summary": "Synchronize Stock & Price to Mikro ERP",
                    "description": "Requires Mikro Multi-Company Envelope with MD5 authentication.",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "required": ["Mikro", "Payload"],
                                    "properties": {
                                        "Mikro": {
                                            "type": "object",
                                            "required": ["ApiKey", "CalismaYili", "FirmaKodu", "KullaniciKodu", "Sifre"],
                                            "properties": {
                                                "ApiKey": {"type": "string"},
                                                "CalismaYili": {"type": "integer", "example": 2026},
                                                "FirmaKodu": {"type": "string", "example": "DEF_CORP_01"},
                                                "KullaniciKodu": {"type": "string", "example": "API_USR"},
                                                "Sifre": {"type": "string", "description": "MD5(plain_pass + date)"}
                                            }
                                        },
                                        "Payload": {
                                            "type": "object",
                                            "required": ["sto_kod", "sto_isim"],
                                            "properties": {
                                                "sto_kod": {"type": "string", "example": "SKU-PRO-01"},
                                                "sto_isim": {"type": "string", "example": "Smart Sports Watch v4"},
                                                "sto_fiyat": {"type": "number", "format": "float", "example": 199.99},
                                                "sto_eldeki_miktar": {"type": "number", "format": "float", "example": 45.0},
                                                "sto_aktif_fl": {"type": "boolean", "example": True}
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {
                            "description": "Stock successfully synchronized to Mikro ERP.",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "status": {"type": "string", "example": "SUCCESS"},
                                            "message": {"type": "string", "example": "STOKAR row inserted/updated."}
                                        }
                                    }
                                }
                            }
                        },
                        "400": {"description": "Type collision or envelope validation failure."}
                    }
                }
            },
            "/opencart/products/extract": {
                "get": {
                    "summary": "Extract normalized product catalogue",
                    "description": "Executes inner joins across oc_product, oc_product_description, etc.",
                    "responses": {
                        "200": {
                            "description": "List of normalized products",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "array",
                                        "items": {"type": "object"}
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    return yaml.dump(spec, sort_keys=False)

def export_swagger_to_file(filepath: str):
    yaml_content = generate_swagger_spec()
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(yaml_content)
    return filepath

if __name__ == "__main__":
    export_swagger_to_file("swagger-contracts.yaml")
    print("Swagger contracts successfully generated.")
