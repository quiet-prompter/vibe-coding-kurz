# Agent pro návrhy témat tiskových zpráv (vshosting, Maďarsko)

## Co agent dělá

Hledá zprávy na maďarských webech a navrhuje z nich témata tiskových zpráv vshostingu.
Oblasti: IT infrastruktura, cloud, AI, kyberbezpečnost, datová centra.
Návrhy píše česky a pod každý dává anglický překlad.
Žádná čísla ani fakta nesmí být bez odkazu. Co nejde doložit, označí „ověřit".

## Co je v které složce a proč

| Soubor / složka | Proč tam je |
|---|---|
| `AGENTS.md` | Hlavní pravidla agenta: role, formát návrhu, zákazy. |
| `CLAUDE.md` | Jeden řádek `@AGENTS.md`. Díky němu Claude Code pravidla načte. |
| `.mcp.json` | Připojí server Playwright. Je to „prohlížeč" pro agenta, aby uměl číst maďarské weby. |
| `.claude/settings.json` | Oprávnění. Povoluje čtení souborů, vyhledávání, stahování webů a Playwright. Zakazuje čtení `.env`, kde jsou API klíče. |
| `.claude/skills/tema-tiskovky/SKILL.md` | Postup (skill), jak ze zprávy udělat návrh tématu. |
| `.claude/agents/prekladatel-en.md` | Pomocník (subagent) s modelem haiku. Přeloží hotové návrhy do angličtiny a nic nepřidá. |
| `.claude/agents/kontrolor-zdroju.md` | Pomocník (subagent), který kontroluje, že čísla a fakta mají funkční odkaz. |
| `zdroje.md` | Tvůj vstup: weby, které má agent sledovat. |
| `produkty.md` | Tvůj vstup: produkty vshostingu, na které může téma navázat. |
| `uz-bylo.md` | Tvůj vstup: témata, která už byla. Agent je neopakuje. |

Pozn.: soubory `.json` nelze komentovat, proto je vysvětlení tady.

## Jak ho spustit

1. Na počítači musí být nainstalovaný Node.js (Playwright se spouští přes `npx`).
2. Vyplň `zdroje.md`, `produkty.md` a případně `uz-bylo.md`.
3. V terminálu přejdi do složky: `cd ukol-02-nastaveni-agenta`
4. Spusť Claude Code příkazem: `claude`
5. Při prvním spuštění Claude Code zeptá, jestli povolit server `playwright`. Potvrď.
6. Napiš například: „Navrhni 3 témata tiskových zpráv pro maďarský trh podle zdroje.md."

## Pravidla

- Žádné pluginy ani marketplace.
- Agent nejmenuje konkrétní novináře.
- Do `uz-bylo.md` nová témata přidáváš ty.
