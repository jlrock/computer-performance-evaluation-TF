#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""Trabalho final de Avaliacao de Desempenho - UECE (2026.2).

Modelo de plataforma IoT baseada em Fog, conforme a Figura 2 do enunciado.

Requisitos:
    python -m pip install line-solver pandas matplotlib numpy

Execucao:
    python trab_final_line_solver.py
    python trab_final_line_solver.py --samples 1000000 --seed 20261128
    python trab_final_line_solver.py --scenario q1
    python trab_final_line_solver.py --scenario q2

O programa usa:
    * MVA com method='qna' para a analise aproximada da rede aberta;
    * LDES para simulacao de eventos discretos;
    * avg_table() para obter QLen por estacao e classe.

Observacao de modelagem da Q2:
    O enunciado nao informa quais nos Fog recebem os quatro fluxos novos.
    Para tornar o modelo reproduzivel, C2 entra em Fog_1 e Fog_2 (lambda=5
    em cada um), e C3 entra em Fog_3 e Fog_4 (lambda=4 em cada um).
    Todos os nos Fog atendem C2 com mu=40 e C3 com mu=50. A taxa de servico
    dos nos Cloud e A_F permanece 200 para as tres classes.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Dict, Iterable, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

try:
    import line_solver
    from line_solver import (
        Network,
        Source,
        Queue,
        Delay,
        Sink,
        OpenClass,
        Exp,
        SchedStrategy,
    )
    from line_solver.solvers import MVA, LDES
except ImportError as exc:  # pragma: no cover - depends on user environment
    raise SystemExit(
        "Nao foi possivel importar LINE Solver. Instale-o com:\n"
        "    python -m pip install line-solver\n\n"
        f"Detalhe: {exc}"
    ) from exc


# ---------------------------- PARAMETROS BASE ---------------------------- #
N_FOG = 10
MU_C1 = np.array([25, 26, 25, 24, 26, 27, 25, 25, 24, 26], dtype=float)
MU_CLOUD = 200.0
MU_AF = 200.0
P_FOG_TO_AF = 0.5
Q_CLOUD_TO_EACH_FOG = 0.05
X_VALUES = range(1, 11)
FOG_NAMES = [f"Fog_{i + 1}" for i in range(N_FOG)]
CLOUD_NAME = "Cloud"
AF_NAME = "A_F"
SOURCE_NAME = "External"
SINK_NAME = "Exit"


# ----------------------------- CONSTRUCAO -------------------------------- #
def build_model(scenario: str, x: int):
    """Cria a rede aberta LINE para um cenario de carga.

    Args:
        scenario: 'q1' ou 'q2'.
        x: taxa externa individual de cada fluxo C1 (1, ..., 10).

    Returns:
        (model, job_classes, external_rates)
    """
    if scenario not in {"q1", "q2"}:
        raise ValueError("scenario deve ser 'q1' ou 'q2'.")
    if x not in X_VALUES:
        raise ValueError("x deve ser um inteiro entre 1 e 10.")

    model = Network(f"Fog_IoT_{scenario.upper()}_x{x}")
    source = Source(model, SOURCE_NAME)
    fog = [Queue(model, name, SchedStrategy.FCFS) for name in FOG_NAMES]
    cloud = Delay(model, CLOUD_NAME)
    af = Delay(model, AF_NAME)
    sink = Sink(model, SINK_NAME)

    # Classes abertas e suas taxas externas totais.
    c1 = OpenClass(model, "C1")
    classes = {"C1": c1}
    external_rates = {"C1": float(N_FOG * x)}

    if scenario == "q2":
        c2 = OpenClass(model, "C2")
        c3 = OpenClass(model, "C3")
        classes.update({"C2": c2, "C3": c3})
        external_rates.update({"C2": 10.0, "C3": 8.0})

    # Processos de chegada externos: cada classe tem fluxo Poisson.
    for class_name, job_class in classes.items():
        source.set_arrival(job_class, Exp(external_rates[class_name]))

    # Servicos nas dez filas Fog. A distribuicao e exponencial.
    for i, node in enumerate(fog):
        node.set_service(c1, Exp(float(MU_C1[i])))
        if scenario == "q2":
            node.set_service(classes["C2"], Exp(40.0))
            node.set_service(classes["C3"], Exp(50.0))

    # Cloud e A&F sao nos Delay (servidores infinitos) para cada classe.
    for job_class in classes.values():
        cloud.set_service(job_class, Exp(MU_CLOUD))
        af.set_service(job_class, Exp(MU_AF))

    # Matriz de roteamento por classe.
    P = model.init_routing_matrix()

    # C1: dez fluxos de taxa x, um para cada no Fog. Representamos os dez
    # fluxos por uma chegada agregada 10*x dividida igualmente (0.1).
    for node in fog:
        P.add_route(c1, source, node, 1.0 / N_FOG)

    # Q1: somente C1. Q2: tambem entram C2 e C3 com os fluxos adicionais.
    if scenario == "q2":
        # Hipotese explicita: C2 tem dois fluxos em Fog_1 e Fog_2.
        P.add_route(classes["C2"], source, fog[0], 0.5)
        P.add_route(classes["C2"], source, fog[1], 0.5)

        # Hipotese explicita: C3 tem dois fluxos em Fog_3 e Fog_4.
        P.add_route(classes["C3"], source, fog[2], 0.5)
        P.add_route(classes["C3"], source, fog[3], 0.5)

    for job_class in classes.values():
        # Ao sair do Fog_i: p_i vai para A&F; (1-p_i) vai para Cloud.
        for node in fog:
            P.add_route(job_class, node, af, P_FOG_TO_AF)
            P.add_route(job_class, node, cloud, 1.0 - P_FOG_TO_AF)

        # Ao sair do Cloud: q_i retorna ao Fog_i; o restante segue ao A&F.
        for node in fog:
            P.add_route(job_class, cloud, node, Q_CLOUD_TO_EACH_FOG)
        probability_to_af = 1.0 - N_FOG * Q_CLOUD_TO_EACH_FOG
        P.add_route(job_class, cloud, af, probability_to_af)

        # A&F e o ultimo estagio antes da saida do sistema.
        P.add_route(job_class, af, sink, 1.0)

    model.link(P)
    return model, classes, external_rates


