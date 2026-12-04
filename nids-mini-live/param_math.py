def calculate_resflownet_params(d_in=78, d_model=256, num_blocks=6, expansion=4, num_classes=15):
    """
    Calculates exact parameter count for ResFlowNet:
    1. Input Projection: (d_in * d_model) + d_model bias + LayerNorm(d_model)
    2. Each Residual Block:
       - LayerNorm 1: 2 * d_model (gamma + beta)
       - Linear 1 (expansion): (d_model * (d_model * expansion)) + (d_model * expansion)
       - Linear 2 (contraction): ((d_model * expansion) * d_model) + d_model
       - LayerNorm 2: 2 * d_model
    3. Classification Head:
       - Final LayerNorm: 2 * d_model
       - Output Linear: (d_model * num_classes) + num_classes
    """
    d_ffn = d_model * expansion  # 256 * 4 = 1024
    
    # 1. Input projection
    input_proj_weights = (d_in * d_model) + d_model
    input_ln = 2 * d_model
    input_total = input_proj_weights + input_ln
    
    # 2. Residual Block parameters
    block_ln1 = 2 * d_model
    linear1 = (d_model * d_ffn) + d_ffn
    linear2 = (d_ffn * d_model) + d_model
    block_ln2 = 2 * d_ffn
    single_block_total = block_ln1 + linear1 + linear2 + block_ln2
    all_blocks_total = single_block_total * num_blocks
    
    # 3. Classifier head
    final_ln = 2 * d_model
    head_linear = (d_model * num_classes) + num_classes
    head_total = final_ln + head_linear
    
    grand_total = input_total + all_blocks_total + head_total
    
    print("=" * 60)
    print("ResFlowNet Parameter Breakdown")
    print("=" * 60)
    print(f"Input Features:       {d_in}")
    print(f"Model Dimension:      {d_model}")
    print(f"FFN Hidden Dimension: {d_ffn} (Expansion: {expansion}x)")
    print(f"Residual Blocks:      {num_blocks}")
    print(f"Output Classes:       {num_classes}")
    print("-" * 60)
    print(f"1. Input Projection:      {input_total:10,d} parameters")
    print(f"2. Single ResBlock:       {single_block_total:10,d} parameters")
    print(f"   x {num_blocks} Blocks Total:       {all_blocks_total:10,d} parameters")
    print(f"3. Classification Head:   {head_total:10,d} parameters")
    print("=" * 60)
    print(f"GRAND TOTAL PARAMETERS:   {grand_total:10,d}")
    print(f"Target Range (3M-5M):     {'✓ IN SWEET SPOT' if 3_000_000 <= grand_total <= 5_000_000 else 'Out of range'}")
    print(f"Model Weights RAM Size:   {(grand_total * 4) / (1024 * 1024):.2f} MB (FP32)")
    print("=" * 60)

if __name__ == "__main__":
    calculate_resflownet_params()