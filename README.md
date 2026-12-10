# Le Brief IA — agent de veille IA quotidienne

Chaque matin, un agent Claude Code recherche les actualités IA des dernières 24 h, rédige une
revue en français et publie un site sur GitHub Pages.

```
.claude/skills/veille-ia/SKILL.md   ← la skill : comment faire la veille (le « cerveau »)
editions/AAAA-MM-JJ.json            ← le contenu de chaque édition (écrit par l'agent)
build.py                            ← transforme les JSON en site (design fixe)
index.html                          ← dernière édition (générée)
archives/                           ← toutes les éditions (générées)
```

L'agent n'écrit que le JSON ; `build.py` se charge du design. Le site garde donc toujours le
même rendu, et les archives se construisent toutes seules.

---

## Mise en place (environ 15 minutes)

### Étape 1 — Créer le dépôt GitHub
1. Va sur https://github.com/new, nomme le dépôt `veille-ia` (public, ou privé si ton offre
   GitHub permet Pages en privé). Ne coche rien d'autre, puis clique sur **Create repository**.
2. Dans le dossier dézippé, ouvre un terminal et lance :
   ```bash
   git init -b main
   git add .
   git commit -m "Initialisation du Brief IA"
   git remote add origin https://github.com/<TON-PSEUDO>/veille-ia.git
   git push -u origin main
   ```
   ⚠️ Passe bien par git et pas par le glisser-déposer du site GitHub : le dossier `.claude`
   est caché, et le glisser-déposer risque de l'oublier.

### Étape 2 — Activer GitHub Pages
Dans le dépôt, va dans **Settings → Pages → Build and deployment**, choisis
**Source : Deploy from a branch**, puis **Branch : `main` / `(root)`** et clique sur **Save**.
Une ou deux minutes plus tard, le site est en ligne à
`https://<TON-PSEUDO>.github.io/veille-ia/`.

### Étape 3 — Tester la skill à la main
Installe Claude Code si ce n'est pas déjà fait (`npm install -g @anthropic-ai/claude-code`),
puis lance :
```bash
cd veille-ia
claude
```
Dans Claude Code, tape :
```
/veille-ia
```
L'agent fait la recherche, écrit `editions/<date-du-jour>.json`, reconstruit le site et le
pousse. Ouvre ton site pour vérifier. Si quelque chose ne te plaît pas, modifie `SKILL.md`,
puis commit et push.

### Étape 4 — Planifier l'exécution chaque matin
Toujours dans Claude Code, à la racine du dépôt :
```
/schedule tous les jours à 6h37 heure de Paris : exécute la skill /veille-ia de ce dépôt et pousse le résultat directement sur la branche main
```
Tu peux aussi passer par le web : https://claude.ai/code/routines, puis **New task**.
Choisis le dépôt `veille-ia`, colle le même texte comme consigne et règle le déclenchement sur
**Daily**.

Points à vérifier :
- **La branche** : par défaut, une tâche planifiée pousse sur une branche `claude/…`. La
  consigne doit dire « pousse sur main ». Si `main` est protégée sur GitHub, autorise ce push ou
  retire la protection.
- **L'heure** : une expression cron sans préfixe `CRON_TZ=` est en UTC. Évite les heures pile,
  qui peuvent partir avec quelques minutes de retard.
- **Le compte** : il faut un abonnement Claude Pro, Max, Team ou Enterprise, avec GitHub
  connecté à Claude.
- **Suivi** : `/schedule list` affiche tes tâches, et `/schedule run` lance une exécution tout de suite.

---

## Personnaliser
- **Thèmes et sources** : modifie l'étape 1 de `SKILL.md` (ajoute des sites, enlève des sujets).
- **Longueur** : modifie le nombre de sujets à l'étape 2.
- **Design** : la feuille de style se trouve en haut de `build.py` (variable `CSS`). Change par
  exemple `--accent` pour la couleur principale.
- **Prévisualiser en local** : lance `python3 build.py`, puis ouvre `index.html` dans ton navigateur.
