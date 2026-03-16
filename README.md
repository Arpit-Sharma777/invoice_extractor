# 🧬 Hybrid Neuro-Symbolic Invoice Extractor

A hybrid AI-powered invoice extraction system that combines regex-based pattern matching with Ollama's LLM (llama3.2:1b) for intelligent data extraction from PDF invoices.

## Features

✅ **Hybrid Extraction** - Combines deterministic regex extraction with AI-based entity detection  
✅ **Invoice Gatekeeper** - Validates whether an uploaded PDF is likely an invoice before processing  
✅ **Multi-Page Support** - Processes invoices page by page  
✅ **Smart Name Recognition** - Uses AI to identify seller and buyer names from context  
✅ **Table Extraction** - Detects and extracts line items (qty, description, price, subtotal, tax when present)  
✅ **GST Detection** - Extracts GSTIN numbers using regex patterns  
✅ **Invoice Details** - Captures invoice number, date, and highest detected amount as total  
✅ **JSON Export** - Downloads extracted data in structured JSON format  

## Prerequisites

Before running this application, you need to:

1. **Download Ollama** from [https://ollama.ai](https://ollama.ai)
2. **Download the llama3.2:1b Model** using PowerShell:
   ```powershell
   ollama pull llama3.2:1b
   ```
3. **Start the Ollama service** (it runs in the background by default)

## Installation

1. **Clone or download this project**

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Ensure Ollama is running** (the service should be active to use the AI engine)

2. **Run the Streamlit application**:
   ```bash
   streamlit run app.py
   ```

3. **Upload an Invoice PDF**:
   - Click "Upload Any Invoice (PDF)"
   - Select your PDF file

4. **Extract Data**:
  - Click the "🚀 Run Extraction Engine" button
   - Wait for processing to complete

5. **Download Results**:
  - View results in JSON format
  - Click "📥 Download Extracted Data (JSON)" to save extracted information

## How It Works

### Phase 1: Regex Engine 🔍
- Extracts GSTIN numbers using regex patterns
- Finds invoice numbers and dates
- Detects monetary amounts and picks the largest value as total amount

### Gatekeeper Validation 🕵️
- Checks the first page for invoice keywords before running extraction
- Prevents processing of non-invoice PDFs

### Phase 2: Table Extraction 📊
- Identifies invoice line item tables
- Maps columns (Qty, Description, Price, Subtotal, Tax)
- Extracts product/service details

### Phase 3: AI Engine 🧠
- Uses llama3.2:1b model to identify seller and buyer names accurately
- Avoids false positives (e.g., product brands)
- Provides context-aware name extraction

## Output Format

The extracted data is returned as JSON with the following structure:

```json
[
  {
    "page_number": 1,
    "company_details": {
      "seller_name": "Company Name",
      "buyer_name": "Customer Name",
      "gstin_numbers": ["XXXXXXXXXXXXXXXXXXXX"]
    },
    "invoice_number": "INV-001",
    "date": "01-01-2024",
    "totals": {
      "total_amount": 5000.00,
      "tax": null
    },
    "items": [
      {
        "qty": "5",
        "description": "Product Name",
        "price": "1000.00",
        "subtotal": "5000.00"
      }
    ]
  }
]
```

## Supported Invoice Types

- Indian GST invoices
- Multi-page invoices
- Invoices with complex table layouts
- Invoices with multiple line items and taxes

## Troubleshooting

**Issue**: "Cannot connect to Ollama"  
**Solution**: Make sure Ollama is running. Start it from the Ollama application or via terminal.

**Issue**: "Model llama3.2:1b not found"  
**Solution**: Download the model using: `ollama pull llama3.2:1b`

**Issue**: Application runs slowly  
**Solution**: This is normal for the first run. Subsequent extractions will be faster.

**Issue**: "Invalid Document!" shown for a valid invoice  
**Solution**: Ensure invoice-like keywords are present on the first page (for example: Invoice, Tax Invoice, Amount, Qty, Description). If needed, use a clearer export/scan.

## Requirements

- Python 3.10+
- Ollama (with llama3.2:1b model)
- 8GB RAM minimum
- Windows/Mac/Linux

## License

This project is for educational and commercial use.

---

**Built with ❤️ using Streamlit, pdfplumber, and Ollama**
