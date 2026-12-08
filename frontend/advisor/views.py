from django.shortcuts import render
import requests


def home(request):

    answer = None
    question = ""

    if request.method == "POST":

        question = request.POST.get("question", "")

        q = question.lower()

        if "mcp" in q:

            try:
                response = requests.get(
                    "http://127.0.0.1:18000/mcp",
                    timeout=10
                )

                answer = response.text

            except Exception as e:
                answer = f"MCP Error: {e}"

        elif "debt" in q:

            answer = """
Debt Avalanche

Pay highest-interest debt first.

Debt Snowball

Pay smallest balance first.
"""

        elif "investment" in q:

            answer = """
Diversification

Spread investments across multiple asset classes.

Index funds are commonly used for long-term investing.
"""

        elif "emergency fund" in q:

            answer = """
Emergency Fund

Maintain 3 to 6 months of living expenses in savings to handle unexpected financial situations.
"""

        else:

            answer = f"You asked: {question}"

    return render(
        request,
        "advisor/home.html",
        {
            "question": question,
            "answer": answer,
        }
    )