# Continuous Double Auction (CDA) Matching Engine & Zero-Intelligence Market Simulator
[![Python Version](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

\documentclass[11pt,a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage[italian]{babel}
\usepackage[margin=2.2cm]{geometry}
\usepackage{enumitem}
\usepackage{booktabs}
\usepackage{listings}
\usepackage{xcolor}
\usepackage{hyperref}

\lstset{
  basicstyle=\ttfamily\small,
  breaklines=true,
  frame=single,
  backgroundcolor=\color{gray!10},
  showstringspaces=false
}

\title{\texttt{cda-engine}: Validatore CSV per flussi d'ordini}
\author{Marco Cambi}
\date{Dicembre 2026}

\begin{document}
\maketitle

\section{Stato attuale}
Il repository contiene la fase iniziale di ingresso e controllo dati (\texttt{src/validator.py}), con gestione degli errori di lettura/scrittura, ordinamento per \texttt{timestamp} e statistiche di base sui volumi e sui prezzi \texttt{LIMIT}. Il motore di matching vero e proprio e la simulazione Zero-Intelligence non sono ancora implementati.

\section{Struttura del repository}
\begin{lstlisting}
cda-engine/
|-- data/
|   `-- raw_order.csv
|-- src/
|   `-- validator.py
|-- .gitignore
|-- LICENSE
`-- README.md
\end{lstlisting}

\section{Regole di validazione}
Il file di input atteso ha intestazione \texttt{timestamp,order\_id,side,order\_type,price,quantity}. Ogni riga viene verificata in sequenza:
\begin{itemize}[leftmargin=*]
  \item \textbf{Colonne}: esattamente 6 campi.
  \item \textbf{order\_id}: non vuoto e senza duplicati all'interno dello stesso file.
  \item \textbf{timestamp}: intero maggiore di 0.
  \item \textbf{side}: \texttt{BUY} oppure \texttt{SELL} (normalizzato in maiuscolo).
  \item \textbf{order\_type}: \texttt{LIMIT} oppure \texttt{MARKET} (normalizzato in maiuscolo).
  \item \textbf{price}: vuoto per \texttt{MARKET}; numero valido (\texttt{Decimal}), finito e maggiore di 0 per \texttt{LIMIT}.
  \item \textbf{quantity}: intero maggiore di 0.
\end{itemize}

\section{File generati}
L'esecuzione stampa il riepilogo a schermo e crea tre file nella directory di lavoro:
\begin{table}[h]
\centering
\begin{tabular}{@{}ll@{}}
\toprule
File & Contenuto \\
\midrule
\texttt{clean\_orders.csv} & Ordini validi ordinati per \texttt{timestamp} crescente \\
\texttt{rejected\_orders.log} & Righe scartate con numero di riga, \texttt{order\_id} (se noto) e motivo \\
\texttt{validation\_summary.txt} & Conteggi, volumi \texttt{BUY}/\texttt{SELL}, min/max/media \texttt{LIMIT} e medie ponderate \\
\bottomrule
\end{tabular}
\end{table}

\section{Come provarlo}
Da PowerShell (o terminale), dentro la cartella del progetto:
\begin{lstlisting}
python src/validator.py data/raw_order.csv
\end{lstlisting}
Su Windows, se \texttt{python} non viene trovato, provare con \texttt{py src/validator.py data/raw\_order.csv}.

\section{Limiti noti e prossimi passi}
\begin{itemize}[leftmargin=*]
  \item \textbf{Percorsi di output}: i tre file vengono scritti nella root; conviene aggiungere un parametro per la cartella di destinazione e tenere gli artefatti fuori dal controllo versione.
  \item \textbf{Casi CSV}: righe vuote iniziali o BOM \texttt{utf-8-sig} possono richiedere un ritocco sul controllo dell'intestazione.
  \item \textbf{Arrotondamento}: la media \texttt{LIMIT} e le medie per lato non sono quantizzate nel riepilogo.
  \item \textbf{Prossimi lavori}: separare la validazione dall'I/O per aggiungere test con \texttt{pytest}, quindi passare al book e al matching.
\end{itemize}

\end{document}
