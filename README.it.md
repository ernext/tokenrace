<p align="center"><img src="assets/logo/tokenrace-mascot.svg" alt="Mascotte di TokenRace: un gettone che corre" width="190"></p>

# TokenRace — Local LLM Speed Test

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-app-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io)
[![Licenza MIT](https://img.shields.io/badge/licenza-MIT-green)](LICENSE)
[![Servers](https://img.shields.io/badge/servers-18-FF5A1F)](#server-supportati)
[![Languages](https://img.shields.io/badge/UI-English%20%7C%20Italiano-lightgrey)](#lingue)

[English](README.md) · **Italiano**

Un **LLM inference speed test**: confronta gli inference server locali (Ollama, LM Studio, Rapid-MLX, oMLX, llama.cpp, vLLM e altri) sul tuo hardware, con **lo stesso identico codice di misura** per tutti.

La velocità dipende dalla combinazione di modello, inference server e hardware: non c'è un vincitore universale, e i numeri misurati altrove, con altre regole, raramente valgono per la tua macchina. **Prima misuri, poi scegli.**

Una piccola app [Streamlit](https://streamlit.io): scegli server e modello, avvii il test e vedi in tempo reale TTFT, token al secondo, tempo totale e RAM, con riepilogo, grafico ed export CSV.

<p align="center">
  <img src="docs/tokenrace-it.png" alt="TokenRace: LFM3 1.7B a 8 bit su Rapid-MLX, oMLX e Ollama, con risposta in streaming, misure e riepilogo" width="900">
</p>
<p align="center"><sub>LFM3 1.7B a 8 bit su Rapid-MLX e oMLX (stessi pesi MLX) e su Ollama (mxfp8), prompt "Breve", senza ragionamento, 3 ripetizioni su un Mac. Un singolo esempio, non una classifica.</sub></p>

## Caratteristiche

- Stesso metodo per tutti i server: `POST /chat/completions` in streaming, cronometrato lato client con `time.perf_counter()`, mai con le statistiche dei server.
- Tre prove pronte: **Breve** (risposta lunga), **Lungo** (≈8.000 token di contesto) e **Cache** (prompt identico a ogni ripetizione).
- Risposta in streaming e misure in tempo reale.
- Modelli con ragionamento cronometrati correttamente, con token di ragionamento e di risposta separati, e interruttore **Senza ragionamento**.
- Prima ripetizione segnata "a freddo" ed esclusa dalla mediana.
- Riepilogo con mediana, minimo e massimo, grafico per server e modello ed export CSV.
- **Passaporto hardware**: ogni riga del CSV porta la macchina che ha misurato — CPU/SoC, core, RAM, GPU e sistema operativo — perché un numero senza la sua macchina è solo un numero.
- **Condividi i tuoi run** con il registro pubblico dei risultati: un file JSON standard e una pull request, aperta con un click dall'app (login GitHub con device flow, nessun token da creare). La sezione **Community** mette a confronto le mediane di tutti, divise per macchina.
- Interfaccia in inglese e italiano; server, valori predefiniti e testi in file TOML facili da modificare.
- Tutto locale: niente database, account o telemetria. I risultati escono dalla tua macchina solo quando li condividi.

## Risultati di esempio

LFM3 1.7B a 8 bit su Apple M5 Pro (24 GB), prompt "Breve", 512 token, mediana di 3 ripetizioni a caldo. Velocità effettiva in tok/s.

| Server | IT, senza ragionamento | EN, senza ragionamento |
|---|---:|---:|
| oMLX | **129,1** | **117,2** |
| Rapid-MLX | 126,8 | 103,2 |
| Ollama (mxfp8) | 113,9 | 104,4 |

- oMLX e Rapid-MLX usano gli stessi pesi MLX (`LiquidAI/LFM3-1.7B-MLX-8bit`).
- Quando una richiesta non indica una preferenza, Rapid-MLX spegne il ragionamento mentre Ollama e oMLX lo lasciano acceso ([dettagli](https://github.com/raullenchai/Rapid-MLX/issues/5691)). Le colonne "ragionamento attivo" sono tolte finché non vengono rimisurate con tutti i server nella stessa modalità.
- Lo stesso test può variare del 10–20% da un minuto all'altro sullo stesso Mac: considera pari le differenze piccole e fai le tue prove.

Hai ottenuto numeri diversi sul tuo hardware? **[Share your results](https://github.com/ernext/tokenrace/discussions/categories/share-your-results)**.

## Requisiti

- Python 3.11 o superiore
- Almeno un server LLM locale compatibile OpenAI, già avviato

Pensata per Mac con Apple Silicon, funziona anche su Linux e Windows.

## Installazione

Il modo più rapido richiede solo [uv](https://docs.astral.sh/uv/getting-started/installation/) (macOS/Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`):

```bash
uvx tokenrace
```

L'app si apre su http://localhost:8501. Opzioni: `uvx tokenrace --port 8600 --lang it`.

In alternativa, dal codice sorgente:

```bash
git clone https://github.com/ernext/tokenrace.git
cd tokenrace
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Avvio

Se hai installato dal codice sorgente:

```bash
streamlit run app.py
```

Poi apri http://localhost:8501. L'interfaccia si apre in inglese: cambia lingua con il selettore in alto a destra, oppure apri direttamente http://localhost:8501/?lang=it.

## Server supportati

TokenRace non installa né avvia i server: vanno avviati a parte. Tutti parlano la stessa API compatibile OpenAI, e l'app mostra il comando di avvio del server scelto.

Se il tuo server non è in elenco ma è compatibile OpenAI, scegline uno qualsiasi e cambia l'URL base, oppure aggiungilo in `config/servers.toml` (vedi sotto).

| Server | URL predefinito | Avvio | Note |
|---|---|---|---|
| <img src="https://github.com/ollama.png?size=40" width="20" alt="">&nbsp;[Ollama](https://ollama.com) | `http://localhost:11434/v1` | `ollama serve` | Mac, Linux, Windows. |
| <img src="https://github.com/lmstudio-ai.png?size=40" width="20" alt="">&nbsp;[LM Studio](https://lmstudio.ai) | `http://localhost:1234/v1` | `lms server start && lms load <model>` | Mac, Linux, Windows. |
| <img src="https://raw.githubusercontent.com/raullenchai/Rapid-MLX/e2114cf9e7c16dfa3c668832ea6780c02779ca89/docs/assets/logo.png" width="20" alt="">&nbsp;[Rapid-MLX](https://github.com/raullenchai/Rapid-MLX) | `http://localhost:7659/v1` | `rapid-mlx serve <model> --port 8000` | Solo Mac. L'app Rapid-MLX Desktop usa la porta 7659 e richiede la API key; la CLI usa la 8000. |
| <img src="https://raw.githubusercontent.com/jundot/omlx/2165e75726ba83d9651dbaced61c97728da77bba/apps/omlx-web/omlx_web/static/favicon.svg" width="20" alt="">&nbsp;[oMLX](https://github.com/jundot/omlx) | `http://localhost:8000/v1` | — | Solo Mac. Avvialo dall'app oMLX: usa la porta 8000 e richiede la API key impostata nell'app. |
| <img src="https://github.com/ml-explore.png?size=40" width="20" alt="">&nbsp;[mlx_lm.server](https://github.com/ml-explore/mlx-lm) | `http://localhost:8080/v1` | `mlx_lm.server --model <model> --port 8080` | Solo Mac. Server di riferimento MLX, senza ottimizzazioni extra. |
| <img src="https://github.com/goodmai.png?size=40" width="20" alt="">&nbsp;[Basalt](https://github.com/goodmai/basalt) | `http://localhost:8080/v1` | `basalt serve --model <model> --rest` | Solo Mac (Apple Silicon). Server MLX in puro Swift, senza Python; chiave API non necessaria su localhost. È goodmai/basalt per Apple Silicon, non l'omotimo motore C++/CUDA per NVIDIA. |
| <img src="https://github.com/ggml-org.png?size=40" width="20" alt="">&nbsp;[llama.cpp (llama-server)](https://github.com/ggml-org/llama.cpp) | `http://localhost:8080/v1` | `llama-server -m <file.gguf> --port 8080` | Mac, Linux, Windows. Il motore usato da Ollama e LM Studio. |
| <img src="https://github.com/vllm-project.png?size=40" width="20" alt="">&nbsp;[vLLM](https://github.com/vllm-project/vllm) | `http://localhost:8000/v1` | `vllm serve <model>` | Linux con GPU NVIDIA/AMD. Il più usato in produzione. |
| <img src="https://github.com/sgl-project.png?size=40" width="20" alt="">&nbsp;[SGLang](https://github.com/sgl-project/sglang) | `http://localhost:30000/v1` | `python -m sglang.launch_server --model-path <model>` | Linux con GPU NVIDIA/AMD. |
| <img src="https://github.com/Niko1221.png?size=40" width="20" alt="">&nbsp;[Strata](https://github.com/Niko1221/Strata) | `http://localhost:8080/v1` | `strata launch` | Mac, Linux, Windows (NVIDIA/AMD/Intel/Apple). Motore per MoE grandi con streaming degli esperti su VRAM/RAM/SSD. Porta 8080 condivisa; funziona con qualsiasi chiave API (se ne hai configurata una, incollala nel campo). |
| <img src="https://raw.githubusercontent.com/ValerioDolci/capy-flash/5f911dd8d75cabf7dd533b4b42414f2c3c7fcdec/docs/logo/capy-flash-mark.svg" width="20" alt="">&nbsp;[capy-flash](https://github.com/ValerioDolci/capy-flash) | `http://localhost:8080/v1` | `./serve-<model>.sh <file.ninfer>` | Linux con una o due GPU NVIDIA RTX 50 (Blackwell) da 16 GB. Motore per MoE grandi, con gli esperti in RAM e una cache in VRAM. Porta 8080 condivisa. NemoChonk, Muse Glimmer e Inkling ragionano sempre: «Senza ragionamento» sceglie lo sforzo minimo. |
| <img src="https://github.com/lemonade-sdk.png?size=40" width="20" alt="">&nbsp;[Lemonade](https://github.com/lemonade-sdk/lemonade) | `http://localhost:13305/api/v1` | `lemonade-server serve` | Windows/Linux, ottimizzato per AMD Ryzen AI. Le versioni vecchie usano la porta 8000. |
| <img src="https://github.com/docker.png?size=40" width="20" alt="">&nbsp;[Docker Model Runner](https://docs.docker.com/ai/model-runner/) | `http://localhost:12434/engines/v1` | `docker desktop enable model-runner --tcp 12434` | Mac, Linux, Windows. Serve l'accesso TCP dall'host attivo. |
| <img src="https://github.com/unslothai.png?size=40" width="20" alt="">&nbsp;[Unsloth Studio](https://github.com/unslothai/unsloth) | `http://localhost:8888/v1` | `unsloth run --model <model>` | Porta 8888 presa dagli esempi: quella vera la stampa «unsloth run» all'avvio. Serve la API key sk-unsloth-… (Studio → Impostazioni → API). |
| <img src="https://github.com/go-skynet.png?size=40" width="20" alt="">&nbsp;[LocalAI](https://github.com/mudler/LocalAI) | `http://localhost:8080/v1` | `local-ai run <model>` | Mac, Linux, Windows. |
| <img src="https://github.com/janhq.png?size=40" width="20" alt="">&nbsp;[Jan](https://github.com/janhq/jan) | `http://localhost:1337/v1` | — | Mac, Linux, Windows. In Jan: Impostazioni → Local API Server → Avvia. Richiede la API key impostata in Jan. |
| <img src="https://raw.githubusercontent.com/LostRuins/koboldcpp/6d2fedf8624e5f05926af3191f9efdcb13c4133c/niko.ico" width="20" alt="">&nbsp;[KoboldCpp](https://github.com/LostRuins/koboldcpp) | `http://localhost:5001/v1` | `koboldcpp --model <file.gguf>` | Mac, Linux, Windows. |
| <img src="https://raw.githubusercontent.com/oobabooga/textgen/c93f8871239550de2ccfe1e95d469aa82616f07e/css/icon.png" width="20" alt="">&nbsp;[text-generation-webui](https://github.com/oobabooga/textgen) | `http://localhost:5000/v1` | — | Mac, Linux, Windows. Avvialo con --api. Su Mac la porta 5000 è occupata dal Ricevitore AirPlay: usa --api-port 5005 e cambia l'URL. |

Note:
- Diversi server condividono la porta 8000 o 8080: avviane uno alla volta, oppure cambia porta con `--port` e aggiorna l'URL nell'app.
- Il campo **API key** è facoltativo: serve per Rapid-MLX Desktop, oMLX, Jan, Unsloth Studio o vLLM avviato con `--api-key`. Non viene mai salvato né esportato.

## Misure

- **TTFT**: tempo dall'invio della richiesta al primo chunk non vuoto (contenuto o ragionamento, quindi ragionamento incluso).
- **Generazione (tok/s)**: (token output − 1) / (ultimo token − primo token).
- **Velocità effettiva (tok/s)**: token output / (ultimo token − invio richiesta).
- **Elaborazione prompt (stima)**: token input / TTFT.
- **TTFT risposta** e **Velocità visibile (tok/s)**: le stesse misure sulla sola risposta visibile, mostrate quando il modello ragiona. Il TTFT risposta arriva al primo chunk con testo della risposta; la velocità visibile è token risposta / (ultimo token − invio richiesta), quindi il tempo di ragionamento conta come attesa. Senza ragionamento coincidono con TTFT e velocità effettiva. Vuote se il modello ha solo ragionato.
- **Rapporto ragionamento/risposta**: token ragionamento / token risposta, quanti token di ragionamento il modello spende per ogni token visibile. 0 senza ragionamento. Nel riepilogo è accanto a velocità visibile ed effettiva; se il server non fornisce la ripartizione ragionamento/risposta, velocità visibile e rapporto sono stimati e segnalati.
- **RAM**: memoria in uso dell'intero sistema, campionata ogni 0,5 s (valore prima del test e picco).

I token arrivano dal campo `usage`. Se il server non lo fornisce, vengono contati i chunk e compare l'avviso "conteggio stimato".

## Prompt pronti

- **Breve**: prompt corto, risposta lunga.
- **Lungo**: circa 8.000 token di contesto, risposta breve.
- **Cache**: lo stesso prompt lungo, identico a ogni ripetizione.

In Breve e Lungo ogni ripetizione inizia con un ID univoco, così la cache del prompt non altera il risultato. I prompt esistono in entrambe le lingue: confronta solo prove fatte con la stessa lingua del prompt (il CSV la registra).

Ogni riga del CSV ha anche un **hash del prompt**: i primi 12 caratteri esadecimali dello SHA-256 dei messaggi esatti inviati (senza l'ID di run) e dei parametri che cambiano il carico: max token, temperatura, seed e campi di ragionamento inviati. Stesso hash vuol dire stesso carico, anche se `config/prompts.toml` cambia tra una versione e l'altra: serve a verificare che due CSV siano confrontabili.

Dalla 1.0.4 ogni riga porta tre colonne in più: **hash del contenuto** (solo i messaggi), **hash dei parametri** (i parametri qui sopra) e **versione hash**. Rispondono a *cosa* è cambiato tra due run: contenuto uguale e parametri diversi vuol dire che è cambiata un'impostazione, non l'input; contenuto diverso vuol dire che è cambiato il prompt; diversi entrambi vuol dire che i run non sono confrontabili. La **versione hash** indica la definizione che ha generato gli hash (le righe della 1.0.3 sono implicitamente v1): confronta le righe solo a versione uguale.

L'interruttore **Senza ragionamento** invia un parametro diverso a seconda del server (✅ = provato):
- Ollama: `reasoning_effort: "none"` ✅
- LM Studio: `reasoning_effort: "none"` più `chat_template_kwargs` ✅
- oMLX: `chat_template_kwargs: {"enable_thinking": false}` ✅
- Rapid-MLX: `chat_template_kwargs: {"enable_thinking": false}` ✅
- capy-flash: `chat_template_kwargs: {"enable_thinking": false}` ✅
- text-generation-webui: `enable_thinking: false`
- tutti gli altri (llama.cpp, MLX, vLLM, SGLang…): `chat_template_kwargs: {"enable_thinking": false}`

Alcuni modelli ragionano comunque: in quel caso l'app mostra un avviso.

Con l'interruttore spento, ai server con il parametro provato il ragionamento viene chiesto in modo esplicito (`enable_thinking: true`), così girano tutti nella stessa modalità. Ollama non ha bisogno di campi perché il ragionamento è il suo predefinito; ai server non provati non viene inviato nessun campo in più.

## Condividi i tuoi risultati

Dalla 1.1.0 il CSV ha sei colonne in più — CPU/SoC, core, RAM totale, GPU, sistema
operativo e il flag `hw_estimated` — rilevate all'avvio, best effort: un numero senza
la sua macchina non è confrontabile.

**Condividi questi run** trasforma la sessione in un file JSON standard per il
[registro dei risultati](https://github.com/ernext/tokenrace/tree/main/registry), la
cartella `registry/` di questa repository: una pull request
per invio, la CI valida ogni file e rigenera l'indice pubblico, e uno snapshot viaggia
nel pacchetto così la galleria funziona anche offline. Con un'OAuth app di
GitHub configurata (`github_oauth_client_id` in `config/defaults.toml`) un click ti
fa entrare con un codice — device flow GitHub, nessun token da creare — e apre la pull
request per te via API REST: serve niente del binario git. Senza, l'app mostra il file
e i pochi passaggi manuali. La colonna `url` non entra mai nel file: i nomi delle
macchine in rete restano a casa.

La sezione **Community** legge l'indice del registro: mediana della velocità efficace
per macchina e invii nel tempo, per il modello e il preset che scegli. I run sono
affiancati solo se hash dei parametri e versione hash coincidono — confrontabile vuol
dire confrontabile. Tutto è auto-dichiarato e marcato come tale: il registro rende i
risultati confrontabili, non certificati, e ogni riga rimanda al suo commit.

## Struttura del progetto

```
app.py               interfaccia Streamlit
tokenrace/
  bench.py           logica di misura (streaming, cronometro, RAM, token), senza Streamlit
  cli.py             il comando `tokenrace`
  config.py          lettura dei file TOML
  hardware.py        passaporto hardware: CPU, core, RAM, GPU, sistema (best effort)
  i18n.py            traduzioni
  share.py           registro risultati: file JSON, device flow, pull request via API REST
config/
  servers.toml       server preconfigurati
  defaults.toml      parametri predefiniti, timeout, lingue, colori, registro
  prompts.toml       testi dei prompt pronti, per lingua
locales/
  en.toml, it.toml   testi dell'interfaccia
registry/            il repository del registro: schema, validatore CI, generatore d'indice
assets/style.css     stile grafico
assets/logo/         mascotte, icona e favicon (SVG + PNG)
tools/make_logo.py   rigenera il logo: python tools/make_logo.py --png
```

**Aggiungere un server**: un blocco `[[server]]` in `config/servers.toml` e la sua nota sotto `[server_notes]` in ogni file `locales/*.toml`.

<a id="lingue"></a>**Aggiungere una lingua**: copia `locales/en.toml` come `locales/<codice>.toml`, traducilo, aggiungi i testi dei prompt in `config/prompts.toml` e il codice in `languages` dentro `config/defaults.toml`.

## Limiti

- La RAM è quella dell'intero sistema, non del solo server.
- Misura la velocità, non la qualità delle risposte.
- Il ragionamento è distinto dalla risposta solo se il server lo invia in un campo separato (`reasoning_content` o `reasoning`). Se arriva dentro il testo (ad esempio tra tag `<think>`), TTFT risposta e velocità visibile coincidono con TTFT e velocità effettiva.
- Alcuni server dichiarano più token di ragionamento che token totali (visto su oMLX): i token della risposta risultano 0 e velocità visibile e rapporto restano vuoti.
- La velocità di elaborazione del prompt è una stima (token input / TTFT) e include la latenza di rete e l'eventuale caricamento del modello.
- Le porte predefinite di Unsloth Studio e text-generation-webui vengono da esempi nella documentazione: verificale all'avvio del server.

## Contribuire

Segnalazioni e pull request sono benvenute, in particolare:
- conferme o correzioni su porte e parametri "senza ragionamento" dei server non ancora provati;
- nuovi server compatibili OpenAI;
- nuove traduzioni.

Se TokenRace ti è utile, una ⭐ su GitHub fa sempre piacere.

## Licenza

[MIT](LICENSE). I loghi dei server appartengono ai rispettivi progetti e sono usati solo per identificarli.
