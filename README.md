# Maison Breval - Projet Proxmox VE 4 SRC 3

## Membres du groupe
- Pelix Emmanuval
- Rayan Kaci
- Sacha Carton

## Cas 5 : Maison Breval

Infrastructure de caisse hautement disponible avec :
- Deux noeuds Proxmox VE : pve et pve2
- Un QDevice et un stockage NFS partage
- VM 510 : breval-caisse (Nginx)
- CT 511 : breval-stock (MariaDB)
- VM 512 : test de restauration
- VM 513 : deploiement automatique
- Template 100 : Debian Cloud-Init

## Contenu de l'archive

cluster/       : configuration Corosync
stockage/      : stockages NFS
ha/            : ressources et regles HA
sauvegardes/   : sauvegardes planifiees
invites/       : configurations VM et LXC
reseau/        : interfaces des deux noeuds
pare-feu/      : regles de filtrage
permissions/   : roles et ACL
cloud-init/    : configuration Cloud-Init
scripts/       : automatisation API en Python

## Resultats des tests

- Basculement HA : 212 secondes observees
- Restauration VM : 18,194 secondes hors demarrage
- Deploiement API : 21,6 secondes hors finalisation Cloud-Init
- Sauvegardes 510 et 511 : TASK OK
- Tests des restrictions reseau et des roles effectues

## Securite

Le script utilise un token API dedie charge depuis un fichier
JSON externe, non fourni dans cette archive.

Les champs de mot de passe Cloud-Init et les cles SSH ont ete
retirees des copies des configurations des invites.

Le deploiement necessite un token valide configure localement.
Ne pas relancer le script tant que son identifiant VM cible
est deja utilise.

Cette archive documente le laboratoire et ne doit pas etre
reinjectee directement dans un cluster en production.
