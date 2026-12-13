# Úkol 1: Python skript pro LLM API s nástrojem

Skript zavolá LLM API (OpenAI, model `gpt-4o-mini`), nabídne modelu nástroj `vypocitej` (kalkulačku), spustí ho, když si o něj model řekne, a výsledek vrátí zpět modelu. Model pak z výsledků napíše odpověď.

## Jak to funguje

1. Skript pošle modelu otázku a popis nástroje `vypocitej`.
2. Model odpoví buď textem, nebo požadavkem na nástroj, třeba `vypocitej(operace="vynasob", a=1234, b=5678)`.
3. Skript spustí Python funkci `vypocitej()` a výsledek pošle zpět modelu jako zprávu s rolí `tool`.
4. Kroky 2 a 3 se opakují, dokud model nástroj chce (maximálně 10 kol).
5. Jakmile model odpoví textem, skript ho vypíše jako výslednou odpověď.

Kalkulačka umí sčítat, odčítat, násobit, dělit a umocňovat dvě čísla. Složitější příklad si model rozdělí na víc volání.

## Spuštění

1. Zkopíruj `.env.example` jako `.env` a vlož do něj svůj OpenAI API klíč.
2. Spusť:

```bash
uv run main.py
```

Vlastní otázka:

```bash
uv run main.py "Kolik je 15 % z 2480?"
```

## Výstup ze spuštění

```
Otázka: Kolik je (1234 × 5678) + 99?

--- Kolo 1: volám model ---
Model chce nástroj: vypocitej({'operace': 'vynasob', 'a': 1234, 'b': 5678})
Nástroj vrátil: {'operace': 'vynasob', 'a': 1234, 'b': 5678, 'vysledek': 7006652}

--- Kolo 2: volám model ---
Model chce nástroj: vypocitej({'operace': 'secti', 'a': 7006652, 'b': 99})
Nástroj vrátil: {'operace': 'secti', 'a': 7006652, 'b': 99, 'vysledek': 7006751}

--- Kolo 3: volám model ---

=== Odpověď modelu ===
Výsledek výpočtu (1234 × 5678) + 99 je 7006751.
```

## Co jsem upravila po prvním spuštění

Při prvním spuštění si model v prvním kole řekl o dva nástroje najednou: násobení a zároveň sčítání `0 + 99`. Výsledek násobení ještě neznal, tak si za něj tipl nulu, a správně sečetl až v dalším kole. Odpověď navíc psal ve formátu LaTeX (`\(...\)`), který se v terminálu nezobrazí hezky.

- `parallel_tool_calls=False` - model volá nástroje po jednom, takže každý krok počítá se skutečným výsledkem předchozího.
- Do instrukce pro model (role `developer`) jsem přidala „Výsledek napiš obyčejným textem, bez LaTeXu.“

## Poznámka

Skript vznikl s pomocí AI (Claude) podle lektorovy ukázky `01_llm_api/01_openai/4_tools`. Kód jsem prošla, spustila a upravila podle výsledků.
