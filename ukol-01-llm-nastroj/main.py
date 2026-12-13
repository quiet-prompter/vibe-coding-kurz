"""
Úkol 1: Python skript pro LLM API s nástrojem (kalkulačkou)

Co skript dělá:
1. Pošle modelu otázku a nabídne mu nástroj "vypocitej" (kalkulačku).
2. Když si model o nástroj řekne, skript spustí funkci vypocitej().
3. Výsledek pošle zpátky modelu (zpráva s rolí "tool").
4. Opakuje se to, dokud model nástroj chce. Jakmile odpoví textem, je hotovo.

Spuštění:
    uv run main.py
    uv run main.py "Kolik je 15 % z 2480?"
"""

import json
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI

# Načte API klíč ze souboru .env (ten se na GitHub nenahrává).
load_dotenv()

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# Levný model, na kalkulačku stačí.
MODEL = "gpt-4o-mini"

# Pojistka, aby se smyčka nikdy nezacyklila.
MAX_KOL = 10


# ---------------------------------------------------------------------------
# 1. NÁSTROJ: obyčejná Python funkce, kterou spouští skript, ne model.
# ---------------------------------------------------------------------------
def vypocitej(operace: str, a: float, b: float) -> dict:
    """Spočítá jednu operaci se dvěma čísly."""
    if operace == "secti":
        vysledek = a + b
    elif operace == "odecti":
        vysledek = a - b
    elif operace == "vynasob":
        vysledek = a * b
    elif operace == "vydel":
        if b == 0:
            return {"chyba": "Nulou dělit nelze."}
        vysledek = a / b
    elif operace == "umocni":
        vysledek = a**b
    else:
        return {"chyba": f"Neznámá operace: {operace}"}

    return {"operace": operace, "a": a, "b": b, "vysledek": vysledek}


# Slovník: jméno nástroje -> funkce, kterou má skript spustit.
dostupne_funkce = {
    "vypocitej": vypocitej,
}


# ---------------------------------------------------------------------------
# 2. POPIS NÁSTROJE PRO MODEL: podle něj model pozná, kdy a jak nástroj použít.
# ---------------------------------------------------------------------------
nastroje = [
    {
        "type": "function",
        "function": {
            "name": "vypocitej",
            "description": (
                "Kalkulačka. Spočítá jednu operaci se dvěma čísly. "
                "Použij ji pro každý výpočet, nepočítej z hlavy. "
                "Složitější příklad rozděl na víc kroků."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "operace": {
                        "type": "string",
                        "enum": ["secti", "odecti", "vynasob", "vydel", "umocni"],
                        "description": "Jaká operace se má provést.",
                    },
                    "a": {"type": "number", "description": "První číslo."},
                    "b": {"type": "number", "description": "Druhé číslo."},
                },
                "required": ["operace", "a", "b"],
            },
        },
    }
]


# ---------------------------------------------------------------------------
# 3. SMYČKA AGENTA: volá model, dokud si říká o nástroj.
# ---------------------------------------------------------------------------
def zeptej_se(otazka: str) -> str:
    zpravy = [
        {
            "role": "developer",
            "content": (
                "Jsi pečlivý asistent. Odpovídej česky. "
                "Na všechny výpočty používej nástroj vypocitej."
                    " Výsledek napiš obyčejným textem, bez LaTeXu."
            ),
        },
        {"role": "user", "content": otazka},
    ]

    for kolo in range(1, MAX_KOL + 1):
        print(f"\n--- Kolo {kolo}: volám model ---")

        odpoved = client.chat.completions.create(
            model=MODEL,
            messages=zpravy,
            tools=nastroje,
            tool_choice="auto",  # model sám rozhodne, jestli nástroj použije
            parallel_tool_calls=False,  # nástroje volej po jednom, ne naráz
        )
        zprava = odpoved.choices[0].message

        # Model nechce nástroj -> odpověděl textem, smyčka končí.
        if not zprava.tool_calls:
            return zprava.content

        # Model chce nástroj. Jeho požadavek uložíme do historie konverzace.
        zpravy.append(zprava)

        # Model může chtít víc nástrojů najednou, projdeme všechny.
        for volani in zprava.tool_calls:
            jmeno = volani.function.name
            argumenty = json.loads(volani.function.arguments)
            print(f"Model chce nástroj: {jmeno}({argumenty})")

            funkce = dostupne_funkce[jmeno]
            vysledek = funkce(**argumenty)
            print(f"Nástroj vrátil: {vysledek}")

            # Výsledek nástroje vrátíme modelu se štítkem "tool".
            zpravy.append(
                {
                    "role": "tool",
                    "tool_call_id": volani.id,
                    "content": json.dumps(vysledek, ensure_ascii=False),
                }
            )

    return "Model nedošel k odpovědi ani po maximálním počtu kol."


if __name__ == "__main__":
    # Otázku jde zadat v terminálu, jinak se použije výchozí příklad.
    otazka = " ".join(sys.argv[1:]) or "Kolik je (1234 × 5678) + 99?"
    print(f"Otázka: {otazka}")

    odpoved = zeptej_se(otazka)

    print("\n=== Odpověď modelu ===")
    print(odpoved)
