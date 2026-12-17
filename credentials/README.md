# Credenciales de YouTube (no se suben)

Los secretos de la subida a YouTube **no están en este repositorio (es público)**. Viven en el repositorio **privado `jarebull88/houssembly-secrets`** (lo que usa la nube) o, en un ordenador propio, en una carpeta de Documentos:

- Mac / Linux: `~/Documents/houssembly-credentials/`
- Windows: `C:\Users\<usuario>\Documents\houssembly-credentials\`

Archivos de esa carpeta:

- `youtube-client.json`: el JSON del cliente OAuth «aplicación de escritorio» (proyecto de Google Cloud «houssembly»,
  YouTube Data API v3). Se descarga desde Google Cloud → APIs y servicios → Credenciales.
- `youtube-token.json`: el permiso que concede la cuenta (lo crea el script la primera vez, en el navegador). Es el archivo
  sensible: se puede borrar y volver a autorizar, o revocar en la cuenta de Google → Seguridad → Acceso de terceros.

El script busca la carpeta en este orden: la variable de entorno `YOUTUBE_CREDENTIALS_DIR`, la carpeta de Documentos de arriba
y, como último recurso, esta misma carpeta `credentials/` (en `.gitignore`: todo lo que haya aquí salvo este README).

Nunca pegar estos archivos en un chat, un issue ni un commit. Si se filtran, revocar el cliente en Google Cloud y crear otro.
Si Documentos se sincroniza con una nube (iCloud, OneDrive…), la copia también está allí.
