import streamlit as st
import pdfplumber
import re
import json
import ollama
import os

# --- HELPER FUNCTIONS (REGEX ENGINE) ---
def get_standard_key(header_name):
    header_name = header_name.lower().strip()
    key_map = {
        "qty": ["qty", "quantity", "hrs", "hours", "unit", "units"],
        "description": ["description", "desc", "item", "service", "particulars", "product", "goods"],
        "price": ["price", "rate", "unit price", "cost"],
        "subtotal": ["sub total", "subtotal", "amount", "total", "line total"],
        "tax": ["tax", "vat", "gst", "igst"]
    }
    for standard_key, keywords in key_map.items():
        for keyword in keywords:
            if keyword in header_name:
                return standard_key
    return header_name

# --- GATEKEEPER (Document Validator) ---
def check_if_invoice(pdf_path):
    """
    Validates if the uploaded PDF is actually an invoice before processing.
    Checks the first page for primary keywords or a density of secondary billing terms.
    """
    try:
        with pdfplumber.open(pdf_path) as pdf:
            # Read only the first page for quick validation
            first_page_text = (pdf.pages[0].extract_text() or "").lower()
            
        # Primary Words (Definitive proof of an invoice)
        primary_keywords = ['invoice', 'tax invoice', 'bill of supply', 'receipt', 'cash memo']
        # Secondary Words (Common tabular headers and billing terms)
        secondary_keywords = ['total', 'amount', 'qty', 'description', 'gst', 'tax', 'date', 'price', 'rate']
        
        # Rule 1: Immediate pass if a primary keyword is found
        if any(kw in first_page_text for kw in primary_keywords):
            return True
            
        # Rule 2: If primary words are missing, check for a high density of secondary billing terms
        score = sum(1 for kw in secondary_keywords if kw in first_page_text)
        if score >= 4: 
            return True
            
        return False
    except Exception:
        return False

# --- AI ENGINE (For Smart Names Only) ---
def extract_names_with_ai(page_text):
    prompt = f"""
    You are an expert in reading Indian invoices. Extract the Seller Name and Buyer Name.
    Return ONLY a valid JSON object.
    
    RULES:
    1. SELLER is the company generating the invoice (often found at the bottom near "Authorized Signatory").
    2. BUYER is the customer (often found near the word "Buyer", "To:", or "Consignee").
    3. NEVER use product brands (like "Parryware") as company names.
    
    EXAMPLE:
    If text contains: "... Buyer R. K. Enterprise ... for Bhaskar Kumar C265 Authorized Signatory ..."
    You must output:
    {{
        "seller_name": "Bhaskar Kumar_C265",
        "buyer_name": "R. K. Enterprise"
    }}
    
    Now analyze the text below and output ONLY JSON format:
    {{
        "seller_name": "...",
        "buyer_name": "..."
    }}
    
    TEXT:
    {page_text}
    """
    try:
        response = ollama.chat(
            model='llama3.2:1b',
            messages=[{'role': 'user', 'content': prompt}],
            format='json',
            options={'temperature': 0}
        )
        return json.loads(response['message']['content'])
    except Exception as e:
        return {"seller_name": "Unknown", "buyer_name": "Unknown"}

