import { describe, expect, it } from 'vitest';
import { validateRequest } from '../src/requestValidation';

const ok = { email: 'Ana@Ejemplo.com ', url: 'https://www.ikea.com/es/es/p/kallax-estanteria-blanco-80275887/', lang: 'fr', consent: true, website: '' };

describe('petición de producto (formulario de la portada)', () => {
  it('acepta email y enlace válidos y normaliza el email', () => {
    const r = validateRequest(ok);
    expect(r).toEqual({ ok: true, value: { email: 'ana@ejemplo.com', url: ok.url, lang: 'fr' } });
  });
  it('sin consentimiento, sin email válido o sin enlace válido no pasa', () => {
    expect(validateRequest({ ...ok, consent: false }).ok).toBe(false);
    expect(validateRequest({ ...ok, email: 'ana@' }).ok).toBe(false);
    expect(validateRequest({ ...ok, url: 'kallax' }).ok).toBe(false);
    expect(validateRequest({ ...ok, url: 'javascript:alert(1)' }).ok).toBe(false);
    expect(validateRequest({ ...ok, url: 'ftp://ikea.com/x' }).ok).toBe(false);
    expect(validateRequest({ ...ok, url: 'http://localhost/x' }).ok).toBe(false);
    expect(validateRequest(null).ok).toBe(false);
  });
  it('el campo oculto relleno es un bot', () => {
    expect(validateRequest({ ...ok, website: 'http://spam.example' })).toEqual({ ok: false, error: 'spam' });
  });
  it('limita la longitud y usa español si el idioma no existe', () => {
    expect(validateRequest({ ...ok, url: 'https://ikea.com/' + 'a'.repeat(600) }).ok).toBe(false);
    const r = validateRequest({ ...ok, lang: 'xx' });
    expect(r.ok && r.value.lang).toBe('es');
  });
});
