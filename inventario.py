import json
from pathlib import Path
from typing import TypedDict


class Inventario(TypedDict):
    Pocao: int
    Cinballs: int
    coletados: list[str]


ARQUIVO_INVENTARIO = Path(__file__).resolve().with_name("inventario.json")


def carregar_inventario() -> Inventario:
    if not ARQUIVO_INVENTARIO.exists():
        return {"Pocao": 3, "Cinballs": 5, "coletados": []}

    with ARQUIVO_INVENTARIO.open(encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    if not isinstance(dados, dict):
        raise ValueError(f"Formato inválido em {ARQUIVO_INVENTARIO}")

    pocao = dados.get("Pocao")
    cinballs = dados.get("Cinballs")
    coletados = dados.get("coletados", [])

    if not isinstance(pocao, int) or isinstance(pocao, bool) or pocao < 0:
        raise ValueError(f"Quantidade de poções inválida em {ARQUIVO_INVENTARIO}")
    if not isinstance(cinballs, int) or isinstance(cinballs, bool) or cinballs < 0:
        raise ValueError(f"Quantidade de Cinballs inválida em {ARQUIVO_INVENTARIO}")
    if not isinstance(coletados, list) or not all(
        isinstance(item_id, str) for item_id in coletados
    ):
        raise ValueError(f"Lista de itens coletados inválida em {ARQUIVO_INVENTARIO}")

    return {"Pocao": pocao, "Cinballs": cinballs, "coletados": coletados}


def salvar_inventario(inventario: Inventario) -> None:
    dados = {
        "Pocao": inventario["Pocao"],
        "Cinballs": inventario["Cinballs"],
        "coletados": inventario["coletados"],
    }

    with ARQUIVO_INVENTARIO.open("w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, ensure_ascii=False, indent=2)


def reiniciar_inventario() -> None:
    salvar_inventario({"Pocao": 3, "Cinballs": 5, "coletados": []})
