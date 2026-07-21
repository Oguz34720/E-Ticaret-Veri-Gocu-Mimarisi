"""
app.py
------
Streamlit Interactive Control Center for Enterprise Schema Migration & Integration PoC.
Run locally via: streamlit run app.py
"""

import streamlit as st
import json
import os
import time
from migration_engine import OpenCartExtractorSimulator, DataHygieneFilter, ShopifyVariantTransformer
from cdc_engine import CDCListener, RollbackManager
from enterprise_middleware import MikroEnvelopeWrapper, TypeSafetyValidator, ShopifyCostPointsLimiter, PaymentGatewaySecurity
from swagger_contracts import generate_swagger_spec

st.set_page_config(
    page_title="Enterprise Migration & Integration Control Center",
    page_icon="⚡",
    layout="wide"
)

st.title("⚡ Enterprise Schema Migration & System Integration Control Center")
st.caption("Offline PoC Dashboard | OpenCart -> Shopify 2.0 / Mikro ERP / Sanal POS Integration Engine")

tabs = st.tabs([
    "1. Migration & Hygiene",
    "2. Shopify 2.000 Variants",
    "3. Zero-Downtime & CDC",
    "4. Mikro ERP Envelope",
    "5. Type Safety & Rate Limiter",
    "6. Payment Gateway HMAC",
    "7. Swagger Contracts"
])

# TAB 1: Migration & Hygiene
with tabs[0]:
    st.header("OpenCart SQL Extraction & Data Hygiene Filter")
    st.markdown("Simulates extracting relational OpenCart tables (`oc_product`, `oc_product_description`, `oc_product_to_category`, etc.) and applying data hygiene rules.")
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Raw Extracted Relational SQL Records")
        raw = OpenCartExtractorSimulator.extract_raw_products()
        st.json(raw)
        
    with col2:
        st.subheader("Post-Hygiene Filtered Records")
        hygiene = DataHygieneFilter()
        clean, stats = hygiene.sanitize(raw)
        st.json(clean)
        st.success(f"Deduplicated SKUs: {stats['duplicates_removed']} | Removed Test Accounts: {stats['test_accounts_removed']} | Valid Products: {stats['valid_count']}")

# TAB 2: Shopify Variants
with tabs[1]:
    st.header("Shopify 2,000 Variant & Metafield Stacking Transformer")
    st.markdown("Direct GraphQL 2.000 variant mapping for <= 3 dimensions; Hybrid json_string Metafield stacking for >3 dimensions.")
    
    transformer = ShopifyVariantTransformer()
    raw = OpenCartExtractorSimulator.extract_raw_products()
    clean, _ = DataHygieneFilter().sanitize(raw)
    
    selected_prod = st.selectbox("Select Product to Transform", [p["name"] for p in clean])
    prod_obj = next(p for p in clean if p["name"] == selected_prod)
    
    transformed = transformer.transform_product(prod_obj)
    
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("OpenCart Product Source")
        st.json(prod_obj)
    with c2:
        st.subheader("Generated Shopify GraphQL Payload")
        st.json(transformed)
        if transformed["strategy"] == "HYBRID_METAFIELD_OVERFLOW":
            st.warning("⚠️ Dimension count > 3! Overflow options stacked into Shopify `custom_options.extended_options_overflow` Metafield.")

# TAB 3: CDC & Rollback
with tabs[2]:
    st.header("Zero-Downtime Migration & CDC Delta Replication")
    
    st.subheader("CDC Log Replicator")
    cdc = CDCListener()
    cdc.push_change("UPDATE", "oc_product", 101, {"price": "189.99"})
    cdc.push_change("INSERT", "oc_product", 104, {"name": "New Product", "price": "79.99"})
    
    logs = cdc.process_stream()
    for l in logs:
        st.info(l)

    st.divider()
    st.subheader("Atomic State Checkpoints & Rollback")
    rb = RollbackManager(initial_state=[39, 40])
    st.write(f"Initial Target DB State: `{rb.current_state}`")
    
    if st.button("Simulate Failed Batch Load (Triggers Atomic Rollback)"):
        ok, msg = rb.execute_batch_load([{"id": 104}, {"id": 105, "corrupted": True}])
        st.error(msg)
        st.write(f"Target DB State after Rollback: `{rb.current_state}` (Atomic checkpoint preserved!)")

