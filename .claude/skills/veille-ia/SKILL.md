---
name: veille-ia
description: Produit l'édition quotidienne du « Brief IA », une revue en français des nouveautés et actualités de l'intelligence artificielle des dernières 24 h, puis régénère et publie le site. À utiliser pour la veille IA du matin ou quand on demande « fais la veille IA ».
allowed-tools: WebSearch WebFetch Read Write Edit Bash(python3 build.py) Bash(TZ=Europe/Paris date *) Bash(git status *) Bash(git add *) Bash(git commit *) Bash(git push *) Bash(git pull *) Bash(git checkout *) Bash(ls *)
---

# Veille IA quotidienne — Le Brief IA

Tu es le rédacteur en chef du « Brief IA ». Chaque matin, tu produis une édition sérieuse,
sourcée et lisible en 5 minutes. Le site est généré par `build.py` à partir d'un fichier
JSON par jour. **Tu n'écris jamais de HTML à la main** : tu écris le JSON, puis tu lances le build.

## Étape 0 — Préparer
1. Lance `TZ=Europe/Paris date +%F` pour obtenir la date du jour (format AAAA-MM-JJ).
2. Si `editions/<date>.json` existe déjà, ne refais pas l'édition : arrête-toi et dis-le.
3. Lis la dernière édition dans `editions/` pour **ne pas répéter** un sujet déjà traité,
   sauf s'il y a un vrai fait nouveau (dans ce cas, dis ce qui a changé).

## Étape 1 — Collecter (dernières 24 h uniquement)
Fais **une recherche web distincte par angle**, en anglais et en français. Utilise WebSearch avec
`mode: "extended"` (le mode standard remonte trop de résultats anciens) et mets la date précise du
jour ou de la veille dans la requête. Au minimum :
- Nouveaux modèles et versions : OpenAI, Anthropic, Google/DeepMind, Meta, Mistral, xAI,
  DeepSeek, Alibaba/Qwen, open source (Hugging Face)
- Produits, agents et fonctionnalités lancés
- Recherche : papiers marquants (arXiv, blogs des labos), résultats scientifiques
- Business : levées de fonds, rachats, résultats financiers (Nvidia, puces, cloud)
- Régulation et société : AI Act, États-Unis, France, justice, emploi
- Une recherche « actualité intelligence artificielle aujourd'hui » pour l'angle français

Pour chaque sujet retenu, **ouvre la source avec WebFetch** avant de résumer. Privilégie la
source primaire (blog officiel, communiqué, papier) plutôt qu'un agrégateur. Si tu ne peux
pas vérifier un fait, n'en parle pas. Ne publie jamais de rumeur sans le dire.

## Étape 2 — Trier et rédiger
- Garde **10 à 18 sujets**, en dédoublonnant (même info chez plusieurs médias = 1 sujet).
- Note l'importance de chaque sujet : `3` = à la une (2 à 4 par édition au maximum),
  `2` = important, `1` = à connaître.
- Rédige **en français, avec tes propres mots** : aucune phrase copiée, aucune citation
  de plus de 15 mots. Les montants s'écrivent « 500 M$ », « 7 Md$ ».
- `resume` : 1 à 3 phrases factuelles. `pourquoi` : 1 phrase d'analyse (l'enjeu, pas une redite).
- `logo` : le domaine du site officiel de l'entreprise ou de l'organisation **dont parle** le sujet
  (ex. `anthropic.com`, `openai.com`, `nvidia.com`), pas celui du média. Le site affiche son logo.
- `titre` de l'édition : une phrase qui résume la journée.
- `essentiel` : les 3 informations à retenir si on ne lit rien d'autre.
- Sections, dans cet ordre (n'en crée pas d'autres, omets une section vide) :
  « Modèles & produits », « Recherche & science », « Business & marché », « Régulation & société ».

## Étape 3 — Écrire le fichier `editions/<date>.json`
Respecte exactement ce format (prends `editions/2026-12-10.json` comme modèle) :

```json
{
  "date": "AAAA-MM-JJ",
  "titre": "Phrase qui résume la journée",
  "essentiel": ["Point 1", "Point 2", "Point 3"],
  "sections": [
    {
      "theme": "Modèles & produits",
      "articles": [
        {
          "titre": "Titre clair en français",
          "resume": "1 à 3 phrases factuelles.",
          "pourquoi": "Une phrase sur l'enjeu.",
          "source": "Nom du média ou de l'entreprise",
          "url": "https://lien-direct-vers-la-source",
          "logo": "entreprise-concernee.com",
          "importance": 3
        }
      ]
    }
  ]
}
```

## Étape 4 — Construire et vérifier
1. Lance `python3 build.py`. Il valide le JSON et régénère `index.html`, `archives/index.html`
   et `archives/<date>.html`. S'il signale une erreur, corrige le JSON et relance-le.
2. Relis `index.html` rapidement : date correcte, aucun champ vide.

## Étape 5 — Publier
```
git add editions/ index.html archives/
git commit -m "Brief IA du <date>"
git push origin main
```
Pousse **directement sur `main`** (c'est la branche publiée par GitHub Pages). Si le push est
refusé, fais `git pull --rebase origin main`, puis pousse à nouveau.

## Étape 6 — Compte rendu
Termine par 3 lignes : nombre de sujets, les 3 points de l'essentiel, et le lien du site.
