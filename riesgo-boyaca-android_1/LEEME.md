# Riesgo Boyacá — dos formas de instalarlo

## 1. Como app web (5 minutos, sin compilar nada)

Es la vía rápida y la que recomiendo para probar con gente real.

1. Sube la carpeta `www/` a GitHub Pages, Netlify o cualquier hosting con HTTPS.
2. Ábrela en Chrome desde un Android.
3. Menú ⋮ → **Agregar a la pantalla principal**.

Queda con ícono propio, abre a pantalla completa sin barra del navegador,
funciona sin internet (los mapas sí necesitan conexión) y el GPS funciona.
Para actualizarla basta con volver a subir los archivos: a nadie hay que
pedirle que reinstale nada.

La ubicación **no funciona si abres el archivo directamente** desde el
celular sin servidor. Chrome exige HTTPS para dar acceso al GPS.

## 2. Como APK instalable

El proyecto Android completo ya está aquí. No necesitas Android Studio:

1. Crea un repositorio en GitHub y sube **todo** este contenido.
2. Ve a la pestaña **Actions** y deja correr "Construir APK" (unos 4 minutos).
3. Descarga el artefacto `riesgo-boyaca-apk`.

Si prefieres compilar en tu computador, abre esta carpeta con Android Studio
y dale Run.

### Antes de repartirlo

El APK que sale de Actions está firmado con la llave de depuración de Android.
Instala y funciona, pero:

- Android mostrará la advertencia de "origen desconocido" al instalarlo.
- No sirve para publicar en Google Play.

Para distribución real hay que generar una llave propia y firmar el APK con
ella. Si va a llegar a población en general, lo natural es que lo publique la
Gobernación o la alcaldía bajo su propia cuenta de desarrollador, no una
persona.

## Estructura

```
www/                     el visor (esto es lo que se publica como app web)
app/src/main/assets/www/ copia del visor que va dentro del APK
app/src/main/java/       el contenedor Android (una sola clase)
.github/workflows/       compilación automática del APK
```

Si cambias el visor, actualiza **las dos copias** de `www`.
