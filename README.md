# LECAA

**Lectura i Escriptura per a usuaris de Comunicació Augmentativa i Alternativa** · Edició 45.4 (18 de desembre de 2026)

LECAA és una aplicació web per practicar les bases del codi escrit en català. Inclou activitats de so inicial, rima, correspondència entre lletres i sons, lectura de paraules i construcció de paraules amb un teclat reduït. A «Lletra i so» i «Construeix la paraula», el botó «Activar teclat sencer» permet escriure la resposta amb tot el teclat. Totes les respostes es donen seleccionant, de manera que no cal respondre oralment. Es pot fer servir amb selecció directa, ratolí, lector ocular o un o dos commutadors.

LECAA és un recurs complementari. No és un mètode complet d'ensenyament de la lectura i l'escriptura, ni substitueix la intervenció educativa, la lectura compartida, l'escriptura amb finalitats comunicatives o el treball de vocabulari i comprensió. Com a aplicació, no compta amb evidència pròpia, però el seu disseny s'ha basat en tota l'evidència científica disponible en el moment de la seva creació, que es resumeix a la [Guia i Marc Teòric](docs/GUIA-I-MARC-TEORIC.md).

L'aplicació s'ha creat des de la Unitat de Tècniques Augmentatives de Comunicació (UTAC) amb eines d'intel·ligència artificial.

## Com fer-la servir

- **En línia:** https://utacub.github.io/lecaa/

La versió en línia es genera a partir d'un fitxer HTML únic que porta incorporats totes les imatges, els àudios, les animacions i les fonts. Com que GitHub no admet fitxers de més de 100 MB, [`eines/separa_recursos.py`](eines/separa_recursos.py) en separa els recursos, i després [`eines/afegeix_pwa.py`](eines/afegeix_pwa.py) la fa instal·lable com a aplicació (PWA) i utilitzable sense connexió. Aquest pas aplica també els ajustos de disposició i focus de [`eines/ajusta_compatibilitat.py`](eines/ajusta_compatibilitat.py).

### Instal·lar-la i fer-la servir sense connexió

El botó «Instal·lar» de la pàgina inicial obre una finestra que indica quant ocupa LECAA (uns 154 MB entre imatges, sons i veus, vídeos i el programa).

- **Chrome i Edge.** El botó «Instal·la» de la finestra instal·la l'aplicació i descarrega totes les imatges, els sons i els vídeos al dispositiu. Mentre es descarreguen, la finestra mostra un avís perquè no es tanqui LECAA ni es desconnecti el dispositiu, una barra de progrés i els MB que ja s'han descarregat.
- **iPad i iPhone.** La finestra explica com afegir LECAA a la pantalla d'inici. Després cal obrir LECAA des de la pantalla d'inici amb connexió a Internet: la primera vegada s'hi obre la mateixa finestra i s'hi descarrega tot. Cal fer-ho des de l'aplicació de la pantalla d'inici, perquè té l'emmagatzematge separat de Safari.

Si la descàrrega s'atura (perquè es perd la connexió, es tanca LECAA o es prem «Atura la descàrrega»), la vegada següent continua on s'havia quedat, sense tornar a baixar el que ja hi ha. Si la connexió torna mentre LECAA és oberta, continua sola. Visitar la web sense instal·lar-la no descarrega res de més. El peu de la pantalla d'adult mostra el progrés i, quan tot és al dispositiu, «Disponible sense connexió».

`afegeix_pwa.py` escriu `pwa-fitxers.json`, amb la llista de fitxers i la mida de cadascun. La pàgina els descarrega amb `lecaa-pwa.js` i el treballador de servei (`sw.js`) els serveix quan no hi ha connexió. Els canvis i les comprovacions són a [`historial/Correccions_PWA_2026-11-21.md`](historial/Correccions_PWA_2026-11-21.md).

### Teclat sencer

A «Lletra i so» i «Construeix la paraula» hi ha el botó «Activar teclat sencer». Quan s'activa, el botó queda premut i diu «Desactivar teclat sencer», i les opcions o el teclat reduït deixen lloc a l'escriptura amb tot el teclat:

- Amb selecció directa o ratolí, s'escriu amb el teclat físic, si n'hi ha, o amb el teclat en pantalla del dispositiu.
- Amb encercament o lector ocular, apareix un teclat de LECAA en pantalla. L'encercament passa primer per blocs, després per files i després per tecles.

