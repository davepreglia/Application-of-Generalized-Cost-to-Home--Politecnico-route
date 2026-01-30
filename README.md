# Analisi-Home---PoliTo-
Transport innovation for a sustainable, inclusive and smart mobility 
Ecco una guida chiara e schematica per lanciare la tua applicazione Streamlit. Ho diviso le istruzioni per i due sistemi operativi, così puoi seguire quella adatta a te.

### 1. Preparazione (Comune a entrambi)

Assicurati che il file Python (es. `app.py`) sia salvato in una cartella specifica sul tuo computer.

---

### 2. Procedura per Windows

1. **Apri il terminale**: Premi il tasto `Windows`, scrivi **PowerShell** e premi Invio.
2. **Vai alla cartella del progetto**: Scrivi `cd` seguito da uno spazio, poi trascina la cartella che contiene il file direttamente nella finestra del terminale (questo scriverà il percorso per te). Premi Invio.
* Esempio: `cd C:\Users\Nome\Downloads\Progetto`


3. **Crea un ambiente virtuale (consigliato)**:
```powershell
python -m venv venv

```


4. **Attiva l'ambiente**:
```powershell
.\venv\Scripts\activate

```


5. **Installa le librerie**:
```powershell
pip install streamlit pandas numpy matplotlib graphviz

```


6. **Lancia l'app**:
```powershell
streamlit run app.py

```



---

### 3. Procedura per macOS

1. **Apri il terminale**: Premi `Cmd + Spazio`, scrivi **Terminale** e premi Invio.
2. **Vai alla cartella del progetto**: Scrivi `cd ` (con lo spazio finale), trascina la cartella del progetto nel terminale e premi Invio.
* Esempio: `cd /Users/Nome/Documents/Progetto`


3. **Crea un ambiente virtuale**:
```bash
python3 -m venv venv

```


4. **Attiva l'ambiente**:
```bash
source venv/bin/activate

```


5. **Installa le librerie**:
```bash
pip install streamlit pandas numpy matplotlib graphviz

```


6. **Lancia l'app**:
```bash
streamlit run app.py

```



---

### Cosa succede dopo il lancio?

* Il terminale mostrerà degli indirizzi (es. `Local URL: http://localhost:8501`).
* Si aprirà automaticamente il tuo browser sulla pagina dell'applicazione.
* **Importante**: Non chiudere la finestra del terminale finché vuoi usare l'app. Per fermarla, premi `Ctrl + C` nel terminale.

### Risoluzione problemi comuni

* **Errore "Command not found"**: Assicurati di aver installato Python dal sito ufficiale (python.org) e di aver spuntato "Add Python to PATH" durante l'installazione su Windows.
* **Errore Graphviz**: Se il diagramma non appare, su Mac scrivi `brew install graphviz` (se hai Homebrew) o scarica l'eseguibile per Windows dal sito ufficiale di Graphviz.