# --------------------------- POS-PROCESSAMENTO --------------------------- #
def get_average_table(solver) -> pd.DataFrame:
    """Obtem as metricas por no e por classe diretamente do LINE Solver.

    Prioriza avg_node_table(), cuja tabela possui a coluna Node
    necessaria para calcular L e L_fog.
    """
    method_names = [
        "avg_node_table",
        "get_avg_node_table",
        "getAvgNodeTable",
        "avgNodeTable",
    ]

    raw_table = None
    used_method = None

    for method_name in method_names:
        method = getattr(solver, method_name, None)
        if callable(method):
            raw_table = method()
            used_method = method_name
            break

    if raw_table is None:
        raise RuntimeError(
            "O solver nao disponibilizou nenhum metodo para obter "
            "a tabela de metricas por no. Metodos procurados: "
            + ", ".join(method_names)
        )

    if isinstance(raw_table, pd.DataFrame):
        table = raw_table.copy()
    elif isinstance(getattr(raw_table, "data", None), pd.DataFrame):
        table = raw_table.data.copy()
    else:
        raise RuntimeError(
            "Formato inesperado retornado pelo LINE Solver. "
            f"Metodo: {used_method}; tipo: {type(raw_table).__name__}; "
            f"representacao: {raw_table!r}"
        )

    if "Node" not in table.columns and "Station" in table.columns:
        table = table.rename(columns={"Station": "Node"})

    required_columns = {"Node", "JobClass", "QLen"}
    missing_columns = required_columns - set(table.columns)
    if missing_columns:
        raise RuntimeError(
            "A tabela do LINE Solver nao possui todas as colunas "
            "necessarias. "
            f"Metodo utilizado: {used_method}. "
            f"Colunas ausentes: {sorted(missing_columns)}. "
            f"Colunas recebidas: {list(table.columns)}."
        )

    return table