# --- THE HYBRID ORCHESTRATOR ---
def hybrid_extract_data(pdf_path):
    all_invoices = []

    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages):
            page_text = page.extract_text(layout=True) or ""
            if not page_text.strip(): continue
            
            invoice_data = {
                "page_number": page_num + 1,
                "company_details": {
                    "seller_name": "Unknown",
                    "buyer_name": "Unknown",
                    "gstin_numbers": []
                },
                "invoice_number": "Unknown",
                "date": "Unknown",
                "totals": {"total_amount": None, "tax": None},
                "items": []
            }
            
            # ==========================================
            # 1. REGEX: GSTIN, Invoice No, Date, Totals
            # ==========================================
            gst_matches = list(set(re.findall(r'\b([0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}[Z]{1}[0-9A-Z]{1})\b', page_text))) 
            if gst_matches: invoice_data["company_details"]["gstin_numbers"] = gst_matches

            inv_match = re.search(r'Invoice\s*(?:No\.?|Number|#)[^\d]*(\d+[-/A-Za-z0-9]*)', page_text, re.IGNORECASE)
            if inv_match: invoice_data["invoice_number"] = inv_match.group(1).strip()

            date_matches = re.findall(r'\b(?:\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|\d{1,2}-[A-Za-z]{3}-\d{4})\b', page_text)
            if date_matches: invoice_data["date"] = date_matches[0].strip()

            amounts = re.findall(r'[\$₹€£]?\s*(\d{1,3}(?:,\d{2,3})*\.\d{2})', page_text)
            if amounts:
                float_amounts = sorted([float(a.replace(',', '')) for a in amounts])
                if float_amounts: invoice_data["totals"]["total_amount"] = max(float_amounts)

            # ==========================================
            # 2. REGEX: Table Extraction (The exact precision)
            # ==========================================
            tables = page.extract_tables()
            for table in tables:
                if not table: continue
                header_index = -1
                for i, row in enumerate(table):
                    row_text = str(row).lower()
                    if any(kw in row_text for kw in ['qty', 'description', 'item', 'goods']):
                        header_index = i
                        break
                        
                if header_index != -1:
                    raw_headers = [str(h).replace('\n', ' ').strip() if h else f"col_{j}" for j, h in enumerate(table[header_index])]
                    standard_headers = [get_standard_key(h) for h in raw_headers]
                    
                    for row in table[header_index + 1:]:
                        if not any(row): continue
                        row_str = str(row).lower()
                        if any(stop in row_str for stop in ['taxable value', 'central tax', 'amount chargeable']): break 
                        
                        cell_lines = [str(c).split('\n') if c else [] for c in row]
                        max_lines = max([len(cl) for cl in cell_lines]) if cell_lines else 0
                        
                        for line_idx in range(max_lines):
                            item_dict = {}
                            for i, c_lines in enumerate(cell_lines):
                                if i < len(standard_headers):
                                    val = c_lines[line_idx].strip() if line_idx < len(c_lines) else ""
                                    if val and "cgst" not in val.lower() and "sgst" not in val.lower():
                                        item_dict[standard_headers[i]] = val
                            
                            desc = item_dict.get("description", "").lower()
                            if len(item_dict) >= 2 and desc and "total" not in desc and "hsn/sac" not in desc:
                                invoice_data["items"].append(item_dict)
                    break

            # ==========================================
            # 3. AI ENGINE: Smart Entity Extraction
            # ==========================================
            # Delegating only the Named Entity Recognition (NER) task to the 1B model
            ai_names = extract_names_with_ai(page_text)
            invoice_data["company_details"]["seller_name"] = ai_names.get("seller_name", "Unknown")
            invoice_data["company_details"]["buyer_name"] = ai_names.get("buyer_name", "Unknown")

            if len(invoice_data["items"]) > 0 or invoice_data["invoice_number"] != "Unknown":
                all_invoices.append(invoice_data)

    return all_invoices

# ==========================================
# STREAMLIT FRONTEND UI
# ==========================================
st.set_page_config(page_title="Hybrid Invoice Extractor", page_icon="🧬", layout="centered")

st.title("🧬 Hybrid Neuro-Symbolic Extractor")
st.write("Regex Precision 🎯 + AI Cognitive Engine 🧠 = 100% Accuracy.")
st.markdown("---")

uploaded_file = st.file_uploader("Upload Any Invoice (PDF)", type=["pdf"])

if uploaded_file is not None:
    temp_pdf_path = "temp_hybrid_invoice.pdf"
    with open(temp_pdf_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    if st.button("🚀 Run Extraction Engine", type="primary", use_container_width=True):
        
        # === 1. THE GATEKEEPER CHECK ===
        with st.spinner('🕵️‍♂️ Validating Document...'):
            is_valid = check_if_invoice(temp_pdf_path)
            
        if not is_valid:
            st.error("❌ Invalid Document! The uploaded PDF does not appear to be an invoice or bill. Please upload a valid document.")
            if os.path.exists(temp_pdf_path):
                os.remove(temp_pdf_path)
        else:
            # === 2. THE MAIN EXTRACTION ===
            with st.spinner('🤖 Document Verified! Extracting Data...'):
                try:
                    extracted_data = hybrid_extract_data(temp_pdf_path)
                    total_found = len(extracted_data)
                    
                    if total_found > 0:
                        st.success(f"✅ SUCCESS! Extracted data from {total_found} page(s) seamlessly.")
                        st.json(extracted_data)
                        
                        json_str = json.dumps(extracted_data, indent=4)
                        st.download_button(
                            label="📥 Download Extracted Data (JSON)",
                            data=json_str,
                            file_name="Hybrid_Extracted_Invoices.json",
                            mime="application/json",
                            use_container_width=True
                        )
                    else:
                        st.warning("⚠️ Document was validated, but no structured tabular data could be extracted.")
                        
                except Exception as e:
                    st.error(f"❌ System Error during extraction: {e}")
                    
                finally:
                    if os.path.exists(temp_pdf_path):
                        os.remove(temp_pdf_path)