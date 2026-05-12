"""
Data validation utilities for BioAgent
"""


def validate_gene_data(gene_list: list) -> tuple:
    """
    Validate gene data entries
    
    Args:
        gene_list: List of gene dictionaries
        
    Returns:
        Tuple of (valid_entries, invalid_entries)
    """
    valid = []
    invalid = []
    
    for entry in gene_list:
        if not isinstance(entry, dict):
            invalid.append(entry)
            continue
            
        # Check required fields
        if not entry.get('gene_id') or not str(entry.get('gene_id')).strip():
            invalid.append(entry)
            continue
            
        # Validate log2fc is numeric
        try:
            log2fc = float(entry.get('log2fc', 0))
            entry['log2fc'] = log2fc
        except (ValueError, TypeError):
            invalid.append(entry)
            continue
            
        # Validate p-value range [0, 1]
        try:
            pval = float(entry.get('p_value', 1.0))
            if pval < 0 or pval > 1:
                invalid.append(entry)
                continue
            entry['p_value'] = pval
        except (ValueError, TypeError):
            invalid.append(entry)
            continue
            
        valid.append(entry)
    
    return valid, invalid


def validate_paper(paper: dict) -> dict:
    """
    Validate and normalize paper data
    
    Args:
        paper: Paper dictionary with metadata
        
    Returns:
        Validated paper dictionary
    """
    validated = paper.copy()
    
    # Ensure relevance score in [0, 1]
    score = validated.get('relevance_score', 0.5)
    try:
        score = float(score)
        validated['relevance_score'] = max(0.0, min(1.0, score))
    except (ValueError, TypeError):
        validated['relevance_score'] = 0.5
    
    # Ensure year is reasonable
    year = validated.get('year')
    if year:
        try:
            year = int(year)
            if year < 1900 or year > 2030:
                year = None
            validated['year'] = year
        except (ValueError, TypeError):
            validated['year'] = None
    
    return validated