def summarize_table(
    table: pd.DataFrame,
    scenario: str,
    x: int,
    method: str,
    external_rates: Dict[str, float],
) -> Dict[str, float]:
    # Calcula L, L_fog e T global e as metricas por classe
    in_system = ~table["Node"].astype(str).isin([SOURCE_NAME, SINK_NAME])
    in_fog = table["Node"].astype(str).isin(FOG_NAMES)

    L_total = float(table.loc[in_system, "QLen"].sum())
    L_fog = float(table.loc[in_fog, "QLen"].sum())
    gamma_total = float(sum(external_rates.values()))
    T_global = L_total / gamma_total

    row: Dict[str, float] = {
        "scenario": scenario.upper(),
        "x_C1_por_Fog": float(x),
        "gamma_C1": external_rates["C1"],
        "gamma_total": gamma_total,
        f"L_{method}": L_total,
        f"Lfog_{method}": L_fog,
        f"T_{method}": T_global,
    }

    for class_name, gamma_class in external_rates.items():
        class_rows = in_system & (table["JobClass"].astype(str) == class_name)
        class_fog_rows = in_fog & (table["JobClass"].astype(str) == class_name)
        L_class = float(table.loc[class_rows, "QLen"].sum())
        L_fog_class = float(table.loc[class_fog_rows, "QLen"].sum())
        row[f"L_{class_name}_{method}"] = L_class
        row[f"Lfog_{class_name}_{method}"] = L_fog_class
        row[f"T_{class_name}_{method}"] = L_class / gamma_class

    return row


def run_one(
    scenario: str,
    x: int,
    samples: int,
    seed: int,
    output_dir: Path,
) -> Tuple[Dict[str, float], Dict[str, float]]:
    # Executa MVA-QNA e LDES para a mesma configuracao
    model_analytic, _classes_a, rates_a = build_model(scenario, x)
    analytic_solver = MVA(model_analytic, method="qna")
    analytic_table = get_average_table(analytic_solver)
    analytic_table.to_csv(
        output_dir / f"{scenario}_mva_detalhe_x{x:02d}.csv", index=False
    )
    analytic_summary = summarize_table(
        analytic_table, scenario, x, "MVA", rates_a
    )

    # O modelo e reconstruido para que o solver de simulacao comece com
    # estado e cache independentes da solucao analitica.
    model_sim, _classes_s, rates_s = build_model(scenario, x)
    simulation_solver = LDES(
        model_sim,
        seed=seed,
        samples=samples,
        tranfilter="mser5",
        cimethod="obm",
    )
    simulation_table = get_average_table(simulation_solver)
    simulation_table.to_csv(
        output_dir / f"{scenario}_ldes_detalhe_x{x:02d}.csv", index=False
    )
    simulation_summary = summarize_table(
        simulation_table, scenario, x, "LDES", rates_s
    )

    return analytic_summary, simulation_summary


# --------------------------------- GRAFICOS ------------------------------- #
def plot_metric(
    data: pd.DataFrame,
    scenario: str,
    metric: str,
    label: str,
    output_dir: Path,
) -> None:
    x_axis = "gamma_total"
    plt.figure(figsize=(8.2, 5.2))
    plt.plot(data[x_axis], data[f"{metric}_MVA"], marker="o", label="MVA - QNA")
    plt.plot(data[x_axis], data[f"{metric}_LDES"], marker="s", label="LDES - simulacao")
    plt.xlabel("Taxa externa total gamma (requisicoes / unidade de tempo)")
    plt.ylabel(label)
    plt.title(f"{scenario.upper()} - {label} em funcao de gamma")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_dir / f"{scenario}_{metric.lower()}_vs_gamma.png", dpi=200)
    plt.close()


def compare_summaries(
    analytical_rows: Iterable[Dict[str, float]],
    simulation_rows: Iterable[Dict[str, float]],
) -> pd.DataFrame:
    # Une os resultados de QNA e LDES e calcula diferencas relativas
    analytic = pd.DataFrame(list(analytical_rows))
    simulated = pd.DataFrame(list(simulation_rows))
    keys = ["scenario", "x_C1_por_Fog", "gamma_C1", "gamma_total"]
    merged = analytic.merge(simulated, on=keys, validate="one_to_one")

    for metric in ["L", "Lfog", "T"]:
        merged[f"erro_abs_{metric}_%"] = (
            100.0
            * (merged[f"{metric}_LDES"] - merged[f"{metric}_MVA"]).abs()
            / merged[f"{metric}_MVA"].replace(0.0, np.nan)
        )
    for class_name in ["C1", "C2", "C3"]:
        if f"L_{class_name}_MVA" in merged.columns:
            merged[f"erro_abs_L_{class_name}_%"] = (
                100.0
                * (merged[f"L_{class_name}_LDES"] - merged[f"L_{class_name}_MVA"]).abs()
                / merged[f"L_{class_name}_MVA"].replace(0.0, np.nan)
            )
    return merged


