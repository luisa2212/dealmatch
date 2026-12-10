# Flujo de trabajo — DealMatch

Reglas acordadas para llevar control de cada cambio.

1. **Nada se sube directo a `main`.** Todo cambio (creación o modificación) va en una rama propia.
2. **Cada cambio es un commit** con mensaje [Conventional Commits](https://www.conventionalcommits.org/es/):
   `feat:`, `fix:`, `test:`, `docs:`, `chore:`, `refactor:`, `ci:`.
3. **Cada rama se integra mediante un Pull Request** hacia `main`. El PR describe qué cambia, qué tests lo cubren (IDs de `docs/tdd/`) y la evidencia rojo → verde.
4. **Nombres de rama:** `<tipo>/<iteracion-o-tema>`; ej. `chore/iteracion-0-entorno`, `feat/iteracion-1-catalogo`.
5. **TDD:** primero el commit `test:` con las pruebas en rojo, después el commit que las pone en verde. No se fusiona un PR con tests en rojo.
6. **Fuente de verdad:** `docs/requirements/` manda sobre `docs/tdd/` y `docs/design/`. Si un test contradice un requisito, se corrige el test.
7. **Secretos:** nunca en el repositorio. Solo `.env.example` con nombres de variables vacías.
