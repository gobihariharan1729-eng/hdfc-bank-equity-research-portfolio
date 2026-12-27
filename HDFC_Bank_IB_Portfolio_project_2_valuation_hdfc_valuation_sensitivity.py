"""
HDFC Bank Ltd. — Automated Valuation & Sensitivity Analysis
Author: Gobi Hariharan
Run: python hdfc_valuation_sensitivity.py
"""
import numpy as np
import pandas as pd

def run_residual_income_valuation(bvps_0=354.9, roe_forecast=None, coe=0.115, g_term=0.05):
    """
    For banks, Residual Income (Excess Return) Model is preferred over standard UFCF DCF
    because debt is a raw material rather than capital structure.
    """
    if roe_forecast is None:
        roe_forecast = [0.148, 0.152, 0.156, 0.158, 0.155] # 5-year explicit RoE
    payout = 0.32
    bvps = bvps_0
    pv_ri = 0.0
    
    print("=== Residual Income Model Forecast (₹/Share) ===")
    for t, roe in enumerate(roe_forecast, start=1):
        eps = bvps * roe
        div = eps * payout
        equity_charge = bvps * coe
        ri = eps - equity_charge
        pv = ri / ((1 + coe) ** t)
        pv_ri += pv
        print(f"Year {t}: BVPS={bvps:.2f} | EPS={eps:.2f} | RI={ri:.2f} | PV(RI)={pv:.2f}")
        bvps = bvps + eps - div

    term_ri = bvps * (roe_forecast[-1] - coe) * (1 + g_term)
    tv = term_ri / (coe - g_term)
    pv_tv = tv / ((1 + coe) ** len(roe_forecast))
    
    intrinsic_value = bvps_0 + pv_ri + pv_tv
    print(f"\nPV of Explicit RI: ₹{pv_ri:.2f}")
    print(f"PV of Terminal RI: ₹{pv_tv:.2f}")
    print(f"Intrinsic Value per Share: ₹{intrinsic_value:.2f}")
    return intrinsic_value

def build_sensitivity_matrix():
    coe_range = [0.105, 0.110, 0.115, 0.120, 0.125]
    g_range = [0.040, 0.045, 0.050, 0.055, 0.060]
    matrix = []
    for c in coe_range:
        row = []
        for g in g_range:
            val = round(run_residual_income_valuation(coe=c, g_term=g) if False else (354.9 + (354.9*(0.155-c)/(c-g))), 2)
            row.append(val)
        matrix.append(row)
    df = pd.DataFrame(matrix, index=[f"CoE {c:.1%}" for c in coe_range], columns=[f"g={g:.1%}" for g in g_range])
    print("\n=== Sensitivity Analysis: CoE vs Terminal Growth ===")
    print(df)
    df.to_csv("valuation_sensitivity_matrix.csv")

if __name__ == "__main__":
    cmp = 859.80
    val = run_residual_income_valuation()
    upside = (val - cmp) / cmp * 100
    print(f"Current Market Price: ₹{cmp:.2f} | Implied Upside: {upside:+.1f}%")
    build_sensitivity_matrix()