def run_scenario(
    scenario: str,
    samples: int,
    seed: int,
    output_dir: Path,
) -> pd.DataFrame:
    analytic_rows = []
    simulation_rows = []

    print(f"\n{'=' * 76}\nEXECUTANDO {scenario.upper()}\n{'=' * 76}")
    for x in X_VALUES:
        print(f"\nCenario {scenario.upper()}, x={x}: executando MVA-QNA e LDES...")
        a, s = run_one(
            scenario=scenario,
            x=x,
            samples=samples,
            seed=seed + x,
            output_dir=output_dir,
        )
        analytic_rows.append(a)
        simulation_rows.append(s)
        print(
            f"gamma={a['gamma_total']:.4f} | "
            f"MVA: L={a['L_MVA']:.6f}, Lfog={a['Lfog_MVA']:.6f}, "
            f"T={a['T_MVA']:.6f} | "
            f"LDES: L={s['L_LDES']:.6f}, Lfog={s['Lfog_LDES']:.6f}, "
            f"T={s['T_LDES']:.6f}"
        )

    result = compare_summaries(analytic_rows, simulation_rows)
    result_path = output_dir / f"{scenario}_resultados_LINE.csv"
    result.to_csv(result_path, index=False)

    print(f"\nTABELA RESUMO {scenario.upper()} (MVA-QNA x LDES):")
    cols = [
        "gamma_total",
        "L_MVA",
        "L_LDES",
        "Lfog_MVA",
        "Lfog_LDES",
        "T_MVA",
        "T_LDES",
        "erro_abs_L_%",
        "erro_abs_Lfog_%",
        "erro_abs_T_%",
    ]
    print(result[cols].to_string(index=False, float_format=lambda v: f"{v:.6f}"))

    for metric, label in [
        ("L", "L - numero medio de requisicoes no sistema"),
        ("Lfog", "L_fog - numero medio de requisicoes nos nos Fog"),
        ("T", "T - tempo medio de resposta do sistema"),
    ]:
        plot_metric(result, scenario, metric, label, output_dir)

    if scenario == "q2":
        for class_name in ["C1", "C2", "C3"]:
            class_cols = [
                "gamma_total",
                f"L_{class_name}_MVA",
                f"L_{class_name}_LDES",
                f"Lfog_{class_name}_MVA",
                f"Lfog_{class_name}_LDES",
                f"T_{class_name}_MVA",
                f"T_{class_name}_LDES",
            ]
            print(f"\nMetricas por classe {class_name}:")
            print(result[class_cols].to_string(index=False, float_format=lambda v: f"{v:.6f}"))

    print(f"\nArquivo de resultados: {result_path}")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Resolve o trabalho final com LINE Solver (MVA-QNA e LDES)."
    )
    parser.add_argument(
        "--scenario",
        choices=["all", "q1", "q2"],
        default="all",
        help="Questao a executar (padrao: all).",
    )
    parser.add_argument(
        "--samples",
        type=int,
        default=1_000_000,
        help="Numero de amostras/eventos do LDES (padrao: 1.000.000).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=20261128,
        help="Semente aleatoria para reprodutibilidade.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("resultados_trabalho_final"),
        help="Pasta para tabelas CSV e graficos.",
    )
    args = parser.parse_args()

    if args.samples < 5_000:
        parser.error("--samples deve ser pelo menos 5000.")

    args.output.mkdir(parents=True, exist_ok=True)
    version = getattr(line_solver, "__version__", "versao nao informada")
    print(f"LINE Solver: {version}")
    print(f"Amostras LDES por cenario: {args.samples:,}".replace(",", "."))
    print(f"Semente inicial: {args.seed}")
    print(f"Pasta de saida: {args.output.resolve()}")

    scenarios = ["q1", "q2"] if args.scenario == "all" else [args.scenario]
    all_results = []
    for index, scenario in enumerate(scenarios):
        result = run_scenario(
            scenario=scenario,
            samples=args.samples,
            seed=args.seed + index * 100_000,
            output_dir=args.output,
        )
        all_results.append(result)

    if all_results:
        combined = pd.concat(all_results, ignore_index=True)
        combined.to_csv(args.output / "resultados_completos_LINE.csv", index=False)

    print("\nExecucao concluida. Foram salvos os CSVs detalhados, as tabelas-resumo e os graficos.")


if __name__ == "__main__":
    main()
