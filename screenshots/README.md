# 📸 Screenshot Guide for README

This directory should contain screenshots to showcase your project in the README.

## Required Screenshots

### 1. pipeline_execution.png
**What to capture**: The terminal output showing successful pipeline execution

**How to capture**:
1. Run the pipeline: `python main.py --input data/raw/sample_data.csv`
2. Capture the final output showing:
   - "Pipeline completed successfully!"
   - All 6 stages listed
   - Output files count
3. Make sure the green "[SUCCESS]" message is visible

**Suggested tool**: Windows Snipping Tool (Win + Shift + S)

---

### 2. sample_data.png
**What to capture**: A preview of the sample data file

**How to capture**:
1. Open `data/raw/sample_data.csv` in Excel or a text editor
2. Show the first 10-15 rows
3. Make sure column headers are visible:
   - Date, Product_Category, Product_Name
   - Quantity, Unit_Price, Revenue
   - Customer_ID, Region, Payment_Method, Customer_Rating
4. Crop to show the data clearly

---

### 3. html_report.png
**What to capture**: The generated HTML report in a browser

**How to capture**:
1. Open `output/reports/analysis_report_*.html` in your browser
2. Capture the top section showing:
   - Report title
   - Key Insights section
   - Dataset Overview statistics
3. Scroll down and capture another screenshot showing:
   - Visualizations embedded in the report
   - Distribution analysis table
4. Combine into one screenshot or use the most impressive section

---

## Optional Screenshots (Bonus)

### 4. config_file.png
- Show the `config/config.json` file
- Highlights the configuration-driven nature of the pipeline

### 5. project_structure.png
- Show the folder structure in File Explorer
- Demonstrates the modular architecture

### 6. code_snippet.png
- Show a clean code section from one of the modules
- Highlights code quality and documentation

---

## Screenshot Tips

✅ **DO**:
- Use high resolution (at least 1920x1080)
- Crop to show only relevant content
- Use consistent sizing
- Ensure text is readable
- Show colorful/interesting outputs

❌ **DON'T**:
- Include personal information
- Show sensitive data
- Use low-resolution images
- Capture entire screen with taskbar
- Include unnecessary background

---

## How to Add Screenshots

1. Take screenshots using Windows Snipping Tool (Win + Shift + S)
2. Save them in this `screenshots/` folder
3. Use these exact filenames:
   - `pipeline_execution.png`
   - `sample_data.png`
   - `html_report.png`

4. The README will automatically display them once added!

---

## Quick Checklist

- [ ] pipeline_execution.png - Terminal output with success message
- [ ] sample_data.png - Sample CSV data preview
- [ ] html_report.png - HTML report in browser
- [ ] All images are clear and readable
- [ ] No sensitive information visible
- [ ] Files are in PNG format
- [ ] Files are in the `screenshots/` folder