# TAB 4: Mikro Envelope
with tabs[3]:
    st.header("Mikro ERP Multi-Company JSON Envelope")
    st.markdown("Direct SQL write to Mikro DB is strictly prohibited. Requests are wrapped into mandatory JSON envelopes with dynamic MD5 transient credentials.")
    
    company_code = st.text_input("Company Code (FirmaKodu)", "DEF_CORP_01")
    wrapper = MikroEnvelopeWrapper()
    sample_p = {"sto_kod": "SKU-PRO-01", "sto_isim": "Smart Sports Watch v4", "sto_fiyat": 199.99}
    
    env = wrapper.wrap_request(sample_p, company_code=company_code)
    st.code(json.dumps(env, indent=2), language="json")

# TAB 5: Type Safety & Rate Limiter
with tabs[4]:
    st.header("Type Safety Queue & Shopify Cost Points Rate Limiter")
    
    st.subheader("1. Type Safety Queue Validator")
    val = TypeSafetyValidator()
    
    test_json = st.text_area("ERP Payload JSON", json.dumps({"sto_kod": "SKU-PRO-01", "sto_eldeki_miktar": "ONE_HUNDRED", "sto_aktif_fl": True}, indent=2))
    try:
        parsed_p = json.loads(test_json)
        is_ok, errs = val.validate_payload(parsed_p)
        if is_ok:
            st.success("✅ Payload Type Validation Passed!")
        else:
            st.error("❌ Payload Type Collision Detected!")
            for e in errs:
                st.write(f"- {e}")
    except Exception as ex:
        st.error(f"Invalid JSON: {ex}")
        
    st.divider()
    st.subheader("2. Shopify GraphQL Complexity Cost Leaky-Bucket Rate Limiter")
    limiter = ShopifyCostPointsLimiter(max_capacity=1000.0, restore_rate=50.0)
    
    cost_input = st.number_input("Request Query Complexity Cost Points", min_value=10, max_value=2000, value=600)
    if st.button("Submit GraphQL Query"):
        ok, msg, wait_t = limiter.request_cost(cost_input)
        if ok:
            st.success(msg)
        else:
            st.warning(msg)

# TAB 6: Payment Security
with tabs[5]:
    st.header("PayTR HMAC-SHA256 & iyzico Trailing Zero Simplifier")
    
    st.subheader("PayTR Callback Verification")
    m_oid = st.text_input("Merchant OID", "ORDER-88219")
    m_salt = st.text_input("Merchant Salt", "SALT_123")
    m_key = st.text_input("Merchant Key", "KEY_SEC_999")
    amount = st.text_input("Total Amount", "199.99")
    
    token = PaymentGatewaySecurity.generate_paytr_hmac(m_oid, m_salt, "success", amount, m_key)
    st.code(f"Calculated HMAC Hash: {token}")
    
    tamp_input = st.text_input("Received Callback Hash", token)
    is_valid, resp = PaymentGatewaySecurity.verify_paytr_callback({"merchant_oid": m_oid, "status": "success", "total_amount": amount, "hash": tamp_input}, m_salt, m_key)
    if is_valid:
        st.success(f"HMAC Match! Server Response: '{resp}'")
    else:
        st.error(f"Signature Mismatch! Server Response: '{resp}'")

    st.divider()
    st.subheader("iyzico Trailing Zero Simplifier")
    price_input = st.text_input("Enter Price String", "10.50")
    simplified = PaymentGatewaySecurity.simplify_iyzico_trailing_zeros(price_input)
    st.info(f"Original: '{price_input}' -> Simplified for Signature: '{simplified}'")

# TAB 7: Swagger Contracts
with tabs[6]:
    st.header("Swagger / OpenAPI 3.0 Specifications")
    swagger_yaml = generate_swagger_spec()
    st.code(swagger_yaml, language="yaml")
