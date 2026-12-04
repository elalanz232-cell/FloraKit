import requests

# 1. Verificar el place_id correcto de Argentina
respuesta = requests.get(
    "https://api.inaturalist.org/v1/places/autocomplete",
    params={"q": "Argentina"}
)
print("=== Búsqueda de 'Argentina' como lugar ===")
for lugar in respuesta.json()["results"][:5]:
    print(f"  id: {lugar['id']}  -  nombre: {lugar['display_name']}")

print()

# 2. Probar buscar observaciones de Ceibo SIN filtro de calidad, para ver cuántas hay en total
respuesta2 = requests.get(
    "https://api.inaturalist.org/v1/observations",
    params={"taxon_name": "Erythrina crista-galli", "place_id": 6793, "photos": "true"}
)
datos2 = respuesta2.json()
print("=== Observaciones de Ceibo (place_id=6793, sin exigir research grade) ===")
print("Total encontradas:", datos2.get("total_results"))