import { describe, expect, it } from 'vitest';
import { buildMetadata, channelKeywords, planPlaylist, credentialDirs, findCredentialDir, parseAuthPaste, parseClient, parseYoutubeTxt, videoFiles } from '../scripts/youtube-lib';

const TXT = 'IKEA LACK, Side table <white> (305.147.91) | Assembly guide\n\nStep-by-step 3D assembly.\n\nInteractive guide: https://houssembly.com/en/x/\n';

describe('subida a YouTube (parte pura)', () => {
  it('busca las credenciales en orden: variable, Documentos, repositorio', () => {
    const d = credentialDirs({ YOUTUBE_CREDENTIALS_DIR: '/x' }, '/home/j', '/repo');
    expect(d).toEqual(['/x', '/houssembly-secrets', '/home/j/Documents/houssembly-credentials', '/repo/credentials']);
    expect(credentialDirs({}, '/home/j', '/repo')).toHaveLength(3);
    expect(findCredentialDir(d, p => p.startsWith('/home/j'))).toBe('/home/j/Documents/houssembly-credentials');
    expect(findCredentialDir(d, p => p.includes('secrets'))).toBe('/houssembly-secrets');
    expect(findCredentialDir(d, () => false)).toBeUndefined();
  });
  it('lee el cliente de escritorio y rechaza otros tipos', () => {
    const c = parseClient(JSON.stringify({ installed: { client_id: 'a', client_secret: 'b' } }));
    expect(c.token_uri).toContain('oauth2.googleapis.com');
    expect(() => parseClient(JSON.stringify({ web: {} }))).toThrow(/escritorio/);
    expect(() => parseClient(JSON.stringify({ installed: { client_id: 'a' } }))).toThrow(/client_secret/);
  });
  it('separa título y descripción y quita los < >', () => {
    const r = parseYoutubeTxt(TXT);
    expect(r.title).toBe('IKEA LACK, Side table white (305.147.91) | Assembly guide');
    expect(r.description.startsWith('Step-by-step')).toBe(true);
    expect(parseYoutubeTxt('x'.repeat(150) + '\n\nd').title).toHaveLength(100);
    expect(() => parseYoutubeTxt('\n\nd')).toThrow();
  });
  it('sube en privado por defecto, en el idioma del vídeo y sin ser para niños', () => {
    const m = buildMetadata(TXT, { id: 'ikea-30514791', lang: 'en', reference: '305.147.91', name: 'LACK' });
    expect(m.status).toMatchObject({ privacyStatus: 'private', selfDeclaredMadeForKids: false });
    expect(m.snippet.defaultLanguage).toBe('en');
    expect(m.snippet.tags).toContain('LACK');
    expect(buildMetadata(TXT, { id: 'a', lang: 'en', reference: '1', name: 'N' }, 'unlisted').status.privacyStatus).toBe('unlisted');
  });
  it('rutas de los archivos del vídeo', () => {
    expect(videoFiles('video', 'ikea-1', 'en', 'assembly').thumb).toBe('video/ikea-1/en/thumbnail.jpg');
  });
  it('saca el código de lo que pega el usuario', () => {
    expect(parseAuthPaste('http://127.0.0.1:8085/?state=ab&code=4%2F0AxYz&scope=x')).toEqual({ code: '4/0AxYz', state: 'ab' });
    expect(parseAuthPaste('code=4/0AxYz&scope=x').code).toBe('4/0AxYz');
    expect(parseAuthPaste(' 4/0AxYz ').code).toBe('4/0AxYz');
    expect(() => parseAuthPaste('http://127.0.0.1:8085/?error=access_denied')).toThrow(/access_denied/);
    expect(() => parseAuthPaste('http://127.0.0.1:8085/')).toThrow(/code=/);
  });
  it('palabras clave del canal con comillas para las frases', () => {
    expect(channelKeywords('ikea assembly, lack , 3D')).toBe('"ikea assembly" lack 3D');
    expect(channelKeywords('')).toBe('');
  });
  it('solo añade a la lista los vídeos que faltan', () => {
    expect(planPlaylist(['a', 'b'], ['b', 'c', 'c', 'd'])).toEqual(['c', 'd']);
    expect(planPlaylist([], [])).toEqual([]);
  });
});
