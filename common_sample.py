
@'
from pathlib import Path
from docx import Document
import fitz

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "data" / "docs"
DOCS.mkdir(parents=True, exist_ok=True)

documents = {
    "leave_policy.txt": """Company Leave Policy
Employees receive 20 days of paid annual leave.
Employees must submit leave requests to their managers.
Sick leave requires supporting medical documentation for absences exceeding three consecutive days.
Unused annual leave may be carried forward up to five days.""",

    "remote_work.txt": """Remote Work Policy
Employees may work remotely up to three days per week.
Manager approval is required before starting a remote work arrangement.
Employees must protect confidential company information.
Employees must attend scheduled team meetings.""",

    "security_policy.txt": """Information Security Policy
Employees must use strong passwords.
Multi-factor authentication is mandatory.
Company data must not be shared with unauthorized persons.
Lost devices must be reported to the IT department immediately.""",

    "travel_policy.docx": """Business Travel Policy
Business travel requires manager approval.
Employees should book economy class flights.
Hotel expenses must follow company limits.
Employees must submit travel receipts within seven days.""",

    "expense_policy.docx": """Expense Reimbursement Policy
Employees can claim approved business expenses.
Receipts are required for reimbursement.
Expense reports must be submitted within thirty days.
Personal expenses are not reimbursable.""",

    "employee_handbook.pdf": """Employee Handbook
Working hours are 9 AM to 6 PM.
Employees receive public holidays according to the company calendar.
Employees must follow workplace conduct guidelines.
Performance reviews are conducted twice each year."""
}

for name, content in documents.items():
    path = DOCS / name

    if name.endswith(".txt"):
        path.write_text(content, encoding="utf-8")

    elif name.endswith(".docx"):
        doc = Document()
        for line in content.splitlines():
            doc.add_paragraph(line)
        doc.save(path)

    elif name.endswith(".pdf"):
        pdf = fitz.open()
        page = pdf.new_page()
        page.insert_text((72, 72), content, fontsize=12)
        pdf.save(path)
        pdf.close()

    print(f"Created: {name}")

print("All 6 sample documents created successfully.")
'@ | Set-Content common\sample_docs.py
