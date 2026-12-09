import re

with open('scratch/build_clean_docx.py', 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Update reward formula text
code = code.replace(
    "• r_safety = -sum_{i=1}^3 exp(-(dx_i^2 + dy_i^2) / (2 * sigma_safe^2)) with sigma_safe = 5.0 m",
    "• r_safety = -∑_{i=1}^3 exp(-(Δx_i² + Δy_i²) / (2 σ_safe²)) with σ_safe = 5.0 m"
)
code = code.replace("N(0, 0.02^2)", "N(0, 0.02²)")
code = code.replace("3.0 m/s^2", "3.0 m/s²")
code = code.replace("N(0, 0.1^2)", "N(0, 0.1²)")

# 2. Add keep_with_next on figure paragraphs
code = code.replace(
    "p_fig.paragraph_format.space_after = Pt(2)",
    "p_fig.paragraph_format.space_after = Pt(2)\n    p_fig.paragraph_format.keep_with_next = True"
)

# 3. For tables, place caption before table
# Table 2.1
tbl21_code = '''    # Table 2.1
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(8)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.paragraph_format.keep_with_next = True
    r = p_cap.add_run("Table 2.1: Comparison of Microscopic and End-to-End Autonomous Driving Simulation Platforms.")
    r.font.size = Pt(10)
    r.bold = True

    tbl_tools = doc.add_table(rows=5, cols=5)'''

code = re.sub(
    r'    # Table 2\.1\s+tbl_tools = doc\.add_table\(rows=5, cols=5\)',
    tbl21_code,
    code
)
# remove the old post-table caption for 2.1
code = re.sub(
    r'    p_cap = doc\.add_paragraph\(\)\s+p_cap\.alignment = WD_ALIGN_PARAGRAPH\.CENTER\s+p_cap\.paragraph_format\.space_before = Pt\(4\)\s+p_cap\.paragraph_format\.space_after = Pt\(10\)\s+r = p_cap\.add_run\("Table 2\.1:[^"]+"\)\s+r\.font\.size = Pt\(10\)\s+r\.italic = True',
    '',
    code
)

# Table 3.1
tbl31_code = '''    # Table 3.1
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(8)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.paragraph_format.keep_with_next = True
    r = p_cap.add_run("Table 3.1: 19-Dimensional Bio-Inspired Hippocampal State Feature Vector Decomposition.")
    r.font.size = Pt(10)
    r.bold = True

    tbl_state = doc.add_table(rows=7, cols=4)'''

code = re.sub(
    r'    # Table 3\.1\s+tbl_state = doc\.add_table\(rows=7, cols=4\)',
    tbl31_code,
    code
)
code = re.sub(
    r'    p_cap = doc\.add_paragraph\(\)\s+p_cap\.alignment = WD_ALIGN_PARAGRAPH\.CENTER\s+p_cap\.paragraph_format\.space_before = Pt\(4\)\s+p_cap\.paragraph_format\.space_after = Pt\(10\)\s+r = p_cap\.add_run\("Table 3\.1:[^"]+"\)\s+r\.font\.size = Pt\(10\)\s+r\.italic = True',
    '',
    code
)

# Table 4.1
tbl41_code = '''    # Table 4.1
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(8)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.paragraph_format.keep_with_next = True
    r = p_cap.add_run("Table 4.1: Hyperparameter Configuration Across Evaluated DRL Paradigms (PPO, SAC, DDPG).")
    r.font.size = Pt(10)
    r.bold = True

    tbl_hyper = doc.add_table(rows=11, cols=4)'''

code = re.sub(
    r'    # Table 4\.1\s+tbl_hyper = doc\.add_table\(rows=11, cols=4\)',
    tbl41_code,
    code
)
code = re.sub(
    r'    p_cap = doc\.add_paragraph\(\)\s+p_cap\.alignment = WD_ALIGN_PARAGRAPH\.CENTER\s+p_cap\.paragraph_format\.space_before = Pt\(4\)\s+p_cap\.paragraph_format\.space_after = Pt\(10\)\s+r = p_cap\.add_run\("Table 4\.1:[^"]+"\)\s+r\.font\.size = Pt\(10\)\s+r\.italic = True',
    '',
    code
)

# Table 4.2
tbl42_code = '''    # Table 4.2
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(8)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.paragraph_format.keep_with_next = True
    r = p_cap.add_run("Table 4.2: Empirical Benchmark and Performance Metrics Across PPO, SAC, and DDPG in SUMO.")
    r.font.size = Pt(10)
    r.bold = True

    tbl_res = doc.add_table(rows=4, cols=5)'''

code = re.sub(
    r'    # Table 4\.2\s+tbl_res = doc\.add_table\(rows=4, cols=5\)',
    tbl42_code,
    code
)
code = re.sub(
    r'    p_cap = doc\.add_paragraph\(\)\s+p_cap\.alignment = WD_ALIGN_PARAGRAPH\.CENTER\s+p_cap\.paragraph_format\.space_before = Pt\(4\)\s+p_cap\.paragraph_format\.space_after = Pt\(10\)\s+r = p_cap\.add_run\("Table 4\.2:[^"]+"\)\s+r\.font\.size = Pt\(10\)\s+r\.italic = True',
    '',
    code
)

# Table 4.3
tbl43_code = '''    # Table 4.3
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(8)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.paragraph_format.keep_with_next = True
    r = p_cap.add_run("Table 4.3: Comparative Architectural and Algorithmic Trade-Off Matrix for Continuous Control.")
    r.font.size = Pt(10)
    r.bold = True

    tbl_trade = doc.add_table(rows=7, cols=4)'''

code = re.sub(
    r'    # Table 4\.3\s+tbl_trade = doc\.add_table\(rows=7, cols=4\)',
    tbl43_code,
    code
)
code = re.sub(
    r'    p_cap = doc\.add_paragraph\(\)\s+p_cap\.alignment = WD_ALIGN_PARAGRAPH\.CENTER\s+p_cap\.paragraph_format\.space_before = Pt\(4\)\s+p_cap\.paragraph_format\.space_after = Pt\(10\)\s+r = p_cap\.add_run\("Table 4\.3:[^"]+"\)\s+r\.font\.size = Pt\(10\)\s+r\.italic = True',
    '',
    code
)

with open('scratch/build_clean_docx.py', 'w', encoding='utf-8') as f:
    f.write(code)

print("Updated build_clean_docx.py with pre-table captions and keep_with_next!")
