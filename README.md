# pdf-signature-imposer

Herramienta de linea de comandos para convertir un PDF normal en cuadernillos
imprimibles a doble cara. Esta pensada para practica de encuadernacion:
eliges cuantas hojas tendra cada cuadernillo, imprimes duplex, doblas, apilas y
coses.

No subas PDFs de libros al repositorio. Usa esta herramienta con archivos
locales que ya tengas permiso de imprimir.

## Instalacion

```powershell
python -m pip install .
```

Durante desarrollo tambien puedes ejecutarla sin instalar:

```powershell
$env:PYTHONPATH="src"
python -m pdf_signature_imposer --help
```

## Uso rapido

Un cuadernillo de `n` hojas contiene `4 * n` paginas del PDF. Por ejemplo,
`--sheets-per-signature 4` crea cuadernillos de 16 paginas.

```powershell
pdf-signature-imposer "entrada.pdf" --sheets-per-signature 4 --paper a4 --output "salida-cuadernillos.pdf" --split-signatures
```

Para el PDF local mencionado:

```powershell
pdf-signature-imposer "C:\Users\nnave\OneDrive - NM3E\Documentos - NM3E\08 - Investigación y desarrollo\Libros\Ogata - Ingenieria de Control Moderna 5ed.pdf" --sheets-per-signature 4 --paper a4 --output "output\ogata-cuadernillos.pdf" --split-signatures
```

Para probar solo el primer cuadernillo antes de imprimir el libro completo:

```powershell
pdf-signature-imposer "C:\Users\nnave\OneDrive - NM3E\Documentos - NM3E\08 - Investigación y desarrollo\Libros\Ogata - Ingenieria de Control Moderna 5ed.pdf" --sheets-per-signature 4 --paper a4 --from-page 1 --to-page 16 --output "output\ogata-prueba-16p.pdf" --split-signatures
```

## Como imprimir

1. Abre el PDF de salida.
2. Imprime a doble cara.
3. Usa orientacion horizontal si tu visor no la detecta automaticamente.
4. Selecciona volteo por borde corto.
5. Desactiva opciones tipo "booklet", "folleto" o "multiple pages per sheet" del driver: el PDF ya viene impuesto.
6. Si usaste `--split-signatures`, imprime cada archivo de `output/signatures/` por separado para poder doblar y coser cuadernillo por cuadernillo.

## Opciones utiles

```text
--sheets-per-signature N   Hojas fisicas por cuadernillo.
--paper a4                Papel final. Tambien: letter, legal, a3, source-spread.
--split-signatures        Escribe un PDF por cuadernillo ademas del combinado.
--margin POINTS           Margen dentro de cada media hoja. 72 puntos = 1 pulgada.
--gutter POINTS           Margen extra junto al doblez.
--no-scale-up             Nunca agranda paginas pequenas.
--from-page / --to-page   Rango de paginas para pruebas o impresiones parciales.
```

`source-spread` conserva el tamano original de pagina al doblar: produce una
hoja de salida del doble de ancho que la pagina fuente. Para impresoras
domesticas normalmente conviene `--paper a4` o `--paper letter`.

## Validacion local

```powershell
$env:PYTHONPATH="src"
python -m unittest discover -s tests
```

## Publicar en GitHub

Si `gh auth status` muestra una sesion valida, publica el proyecto en tu perfil:

```powershell
.\scripts\publish.ps1
```

Por defecto crea y empuja `NicoNavea/pdf-signature-imposer` como repositorio
publico. Puedes cambiarlo asi:

```powershell
.\scripts\publish.ps1 -RepoName otro-nombre -Visibility private
```
