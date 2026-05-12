"""
Statistical calculation utilities for BioAgent
"""

import numpy as np


def calculate_log2fc(treatment_mean: float, control_mean: float) -> float:
    """
    Calculate log2 fold change
    
    Args:
        treatment_mean: Mean expression in treatment group
        control_mean: Mean expression in control group
        
    Returns:
        Log2 fold change value
    """
    if control_mean == 0:
        control_mean = 1e-10  # Avoid division by zero
    
    return np.log2(treatment_mean / control_mean)


def bh_correction(p_values: list) -> list:
    """
    Apply Benjamini-Hochberg FDR correction
    
    Args:
        p_values: List of p-values
        
    Returns:
        List of corrected p-values (adjusted p-values)
    """
    n = len(p_values)
    if n == 0:
        return []
    
    # Sort p-values and keep track of original indices
    sorted_indices = np.argsort(p_values)
    sorted_pvalues = np.array(p_values)[sorted_indices]
    
    # Calculate adjusted p-values
    adjusted = np.zeros(n)
    for i in range(n-1, -1, -1):
        rank = i + 1
        adjusted[i] = sorted_pvalues[i] * n / rank
    
    # Ensure monotonicity (cumulative minimum from the end)
    for i in range(n-2, -1, -1):
        if adjusted[i+1] < adjusted[i]:
            adjusted[i] = adjusted[i+1]
    
    # Cap at 1.0
    adjusted = np.minimum(adjusted, 1.0)
    
    # Return to original order
    result = np.zeros(n)
    result[sorted_indices] = adjusted
    
    return result.tolist()


def interpret_effect_size(cohen_d: float) -> str:
    """
    Interpret Cohen's d effect size
    
    Args:
        cohen_d: Cohen's d value
        
    Returns:
        Interpretation string
    """
    abs_d = abs(cohen_d)
    
    if abs_d >= 0.8:
        magnitude = "large"
    elif abs_d >= 0.5:
        magnitude = "medium"
    elif abs_d >= 0.2:
        magnitude = "small"
    else:
        magnitude = "negligible"
    
    direction = "positive" if cohen_d > 0 else "negative"
    
    return f"{magnitude} effect ({direction}, d={cohen_d:.2f})"