# Credenciales de YouTube (no se suben)

Esta carpeta guarda los secretos de la subida a YouTube. **Todo lo que hay aquí, salvo este README, está en `.gitignore`.**

- `youtube-client.json`: el JSON del cliente OAuth «aplicación de escritorio» (proyecto de Google Cloud «houssembly»,
  YouTube Data API v3). Se descarga desde Google Cloud → APIs y servicios → Credenciales.
- `youtube-token.json`: el permiso que concede tu cuenta (lo crea el script la primera vez, en tu navegador). Se puede borrar
  y volver a autorizar.

Nunca pegar estos archivos en un chat, un issue ni un commit. Si se filtran, revocar el cliente en Google Cloud y crear otro.
