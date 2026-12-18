# Edició 45.4: lector ocular i encercament

Data: 18 de desembre de 2026. Són els mateixos canvis de LECAA Cast 0.6.14 i 0.6.15, portats a LECAA en català.

## Problema

Una professional que acompanya infants que fan servir lector ocular va explicar dues dificultats:

- alguns infants necessiten canviar la posició i la mida de la cel·la de descans;
- alguns es frustren perquè saben la resposta però no poden respondre fins que s'han dit totes les opcions.

## Canvis

### Respondre des del principi

- Amb qualsevol forma d'accés, l'alumne pot respondre des que apareix l'activitat. La locució s'interromp quan respon.
- Amb encercament, mentre es diuen les opcions, prémer el commutador selecciona l'opció que s'està dient. Si es prem durant l'enunciat, la locució s'atura i comença l'encercament.
- Opcions avançades › Presentació té l'opció nova «Obligar a escoltar tot l'enunciat i totes les opcions abans de respondre», desactivada per defecte. Si s'activa, no es pot seleccionar res fins que s'acaba la presentació, com abans.
- El registre de cada resposta anota si s'ha respost abans d'acabar la presentació (`early`) i si calia esperar (`waitPresentation`).

### Lector ocular amb temps de fixació

- Si la mirada ja és sobre una cel·la quan es pot seleccionar, la fixació comença sense haver de sortir-ne i tornar-hi.
- «Marge en sortir de la cel·la» (0,2 s per defecte): si la mirada surt un instant de la cel·la i hi torna, la fixació continua on era.
- «Temps de fixació als botons de control»: un temps propi per a «Repetir», «Pausa», «Ajuda» i «Acabar». 0 = el mateix que a les respostes.
- «Pausa després de seleccionar» només bloqueja la cel·la que s'acaba de seleccionar. Les altres es poden seleccionar de seguida.
- Les tecles per escriure són més grans (teclat reduït i teclat sencer).

### Cel·la de descans

- Només amb lector ocular (amb temps de fixació o amb commutador). Apareix per defecte quan es tria un accés amb la mirada, i es pot treure.
- És activa: quan l'alumne hi fixa la mirada (o la mira i prem el commutador), la mirada deixa de seleccionar i diu «Continuar». Per continuar, s'hi torna a fixar la mirada.
- Se'n pot triar la posició (sis llocs) i la mida (petita, mitjana, gran). Té l'estil dels botons de l'aplicació i les franges de color continuen per sota.
- El temps de descans s'anota al registre de la resposta (`restMs`) i l'ajuda automàtica no avança mentre dura.

### Indicador de temps i marc de selecció

- El temps de selecció es pot veure amb una capa semitransparent que creix d'esquerra a dreta sobre la cel·la i es completa quan s'acaba el temps. Funciona amb la mirada i amb l'encercament automàtic o d'un commutador pas a pas.
- El color de la capa es tria entre sis colors de la paleta de l'aplicació.
- El marc de selecció i la capa són opcionals i es poden mostrar per separat o junts. Per defecte, l'encercament mostra només el marc i la mirada amb temps de fixació només la capa. En canviar de forma d'accés es recupera el valor per defecte.

### Pista auditiva

- «Pista auditiva en enfocar cada element» passa a estar desactivada per defecte i també s'ofereix amb lector ocular. Desactivada, no es diu res fins que l'alumne selecciona. Activada, es diu el nom de l'opció o del botó enfocat.
- Als perfils que ja existien, l'opció es desactiva una sola vegada en obrir aquesta edició, i queda anotat a l'historial del perfil. Després es respecta el que triï l'adult.

## Fitxers

- `eines/canvis_v45.4.py` aplica tots els canvis a `index.html`. La primera part és el mateix codi que a LECAA Cast; la segona, el que és propi de LECAA en català (textos, opcions i les activitats `runChoice` i `runBuild`).
- Després s'ha executat `eines/afegeix_pwa.py`, que renova `sw.js` i `pwa-fitxers.json`.
- Opcions noves del perfil: `pres.waitPresentation`; `access.dwellGrace`, `dwellCtl`, `restCell`, `restPos`, `restSize`, `fillColor`, `frame`, `fill`. A `restCell`, `frame` i `fill`, `null` vol dir el valor per defecte de la forma d'accés.

## Comprovacions (Chromium, Linux)

La mirada s'ha simulat amb el ratolí i els commutadors amb el teclat, amb el perfil de mostra. Cap comprovació ha donat errors de JavaScript ni de la política CSP.

- Resposta durant l'enunciat amb selecció directa, a les cinc activitats; resposta incorrecta anticipada seguida de l'ajuda; pausa i represa durant la presentació.
- Amb l'opció d'esperar, les seleccions s'ignoren fins al final de la presentació.
- Fixació: marge en sortir de la cel·la, cancel·lació en una sortida llarga, i selecció sense moure la mirada quan s'acaba la presentació.
- Encercament: seleccionar l'opció que s'està dient, saltar l'enunciat, i dos commutadors.
- Cel·la de descans: activar-la i desactivar-la amb la fixació i amb el commutador, cap selecció mentre dura, temps anotat, i 36 combinacions de posició, mida i activitat a 1024×768, 1366×768 i 768×1024 sense superposicions.
- Pausa només a la mateixa cel·la, capa i marc segons les opcions, color de la capa, pista auditiva activada i desactivada.
- Opcions d'accés per a cada forma d'accés, valors per defecte, i la regla que sempre queda el marc o la capa.
- Mida de les tecles amb la mirada a sis mides de pantalla.
- Pas dels perfils anteriors.

## Límits

- Només s'ha provat amb Chromium. No s'ha provat amb un lector ocular ni amb commutadors reals, ni amb Safari o un iPad.
- Només canvia la versió en línia. El fitxer HTML únic no s'ha regenerat.
- Després d'un error, mentre el guia dona l'ajuda, encara no es pot respondre. Tampoc mentre es repeteix l'enunciat amb «Repetir».
