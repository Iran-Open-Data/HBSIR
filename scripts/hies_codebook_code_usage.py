import pandas as pd

import hbsir


def create_usage() -> pd.DataFrame:
    usage = (
        pd.concat(
            [
                hbsir.load_table("Outlays", "1363-1375"),
                hbsir.load_table("Outlays", "1376-1403")
                .pipe(hbsir.add_weight)
                .assign(Gross_Expenditure=lambda df: df["Gross_Expenditure"] * df["Weight"])
            ]
        )
        .groupby(["Year", "Commodity_Code"], as_index=False)
        .agg(occurrence=("ID", "nunique"), gross=("Gross_Expenditure", "sum"))
        .assign(
            expenditure_share=
            lambda d: d["gross"] / d.groupby("Year")["gross"].transform("sum") * 100
        )
        .rename(columns={"Year": "year", "Commodity_Code": "expenditure_code"})
        .loc[:, ["year", "expenditure_code", "occurrence", "expenditure_share"]]
        .sort_values(["year", "expenditure_code"])
    )
    return usage


def export_usage() -> None:
    create_usage().to_csv("data/code_usage.csv", index=False)


if __name__ == "__main__":
    export_usage()
