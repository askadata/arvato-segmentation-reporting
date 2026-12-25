"""Append an aggregate, repeatable discussion to the executed notebook."""
import json
import nbformat


def finalize(root):
    data = json.loads((root / "results/summary.json").read_text(encoding="utf-8"))
    rows = {r["cluster"]: r for r in data["comparison"]}
    lines = [
        "### Results from the latest run",
        f"Retained {data['population_retained']:,} of {data['population_total']:,} population records "
        f"and {data['customers_retained']:,} of {data['customers_total']:,} customers.",
        f"The first {data['pca_components']} components explain {data['explained_variance']:.1%} "
        f"of the variance. The final model uses {data['clusters']} clusters.",
    ]
    for key in ("over_cluster", "under_cluster"):
        label = data[key]
        row = rows[label]
        ratio = row["representation_ratio"]
        direction = "above" if ratio > 1 else "below" if ratio < 1 else "equal to"
        lines.append(
            f"Cluster {label} accounts for {row['customer_share']:.2%} of customers, "
            f"{direction} its population share of {row['population_share']:.2%} "
            f"(ratio {ratio:.2f})."
        )
    lines.append("Shares use the original sample sizes. Differences describe the samples "
                 "and cannot establish individual purchasing behavior.")
    path = root / "Identify_Customer_Segments.ipynb"
    book = nbformat.read(path, as_version=4)
    tag = "aggregate-discussion"
    book.cells = [c for c in book.cells if c.cell_type != "markdown"
                  or tag not in c.metadata.get("tags", [])]
    book.cells.append(nbformat.v4.new_markdown_cell(
        "\n\n".join(lines), metadata={"tags": [tag]}))
    nbformat.validate(book)
    nbformat.write(book, path)
