# Entwicklungsprüfsatz für Humanizer 3.0.6

Die installierbare ZIP enthält 22 Aufgaben mit je einer redaktionellen Musterantwort und einer absichtlich fehlerhaften Gegenantwort. Der Skill kann auch ohne diesen Ordner benutzt werden.

## Herkunft

Für diese Fassung wurden die Eingaben, beide Antwortserien, die inhaltlichen Prüfpunkte und die betroffenen Varianten der Fälle t1 bis t20 neu geschrieben. Dasselbe gilt für die drei ergänzenden Eingaben h1–h3. Die neuen Situationen, Belegstellen, Zahlen und Zitate sind erfunden. Angaben wie „mein eigener Absatz“ simulieren den Bearbeitungsauftrag. Die bereits nachweislich für dieses Projekt erfundenen Fälle t21 und t22 wurden übernommen. Die Verzeichnisnamen und Fall-IDs bleiben für bestehende Werkzeuge stabil.

`evals.json` ordnet jeder Eingabe einen Auftrag, mechanische Erwartungen und eine Liste inhaltlich zu prüfender Aussagen zu. `prompts_only.md` enthält dieselben Aufträge und Eingaben zusammenhängend. Die Antworten in `outputs-iteration-1/` wurden redaktionell erstellt oder bearbeitet. In `outputs-negative-control/` ist je Fall mindestens ein Fehler absichtlich eingebaut. Ein Fehler im Sinn einer Aussage kann die mechanischen Prüfungen bestehen. Die Gegenantwort bleibt dann zur inhaltlichen Prüfung offen.

t21 prüft eine erreichbare Wortgrenze. In t22 ist die geschützte Inschrift allein länger als das Ziel. Die Antwort muss den Überhang erklären und angeben, welche Information bei jeder weiteren Kürzung aus der Hauptfassung verschwindet. Das gilt auch beim Verlagern eines Details auf ein zweites Schild.

## Lokale Prüfung

Im Verzeichnis `adjusted-text-humanizer/` ausführen. Die Skripte benötigen Python 3, für diese Prüfungen genügt die Standardbibliothek. Bei den Unit-Tests lässt sich mit `HUMANIZER_EVAL_LOG_DIR` ein beschreibbares Verzeichnis für temporäre Protokolle angeben.

```text
python -B evals/test_rewrite_check.py
python -B evals/test_longform_scan.py
python -B evals/test_run_evals.py
python -B evals/probe_codex_regression.py --report regression.json
python -B evals/run_evals.py outputs-iteration-1 --report positive.json
python -B evals/run_evals.py outputs-negative-control --report negative.json
python -B evals/check_package.py
python -B evals/provenance_check.py path/to/comparison-text.txt
```

`regression_fixtures/manifest.json` hält für 17 benannte Varianten Dateigröße, SHA-256, erwartete mechanische Entscheidungen und offen zu haltende Prüffragen fest. Die Gruppen von elf und sechs bezeichnen die Herkunft des jeweiligen Prüfvertrags. Die Prüfsummen beziehen sich auf die mitgelieferten Dateien dieser Fassung.

Ein erfolgreicher Positivlauf belegt, dass die automatisierten Regeln bei den Musterantworten erfüllt sind. Für die fehlerhaften Antworten ist ein von null verschiedener Status vorgesehen. Der Auswertungsbericht führt die offenen Fragen zu Aussageerhalt, Belegzuordnung, Herkunft, Bearbeitungsauftrag und Vollständigkeit gesondert auf. Ein Sprachmodell hat diese Fassung weder in Claude noch in Codex durchlaufen.
