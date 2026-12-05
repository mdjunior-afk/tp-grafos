import json
from pathlib import Path

RAW_DIR = Path("data/raw")
OUT_DIR = Path("data/gold")


def merge_jsons(pattern: str, output_path: Path, key: str = "number") -> None:
    """Junta todos os arquivos que casam com `pattern` em um único JSON.

    Remove duplicatas pelo campo `key` (ex.: o mesmo item aparecendo em
    dois meses). Se houver duplicata, mantém a versão do arquivo mais recente.
    """
    arquivos = sorted(RAW_DIR.glob(pattern))  # ordem cronológica pelo nome
    if not arquivos:
        print(f"Nenhum arquivo encontrado para o padrão '{pattern}' em {RAW_DIR}")
        return

    merged = {}   # number -> registro (dedup)
    sem_chave = []  # registros sem o campo `key`, para não perdê-los

    for arq in arquivos:
        with open(arq, "r", encoding="utf-8") as f:
            dados = json.load(f)

        if isinstance(dados, dict):  # caso algum arquivo venha como objeto único
            dados = [dados]

        for item in dados:
            if key in item:
                merged[item[key]] = item  # o mais recente sobrescreve
            else:
                sem_chave.append(item)

        print(f"{arq.name}: {len(dados)} registros")

    resultado = list(merged.values()) + sem_chave
    resultado.sort(key=lambda x: x.get(key, 0))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=2)

    print(f"-> {output_path}: {len(resultado)} registros no total\n")


if __name__ == "__main__":
    merge_jsons("*_issue.json", OUT_DIR / "issues_all.json")
    merge_jsons("*_pr.json", OUT_DIR / "prs_all.json")