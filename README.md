# Test Technique IA-01 — Préparation de corpus et pipeline RAG

> [!WARNING]
> **CAS FICTIF — DONNÉES SIMULÉES**
>
> L'ensemble de ce test technique est un **cas entièrement fictif**. Le scénario, les organisations mentionnées, les documents fournis ainsi que tout élément contextuel sont **inventés à des fins pédagogiques**. Ils ne reflètent aucune réalité, aucune organisation réelle, et ne doivent pas être utilisés à d'autres fins que l'évaluation technique.

---

> **Poste** : IA Analyst  
> **Durée** : 3 heures  
> **Validation** : `uv sync && uv run pytest`

---

## Contexte

Dans le cadre de ce scénario fictif, le déploiement d'un **chatbot sectoriel** est envisagé permettant aux agents du Ministère de la Modernisation de l'Administration de rechercher rapidement des informations dans la documentation administrative. Ce chatbot reposera sur la technologie **RAG (Retrieval-Augmented Generation)** : un système qui retrouve les passages pertinents dans un corpus documentaire, puis utilise un LLM pour formuler une réponse.

En tant qu'IA Analyst, votre première mission est de **préparer le corpus documentaire** du ministère pour alimenter le pipeline RAG, puis de **mettre en place une recherche sémantique** et d'en **évaluer la qualité**.

---

## Sources de données

Deux documents PDF fictifs sont fournis dans `data/documents/` :

### `note_cadrage_services_numeriques.pdf` (8 pages)

- **Type** : Note de cadrage ministérielle — texte réglementaire structuré en articles
- **Contenu** : Organisation des services numériques dans les directions régionales (rôles, processus de validation, standards techniques, sécurité)
- **Particularités** :
  - Texte structuré en chapitres et articles numérotés
  - Préambule avec considérants (texte dense)
  - Deux tableaux en annexe : indicateurs de performance par région, et répartition budgétaire détaillée par poste et par région
  - Le tableau budgétaire (Annexe B) s'étale sur deux pages
  - Bandeau "DOCUMENT FICTIF" en haut de chaque page

### `rapport_activite_2023.pdf` (8 pages)

- **Type** : Rapport d'activité annuel — texte narratif avec tableaux
- **Contenu** : Bilan 2023 de la DGSN (synthèse, déploiement plateforme, formation, indicateurs, difficultés, perspectives 2024)
- **Particularités** :
  - Page de titre + sommaire
  - En-têtes et pieds de page répétés sur chaque page (nom du ministère, numéro de page, titre du document)
  - Tableaux de synthèse (services numérisés, indicateurs de performance)
  - Texte narratif avec sous-sections

---

## Tâches

### Partie 1 — Extraction et nettoyage (25% de la note)

Écrire un script qui :

1. **Extrait le texte** de chaque PDF, page par page
2. **Nettoie le contenu** :
   - Supprime les en-têtes et pieds de page répétés
   - Supprime le bandeau "DOCUMENT FICTIF"
   - Conserve les tableaux dans un format exploitable (le candidat choisit sa représentation : markdown, texte tabulé, CSV inline, etc.)
3. **Exporte le texte nettoyé** avec les métadonnées (source, numéro de page) dans un format structuré dans `data/output/extracted_text.json`

### Partie 2 — Chunking (25% de la note)

Écrire un script qui :

1. **Découpe le texte nettoyé en chunks** adaptés à un pipeline RAG
2. Le candidat choisit et **justifie** sa stratégie de chunking (taille, overlap, découpage par section/article, traitement des tableaux, etc.)
3. Chaque chunk doit contenir les **métadonnées** suivantes :
   - `chunk_id` : identifiant unique
   - `source` : nom du document d'origine
   - `page` : numéro(s) de page
   - `section` : titre de la section/chapitre d'origine (si identifiable)
   - `content_type` : "texte" ou "tableau"
   - `text` : le contenu du chunk
4. **Exporte les chunks** dans `data/output/chunks.json` (liste de dictionnaires)

### Partie 3 — Embeddings et recherche sémantique (30% de la note)

Écrire un script qui :

