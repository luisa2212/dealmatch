// Series del historial por tienda (UI §6, DESIGN.md §8.5). Sin inventar puntos:
// solo se une un registro con el siguiente si el intervalo es "normal" para esa serie;
// un intervalo > 1.5 × la mediana se trata como hueco (criterio propuesto hasta D-01/D-09).

export function series(registros) {
  const porTienda = new Map()
  for (const r of registros) {
    if (!r.checked_at || r.price == null) continue
    const k = r.store?.id ?? r.store?.name
    if (!porTienda.has(k)) porTienda.set(k, { tienda: r.store?.name ?? 'Tienda', puntos: [] })
    porTienda.get(k).puntos.push({ t: new Date(r.checked_at).getTime(), precio: Number(r.price), r })
  }
  return [...porTienda.values()].map((s) => {
    s.puntos.sort((a, b) => a.t - b.t)
    s.tramos = tramos(s.puntos)
    return s
  })
}

export function tramos(puntos) {
  if (puntos.length < 2) return []
  const intervalos = puntos.slice(1).map((p, i) => p.t - puntos[i].t).sort((a, b) => a - b)
  const mediana = intervalos[Math.floor((intervalos.length - 1) / 2)]
  const limite = mediana * 1.5
  const res = []
  let actual = [puntos[0]]
  for (let i = 1; i < puntos.length; i++) {
    if (puntos[i].t - puntos[i - 1].t <= limite) actual.push(puntos[i])
    else { if (actual.length > 1) res.push(actual); actual = [puntos[i]] }
  }
  if (actual.length > 1) res.push(actual)
  return res
}
