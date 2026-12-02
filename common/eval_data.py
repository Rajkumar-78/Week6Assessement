"""Evaluation queries: (query, expected_source, expected_page).
Task 2 uses the first 10, Task 4 uses all 15."""
EVAL_QUERIES = [
    ("How many days of annual leave do I get?", "leave_policy.pdf", 1),
    ("Do I need a doctor's note for sick leave?", "leave_policy.pdf", 2),
    ("How long is maternity leave?", "leave_policy.pdf", 3),
    ("Can I carry forward unused vacation days?", "leave_policy.pdf", 4),
    ("How long must my password be?", "it_security_policy.pdf", 1),
    ("What should I do if I lose my phone with the authenticator app?", "it_security_policy.pdf", 2),
    ("Are USB drives allowed on company laptops?", "it_security_policy.pdf", 3),
    ("How quickly must I report a phishing email?", "it_security_policy.pdf", 4),
    ("What battery charge range makes the battery last longer?", "laptop_manual.pdf", 2),
    ("My laptop will not turn on, what should I do?", "laptop_manual.pdf", 3),
    ("Does the warranty cover water damage?", "laptop_manual.pdf", 4),
    ("How many days a week can I work from home?", "remote_work_policy.docx", 1),
    ("How much is the home office allowance?", "remote_work_policy.docx", 3),
    ("How do I report harassment anonymously?", "code_of_conduct.docx", 3),
    ("Within how many days must I submit an expense claim?", "expense_policy.txt", 2),
]