1. **Génère les embeddings** de chaque chunk en utilisant un modèle sentence-transformers (le modèle `all-MiniLM-L6-v2` est pré-installé dans les dépendances — le candidat peut en choisir un autre s'il le justifie)
2. **Stocke les embeddings** dans un index de recherche (FAISS, ou simple calcul de similarité cosinus avec numpy — le candidat choisit)
3. **Implémente une fonction de recherche** `search(query: str, top_k: int = 5) -> list[dict]` qui retourne les k chunks les plus pertinents pour une question donnée, avec leur score de similarité

Un fichier de **10 questions de test** est fourni (`data/questions_test.json`). Pour chaque question, le candidat doit exécuter la recherche et exporter les résultats dans `data/output/search_results.json`.

### Partie 4 — Évaluation et questions ouvertes (20% de la note)

Un fichier de **référence** (`data/questions_reference.json`) est fourni avec les 10 mêmes questions, chacune associée aux identifiants des chunks qui contiennent la réponse (ground truth). Le candidat doit :

1. **Calculer le Recall@5** : pour chaque question, quelle proportion des chunks pertinents (ground truth) se trouve dans le top-5 retourné par la recherche ?
2. **Exporter les métriques** dans `data/output/evaluation.json`

Puis répondre dans `ANSWERS.md` :

**Question 1 — Analyse des résultats**

> Analysez les résultats de votre évaluation. Pour quels types de questions la recherche fonctionne-t-elle bien ? Pour lesquels échoue-t-elle ? Proposez des hypothèses explicatives.

**Question 2 — Améliorations du pipeline**

> Si vous deviez améliorer la qualité du retrieval, quelles modifications apporteriez-vous ? Considérez : la stratégie de chunking, le modèle d'embedding, les techniques de re-ranking, le pre-processing des questions.

**Question 3 — Passage en production**

> Dans un contexte de mise en production, le corpus complet comptera plusieurs centaines de documents. Quelles adaptations de votre pipeline seraient nécessaires pour passer à l'échelle ? Considérez : le stockage (pgvector), la mise à jour incrémentale du corpus, la gestion des versions de documents.

---

## Structure attendue du repo

```
ia-01-corpus-rag/
├── pyproject.toml
├── README.md                       # Ce fichier (énoncé)
├── ANSWERS.md                      # Réponses aux questions ouvertes
├── .gitignore
├── data/
│   ├── documents/                  # PDF sources (fournis)
│   │   ├── note_cadrage_services_numeriques.pdf
│   │   └── rapport_activite_2023.pdf
│   ├── questions_test.json         # 10 questions de test (fourni)
│   ├── questions_reference.json    # Ground truth pour évaluation (fourni)
│   └── output/                     # Résultats (à produire)
│       └── .gitkeep
├── src/
│   ├── __init__.py
│   ├── extraction.py              # Partie 1 : extraction et nettoyage
│   ├── chunking.py                # Partie 2 : découpage en chunks
│   ├── search.py                  # Partie 3 : embeddings + recherche
│   └── evaluation.py             # Partie 4 : calcul des métriques
└── tests/
    ├── __init__.py
    ├── conftest.py
    ├── test_extraction.py
    ├── test_chunking.py
    ├── test_search.py
    └── test_evaluation.py
```

---

## Tests fournis (`tests/`)

**`test_extraction.py`** :
- Le fichier `data/output/extracted_text.json` existe
- Il contient des entrées pour les 2 documents
- Chaque entrée a les clés `source`, `page`, `text`
- Le texte ne contient pas "DOCUMENT FICTIF" (bandeau nettoyé)
- Le texte ne contient pas "Page X / Y" (pied de page nettoyé)

**`test_chunking.py`** :
- Le fichier `data/output/chunks.json` existe
- Il contient au moins 15 chunks
- Chaque chunk a les clés `chunk_id`, `source`, `page`, `section`, `content_type`, `text`
- Aucun chunk n'est vide (text > 50 caractères)
- Aucun chunk ne dépasse 2000 caractères (taille raisonnable pour un RAG)
- `content_type` est "texte" ou "tableau"
- Au moins 2 chunks ont `content_type` == "tableau"
- Les `chunk_id` sont uniques

**`test_search.py`** :
- Le fichier `data/output/search_results.json` existe
- Il contient des résultats pour les 10 questions
- Chaque résultat a les clés `question`, `results` (liste de dicts avec `chunk_id`, `score`, `text`)
- Chaque question a entre 1 et 10 résultats
- Les scores sont entre 0 et 1 (similarité cosinus normalisée)
- Les résultats sont triés par score décroissant

**`test_evaluation.py`** :
- Le fichier `data/output/evaluation.json` existe
- Il contient une clé `recall_at_5` avec une valeur numérique entre 0 et 1
- Il contient une clé `per_question` avec les détails par question

---

## Critères d'évaluation

| Critère | Poids |
|---|---|
| Extraction propre et nettoyage correct | 15% |
| Stratégie de chunking pertinente et justifiée | 20% |
| Pipeline de recherche fonctionnel | 20% |
| Tests pytest passent (`uv sync && uv run pytest`) | 20% |
| Qualité de l'évaluation et des réponses aux questions | 15% |
| Qualité du code (lisibilité, modularité, documentation) | 5% |
| Bonus : re-ranking, modèle multilingue, visualisation des résultats | 5% |

---

## Stack autorisée

- **Python 3.11+**
- **pdfplumber** (extraction PDF — recommandé pour les tableaux)
- **pymupdf** (alternative pour l'extraction)
- **sentence-transformers** (modèle d'embedding)
- **faiss-cpu** (index de recherche vectorielle)
- **numpy**, **scipy** (calculs de similarité)
- **pandas** (optionnel)
- **pytest**

Toute librairie supplémentaire est autorisée à condition de la justifier.

---

## Consignes

1. Cloner le repo et exécuter `uv sync` pour installer les dépendances.
2. Les PDF sources et fichiers de questions sont dans `data/`. Ne pas les modifier.
3. Implémenter le pipeline dans `src/` (4 scripts).
4. Répondre aux questions dans `ANSWERS.md`.
5. Valider avec `uv run pytest` — tous les tests doivent passer.
6. Pousser votre travail sur une branche et ouvrir une Pull Request.

**Note** : le téléchargement du modèle sentence-transformers peut prendre quelques minutes lors de la première exécution. Prévoir une connexion internet.

**Bon courage !**
