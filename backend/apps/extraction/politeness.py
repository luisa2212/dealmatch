"""Cliente HTTP respetuoso (RNF-10): robots, pausa mínima, tope de solicitudes,
sin reintentos agresivos ante 429/503 y agente de usuario honesto. Sin ORM."""
import time
from dataclasses import dataclass
from urllib.robotparser import RobotFileParser


@dataclass
class Response:
    status: int
    text: str


class StopStore(Exception):
    """Detener esta tienda en esta ejecución (límite alcanzado o el sitio pidió bajar el ritmo)."""


class PoliteClient:
    def __init__(self, *, transport, delay_seconds, max_requests, user_agent, robots_txt=None,
                 clock=time.monotonic, sleep=time.sleep):
        if not (user_agent or "").strip():
            raise ValueError("Se requiere un agente de usuario identificable (T-EXT-025).")
        self.transport, self.delay, self.max = transport, delay_seconds, max_requests
        self.user_agent, self.clock, self.sleep = user_agent.strip(), clock, sleep
        self.count, self._ultimo = 0, None
        self._robots = None
        if robots_txt is not None:
            self._robots = RobotFileParser()
            self._robots.parse(robots_txt.splitlines())

    def allowed(self, url) -> bool:
        return self._robots is None or self._robots.can_fetch(self.user_agent, url)

    def _turno(self):
        if self.count >= self.max:
            raise StopStore(f"máximo de {self.max} solicitudes alcanzado")
        if self._ultimo is not None:
            espera = self.delay - (self.clock() - self._ultimo)
            if espera > 0:
                self.sleep(espera)
        self.count += 1

    def get(self, url):
        if not self.allowed(url):
            return None
        self._turno()
        r = self.transport(url, {"User-Agent": self.user_agent})
        self._ultimo = self.clock()
        if r.status in (429, 503):
            raise StopStore(f"el sitio respondió {r.status}: se detiene la tienda sin reintentar")
        if r.status >= 400:
            raise StopStore(f"el sitio respondió {r.status}")
        return r

    def render(self, url, renderer):
        """Misma política para páginas que requieren navegador."""
        if not self.allowed(url):
            return None
        self._turno()
        html = renderer(url)
        self._ultimo = self.clock()
        return html