L'opció es desa per a cada alumne i per a cada activitat per separat. També es pot canviar a Opcions avançades › Pla, on el selector «Teclat en pantalla» permet triar el teclat de LECAA o el del sistema. Els canvis i les comprovacions són a [`historial/Canvis_v45.2_2026-10-29.md`](historial/Canvis_v45.2_2026-10-29.md).

### Lector ocular i encercament

Amb qualsevol forma d'accés, l'alumne pot respondre des que apareix l'activitat, sense esperar que es diguin totes les opcions. A Opcions avançades › Presentació es pot obligar a escoltar-ho tot abans de respondre.

A Opcions avançades › Accés:

- Amb lector ocular hi ha una cel·la de descans, de posició i mida configurables. Quan l'alumne hi fixa la mirada, la mirada deixa de seleccionar fins que s'hi torna a fixar.
- El temps de selecció es pot mostrar amb una capa semitransparent que creix d'esquerra a dreta, amb el marc de selecció, o amb tots dos.
- La pista auditiva en enfocar cada element està desactivada per defecte.

Els canvis i les comprovacions són a [`historial/Canvis_v45.4_2026-12-18.md`](historial/Canvis_v45.4_2026-12-18.md).

## Dades i privacitat

Els perfils, el progrés, les fotografies i els àudios personalitzats es desen només al navegador del dispositiu. LECAA no els envia a cap servidor, no té comptes en línia i no sincronitza dades entre dispositius. A l'iPad i l'iPhone, l'aplicació instal·lada desa les dades a part de Safari. Per canviar de dispositiu, de navegador o de manera d'obrir l'aplicació, cal exportar una còpia de seguretat des de l'aplicació i importar-la a l'altre lloc. Aquesta còpia conté dades personals i s'ha de conservar en privat.

Cada perfil té una contrasenya per entrar a la zona d'adult. Si s'oblida, l'enllaç «He oblidat la contrasenya» permet posar-ne una de nova després de resoldre una multiplicació de dues xifres. Aquesta contrasenya serveix perquè l'alumne no entri sol a la zona d'adult; no protegeix les dades d'un adult que tingui el dispositiu.

## Contingut del repositori

| Carpeta | Contingut |
|---|---|
| [`docs/`](docs/) | Guia i marc teòric, instruccions (LLEGEIX-ME), fonts i llicències, i sumes de comprovació de l'edició 45. |
| [`index.html`](index.html), [`recursos/`](recursos/) | Versió en línia de l'aplicació. |
| [`eines/`](eines/) | Scripts que generen la versió en línia a partir del fitxer únic, i el que aplica els canvis de l'edició 45.4. |
| [`historial/`](historial/) | Canvis i verificacions de les edicions 42 a 45.4, auditoria de l'edició 41 i indicacions de les il·lustracions. |

## Llicència

Copyright © UTAC (Unitat de Tècniques Augmentatives de Comunicació).

El codi de LECAA és programari lliure: es distribueix amb la llicència **GNU General Public License 3.0 o posterior** (GPL-3.0-or-later), que és al fitxer [`LICENSE`](LICENSE). Es pot fer servir, estudiar, modificar i redistribuir; les versions modificades que es distribueixin s'han de publicar amb la mateixa llicència i amb el codi font, i s'han de conservar els avisos d'autoria.

Els continguts propis (il·lustracions, animacions, locucions, activitats i textos de la guia) tenen la llicència **Creative Commons Reconeixement-NoComercial-CompartirIgual 4.0** (CC BY-NC-SA 4.0), que és al fitxer [`LICENSE-CONTINGUTS.md`](LICENSE-CONTINGUTS.md). Cal citar «LECAA, UTAC (Unitat de Tècniques Augmentatives de Comunicació)», no se'n permet l'ús comercial i les adaptacions s'han de compartir amb la mateixa llicència. Els logotips i els recursos de tercers en queden fora, com s'explica en aquell fitxer.

Les atribucions i les llicències dels components de tercers (pictogrames d'ARASAAC, fonts tipogràfiques i logotips institucionals) es detallen a [FONTS-I-LLICENCIES.txt](docs/FONTS-I-LLICENCIES.txt).
