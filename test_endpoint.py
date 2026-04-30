from main import generate_docx, GenerateRequest, QAItem

req = GenerateRequest(
    q2marks=[QAItem(question="q1", answer="a1")],
    q6marks=[],
    q16marks=[],
    columns=1,
    fontSize=12
)

try:
    generate_docx(req)
    print("Success 1 col")
except Exception as e:
    import traceback
    traceback.print_exc()
