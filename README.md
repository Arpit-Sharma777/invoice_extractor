# 🧬 Hybrid Neuro-Symbolic Invoice Extractor

A hybrid AI-powered invoice extraction system that combines regex-based pattern matching with Ollama's LLM (llama3.2:1b) for intelligent data extraction from PDF invoices.

## Features

✅ **Hybrid Extraction** - Combines regex precision with AI intelligence  
✅ **Multi-Page Support** - Handles multi-page PDF invoices  
✅ **Smart Name Recognition** - Uses AI to accurately identify seller and buyer names  
✅ **Table Extraction** - Automatically detects and extracts line items with quantities, descriptions, prices  
✅ **GST/Tax Detection** - Extracts GSTIN numbers and tax information  
✅ **Invoice Details** - Captures invoice numbers, dates, and totals  
✅ **JSON Export** - Download extracted data in structured JSON format  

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
   - Click the "🚀 Run Engine" button
   - Wait for processing to complete

5. **Download Results**:
   - View results in JSON format
   - Click "📥 Download Data (JSON)" to save extracted information

## How It Works

### Phase 1: Regex Engine 🔍
- Extracts GSTIN numbers using regex patterns
- Finds invoice numbers and dates
- Detects monetary amounts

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
      "tax": 500.00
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

## Requirements

- Python 3.10+
- Ollama (with llama3.2:1b model)
- 8GB RAM minimum
- Windows/Mac/Linux

## License

This project is for educational and commercial use.

---

**Built with ❤️ using Streamlit, pdfplumber, and Ollama**
